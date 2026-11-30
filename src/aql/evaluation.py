"""Versioned annotation IO and one-to-one reference matching; no pattern detector."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path

from aql.contracts import utc_time


@dataclass(frozen=True)
class Annotation:
    annotation_id: str
    dataset_id: str
    symbol: str
    timeframe_seconds: int
    label: str
    start: datetime
    end: datetime
    annotator_id: str
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        for value in (
            self.annotation_id,
            self.dataset_id,
            self.symbol,
            self.label,
            self.annotator_id,
        ):
            if not isinstance(value, str) or not value.strip() or len(value) > 256:
                raise ValueError("annotation identifiers must be bounded nonempty strings")
        if type(self.timeframe_seconds) is not int or self.timeframe_seconds <= 0:
            raise ValueError("timeframe must be positive integer seconds")
        utc_time(self.start)
        utc_time(self.end)
        if self.start > self.end or self.schema_version != "1.0":
            raise ValueError("invalid annotation interval or schema")


def load_annotations(path: Path) -> tuple[Annotation, ...]:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate annotation field")
            result[key] = value
        return result

    with Path(path).open("rb") as stream:
        raw = stream.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError("annotation input exceeds supported size")
    rows = []
    required = {field.name for field in fields(Annotation)}
    for line in raw.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        values = json.loads(line, object_pairs_hook=unique)
        if not isinstance(values, dict) or set(values) != required:
            raise ValueError("annotation fields must exactly match schema")
        values["start"] = datetime.fromisoformat(values["start"])
        values["end"] = datetime.fromisoformat(values["end"])
        rows.append(Annotation(**values))
    return tuple(rows)


def interval_iou(left: Annotation, right: Annotation) -> float:
    intersection = max(
        0.0, (min(left.end, right.end) - max(left.start, right.start)).total_seconds()
    )
    union = (max(left.end, right.end) - min(left.start, right.start)).total_seconds()
    if union == 0:
        return 1.0 if left.start == right.start else 0.0
    return intersection / union


def evaluate(
    predictions: tuple[Annotation, ...],
    references: tuple[Annotation, ...],
    *,
    mode: str,
    tolerance_seconds: float | None = None,
    minimum_iou: float | None = None,
) -> dict:
    """Maximize matched count; duplicate predictions cannot reuse a reference.

    Thresholds must be supplied by the experiment, never selected on the holdout here.
    Agreement with reference labels is not proof of theory, signal edge, or profitability.
    """

    def numeric(value):
        return type(value) in (int, float) and math.isfinite(value)

    if mode == "event":
        if not numeric(tolerance_seconds) or tolerance_seconds < 0 or minimum_iou is not None:
            raise ValueError("event evaluation requires explicit nonnegative time tolerance only")
        if any(item.start != item.end for item in (*predictions, *references)):
            raise ValueError("event annotations must be points")
    elif mode == "interval":
        if not numeric(minimum_iou) or not 0 < minimum_iou <= 1 or tolerance_seconds is not None:
            raise ValueError("interval evaluation requires explicit IoU in (0,1] only")
        if any(item.start == item.end for item in (*predictions, *references)):
            raise ValueError("interval annotations must have positive duration")
    else:
        raise ValueError("unsupported matching mode")
    if len(predictions) + len(references) > 2000:
        raise ValueError("pilot evaluator bound exceeded; partition by dataset/market")
    for group in (predictions, references):
        if len({item.annotation_id for item in group}) != len(group):
            raise ValueError("duplicate annotation IDs")
    datasets = {item.dataset_id for item in (*predictions, *references)}
    if len(datasets) > 1:
        raise ValueError("cannot mix dataset identities or revisions")
    adjacency = []
    for prediction in predictions:
        choices = []
        for index, reference in enumerate(references):
            if (prediction.symbol, prediction.timeframe_seconds, prediction.label) != (
                reference.symbol,
                reference.timeframe_seconds,
                reference.label,
            ):
                continue
            matches = (
                abs((prediction.start - reference.start).total_seconds()) <= tolerance_seconds
                if mode == "event"
                else interval_iou(prediction, reference) >= minimum_iou
            )
            if matches:
                choices.append(index)
        adjacency.append(choices)
    # Iterative augmenting paths avoid greedy undercount and recursive depth failures.
    left_match = {}
    right_match = {}
    for start in range(len(predictions)):
        queue = [start]
        seen_left = {start}
        parent_right = {}
        free_right = None
        cursor = 0
        while cursor < len(queue) and free_right is None:
            left = queue[cursor]
            cursor += 1
            for right in adjacency[left]:
                if right in parent_right:
                    continue
                parent_right[right] = left
                if right not in right_match:
                    free_right = right
                    break
                prior_left = right_match[right]
                if prior_left not in seen_left:
                    seen_left.add(prior_left)
                    queue.append(prior_left)
        while free_right is not None:
            left = parent_right[free_right]
            previous = left_match.get(left)
            left_match[left] = free_right
            right_match[free_right] = left
            free_right = previous
    true_positive = len(left_match)
    precision = true_positive / len(predictions) if predictions else None
    recall = true_positive / len(references) if references else None
    f1 = None
    if precision is not None and recall is not None:
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "schema_version": "1.0",
        "matching": "maximum_cardinality_one_to_one",
        "reference_kind": "annotation_agreement_not_market_truth",
        "dataset_id": next(iter(datasets), None),
        "mode": mode,
        "tolerance_seconds": tolerance_seconds,
        "minimum_iou": minimum_iou,
        "true_positive": true_positive,
        "false_positive": len(predictions) - true_positive,
        "false_negative": len(references) - true_positive,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "pairs": [
            (predictions[i].annotation_id, references[j].annotation_id)
            for i, j in sorted(left_match.items())
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--mode", choices=("event", "interval"), required=True)
    parser.add_argument("--tolerance-seconds", type=float)
    parser.add_argument("--minimum-iou", type=float)
    args = parser.parse_args()
    try:
        result = evaluate(
            load_annotations(args.predictions),
            load_annotations(args.references),
            mode=args.mode,
            tolerance_seconds=args.tolerance_seconds,
            minimum_iou=args.minimum_iou,
        )
    except (ValueError, TypeError, KeyError, OSError, RecursionError):
        print(json.dumps({"status": "error", "code": "invalid_annotation_experiment"}))
        return 2
    print(json.dumps({"status": "ok", **result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
