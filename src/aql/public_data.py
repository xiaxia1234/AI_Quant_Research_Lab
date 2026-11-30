"""Read-only public Binance USD-M klines, with download-time knowledge only.

Official protocol: binance-futures-connector-python market.py and
binance-public-data README. Historical bar close is not publication time.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation

from aql.contracts import Bar, utc_time
from aql.errors import PublicSourceError

ENDPOINT = "https://fapi.binance.com/fapi/v1/klines"
MAX_BYTES = 2_000_000
INTERVALS = {
    "1m": 60,
    "3m": 180,
    "5m": 300,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "2h": 7200,
    "4h": 14400,
    "6h": 21600,
    "8h": 28800,
    "12h": 43200,
    "1d": 86400,
    "3d": 259200,
    "1w": 604800,
}
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


@dataclass(frozen=True)
class PublicBatch:
    bars: tuple[Bar, ...]
    received_at: datetime
    raw_sha256: str
    request_url: str
    issues: tuple[str, ...]
    raw_payload: bytes
    availability_basis: str = "download_observed_no_historical_publication_proof"
    schema_version: str = "1.0"
    snapshot_cutoff: datetime | None = None
    request_started_at: datetime | None = None
    closure_basis: str = "external_cutoff_assertion_unverified"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise PublicSourceError("public source redirects are not allowed")


def request_url(
    symbol: str,
    interval: str,
    *,
    start_ms: int | None = None,
    end_ms: int | None = None,
    limit: int = 10,
) -> str:
    if not isinstance(symbol, str) or re.fullmatch(r"[A-Z0-9]{3,24}", symbol) is None:
        raise PublicSourceError("invalid public market symbol")
    if not isinstance(interval, str) or interval not in INTERVALS:
        raise PublicSourceError("unsupported fixed-duration interval")
    if type(limit) is not int or not 1 <= limit <= 1000:
        raise PublicSourceError("public request limit outside supported bounds")
    for value in (start_ms, end_ms):
        if value is not None and (type(value) is not int or not 0 <= value <= 253402300799999):
            raise PublicSourceError("invalid public request time")
    if start_ms is not None and end_ms is not None and start_ms > end_ms:
        raise PublicSourceError("start time exceeds end time")
    parameters = {"symbol": symbol, "interval": interval, "limit": limit}
    if start_ms is not None:
        parameters["startTime"] = start_ms
    if end_ms is not None:
        parameters["endTime"] = end_ms
    return ENDPOINT + "?" + urllib.parse.urlencode(parameters)


def _decimal(value: object) -> Decimal:
    if not isinstance(value, str):
        raise ValueError("decimal wire field must be text")
    parsed = Decimal(value)
    if not parsed.is_finite() or parsed < 0:
        raise ValueError("invalid decimal wire field")
    return parsed


def parse_klines(
    raw: bytes,
    symbol: str,
    interval: str,
    *,
    received_at: datetime,
    closed_before: datetime,
    request_started_at: datetime | None = None,
    url: str = ENDPOINT,
    max_rows: int = 1000,
) -> PublicBatch:
    request_url(symbol, interval, limit=max_rows)
    utc_time(received_at)
    utc_time(closed_before)
    if closed_before > received_at:
        raise PublicSourceError("closure cutoff cannot exceed response observation")
    if request_started_at is not None:
        utc_time(request_started_at)
        if request_started_at > received_at or closed_before > request_started_at:
            raise PublicSourceError("request and closure clocks are inconsistent")
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES:
        raise PublicSourceError("public response exceeds supported size")
    try:
        payload = json.loads(raw)
        if not isinstance(payload, list) or len(payload) > max_rows:
            raise ValueError("invalid kline envelope")
        seconds = INTERVALS[interval]
        previous = None
        bars = []
        issues = []
        for row in payload:
            if not isinstance(row, list) or len(row) != 12:
                raise ValueError("invalid kline width")
            opened, closed = row[0], row[6]
            if type(opened) is not int or type(closed) is not int or opened < 0:
                raise ValueError("invalid timestamp wire field")
            if closed != opened + seconds * 1000 - 1:
                raise ValueError("kline interval mismatch")
            if previous is not None and opened != previous + seconds * 1000:
                raise ValueError("gap, duplicate or out-of-order kline")
            previous = opened
            prices = [_decimal(row[i]) for i in range(1, 6)]
            for index in (7, 9, 10):
                _decimal(row[index])
            if type(row[8]) is not int or row[8] < 0:
                raise ValueError("invalid trade count")
            event_time = EPOCH + timedelta(milliseconds=opened)
            if prices[2] > min(prices[0], prices[3]) or prices[1] < max(prices[0], prices[3]):
                raise ValueError("invalid OHLC range")
            if min(prices[:4]) <= 0 or prices[2] > prices[1]:
                raise ValueError("invalid OHLC price")
            if event_time + timedelta(seconds=seconds) > closed_before:
                issues.append("unclosed_bar_excluded")
                continue
            bars.append(
                Bar(
                    symbol=symbol,
                    venue="BINANCE_USDM",
                    timeframe_seconds=seconds,
                    event_time=event_time,
                    available_at=received_at,
                    open=prices[0],
                    high=prices[1],
                    low=prices[2],
                    close=prices[3],
                    volume=prices[4],
                    source="binance_fapi_public_rest",
                    volume_unit="base",
                    ingested_at=received_at,
                    record_created_at=None,
                )
            )
        if not payload:
            issues.append("empty_response")
        return PublicBatch(
            tuple(bars),
            received_at,
            hashlib.sha256(raw).hexdigest(),
            url,
            tuple(issues),
            raw,
            snapshot_cutoff=closed_before,
            request_started_at=request_started_at,
            closure_basis=(
                "request_start_conservative_not_server_close_confirmation"
                if request_started_at is not None
                else "external_cutoff_assertion_unverified"
            ),
        )
    except (ValueError, TypeError, OverflowError, InvalidOperation) as error:
        raise PublicSourceError("public klines violate the market-data contract") from error


def fetch_klines(
    symbol: str,
    interval: str,
    *,
    start_ms: int | None = None,
    end_ms: int | None = None,
    limit: int = 10,
    timeout: float = 10,
) -> PublicBatch:
    url = request_url(symbol, interval, start_ms=start_ms, end_ms=end_ms, limit=limit)
    if type(timeout) not in {float, int} or not 0 < timeout <= 30:
        raise PublicSourceError("invalid public request timeout")
    request = urllib.request.Request(
        url, headers={"User-Agent": "AQL-public-data/0.1"}, method="GET"
    )
    try:
        opener = urllib.request.build_opener(NoRedirect())
        started = datetime.now(UTC)
        with opener.open(request, timeout=timeout) as response:
            if response.status != 200 or response.geturl() != url:
                raise PublicSourceError("unexpected public response origin or status")
            raw = response.read(MAX_BYTES + 1)
        observed = datetime.now(UTC)
        return parse_klines(
            raw,
            symbol,
            interval,
            received_at=observed,
            closed_before=started,
            request_started_at=started,
            url=url,
            max_rows=limit,
        )
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        raise PublicSourceError("public market request failed; no automatic retry") from error


def encode_public_csv(batch: PublicBatch) -> str:
    """Serialize normalized observations; never synthesize historical publication time."""
    columns = [
        "symbol",
        "venue",
        "timeframe_seconds",
        "event_time",
        "available_at",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "source",
        "volume_unit",
        "ingested_at",
        "record_created_at",
        "closed",
        "schema_version",
    ]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for bar in batch.bars:
        writer.writerow(
            {
                name: (
                    getattr(bar, name).isoformat()
                    if isinstance(getattr(bar, name), datetime)
                    else str(getattr(bar, name)).lower()
                    if name == "closed"
                    else getattr(bar, name)
                )
                for name in columns
            }
        )
    return output.getvalue()
