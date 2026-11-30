import json
import tempfile
import unittest
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

from aql.evaluation import Annotation, evaluate, interval_iou, load_annotations

STAMP = datetime(2026, 1, 1, tzinfo=UTC)


def point(identity, seconds=0):
    time = STAMP + timedelta(seconds=seconds)
    return Annotation(identity, "synthetic-v1", "SYNTH", 60, "Spring", time, time, "fixture")


class AnnotationTests(unittest.TestCase):
    def test_duplicate_predictions_count_as_false_positives(self):
        result = evaluate(
            (point("p1"), point("p2")), (point("r1"),), mode="event", tolerance_seconds=0
        )
        self.assertEqual((result["true_positive"], result["false_positive"]), (1, 1))
        self.assertEqual(result["precision"], 0.5)
        self.assertEqual(result["recall"], 1)

    def test_maximum_matching_avoids_greedy_missed_reference(self):
        result = evaluate(
            (point("p-flex", 5), point("p-only-first", 0)),
            (point("r0", 0), point("r10", 10)),
            mode="event",
            tolerance_seconds=5,
        )
        self.assertEqual(result["true_positive"], 2)

    def test_market_timeframe_label_dataset_and_parameters_are_not_mixed(self):
        for change in ({"symbol": "OTHER"}, {"timeframe_seconds": 300}, {"label": "Test"}):
            with self.subTest(change=change):
                result = evaluate(
                    (replace(point("p"), **change),),
                    (point("r"),),
                    mode="event",
                    tolerance_seconds=0,
                )
                self.assertEqual(result["true_positive"], 0)
        with self.assertRaises(ValueError):
            evaluate(
                (replace(point("p"), dataset_id="other"),),
                (point("r"),),
                mode="event",
                tolerance_seconds=0,
            )
        for tolerance in (None, True, -1, float("nan"), float("inf")):
            with self.subTest(tolerance=tolerance), self.assertRaises(ValueError):
                evaluate((point("p"),), (point("r"),), mode="event", tolerance_seconds=tolerance)

    def test_iou_boundaries_and_interval_mode(self):
        left = replace(point("p"), end=STAMP + timedelta(seconds=10))
        right = replace(point("r", 5), end=STAMP + timedelta(seconds=15))
        self.assertAlmostEqual(interval_iou(left, right), 1 / 3)
        result = evaluate((left,), (right,), mode="interval", minimum_iou=0.3)
        self.assertEqual(result["true_positive"], 1)
        self.assertEqual(
            evaluate((left,), (right,), mode="interval", minimum_iou=0.5)["true_positive"], 0
        )

    def test_empty_sets_are_unassessable_not_perfect_accuracy(self):
        result = evaluate((), (), mode="event", tolerance_seconds=0)
        self.assertIsNone(result["precision"])
        self.assertIsNone(result["recall"])
        self.assertIsNone(result["f1"])

    def test_strict_versioned_jsonl_roundtrip_and_duplicate_field_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "annotations.jsonl"
            values = asdict(point("a"))
            values.update(start=values["start"].isoformat(), end=values["end"].isoformat())
            path.write_text(json.dumps(values) + "\n", encoding="utf-8")
            self.assertEqual(load_annotations(path), (point("a"),))
            path.write_text('{"label":"x","label":"y"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_annotations(path)

    def test_invalid_annotation_clock_and_duplicate_identity_fail(self):
        with self.assertRaises(ValueError):
            replace(point("a"), start=datetime(2026, 1, 1))
        with self.assertRaises(ValueError):
            evaluate(
                (point("same"), point("same")), (point("r"),), mode="event", tolerance_seconds=0
            )
