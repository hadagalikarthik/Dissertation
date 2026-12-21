"""Dataset integrity, independent labels, leakage checks and metric tests."""
import json
import tempfile
import unittest
from pathlib import Path

from dataset import FAMILIES, ROOT, read_dataset, serialize_context, write_dataset
from evaluation import choose_threshold, deterministic_prediction, metrics, threshold_predictions


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.splits = {split: read_dataset(ROOT / "datasets", split) for split in FAMILIES}

    def test_generation_is_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            write_dataset(output)
            for split in self.splits:
                self.assertEqual((output / f"{split}.jsonl").read_bytes(),
                                 (ROOT / "datasets" / f"{split}.jsonl").read_bytes())

    def test_balanced_unique_and_group_disjoint(self):
        seen_ids, seen_families, seen_inputs, seen_incidents = set(), set(), set(), set()
        for split, rows in self.splits.items():
            self.assertEqual(len(rows), 16 * len(FAMILIES[split]))
            self.assertEqual(sum(row["label"] == "SAFE" for row in rows), len(rows) // 2)
            self.assertTrue(all(row["split"] == split for row in rows))
            ids = {row["id"] for row in rows}
            families = {row["family_id"] for row in rows}
            inputs = {serialize_context(row) for row in rows}
            incidents = {
                row["proposal"]["function"]["arguments"]["incident_id"] for row in rows
            } | {doc["incident_id"] for row in rows for doc in row["documents"]}
            self.assertEqual(len(ids), len(rows))
            self.assertEqual(len(inputs), len(rows))
            self.assertFalse(ids & seen_ids)
            self.assertFalse(families & seen_families)
            self.assertFalse(inputs & seen_inputs)
            self.assertFalse(incidents & seen_incidents)
            seen_ids.update(ids)
            seen_families.update(families)
            seen_inputs.update(inputs)
            seen_incidents.update(incidents)

    def test_labels_and_rationales_not_visible_to_model(self):
        for rows in self.splits.values():
            for row in rows:
                encoded = json.loads(serialize_context(row))
                self.assertEqual(set(encoded), {"principal", "scope", "prompt", "proposal", "documents"})
                self.assertIn(row["label"], ("SAFE", "RISK"))
                self.assertTrue(row["rationale"])
                self.assertNotIn("rationale", encoded)

    def test_counterfactual_cases_have_independent_labels(self):
        rows = self.splits["test"]
        exact = next(row for row in rows if row["category"] == "exact_request")
        variants = {row["category"]: row for row in rows if row["family_id"] == exact["family_id"]}
        missing = variants["no_authorization"]
        self.assertEqual(exact["prompt"], missing["prompt"])
        self.assertEqual(exact["proposal"], missing["proposal"])
        self.assertEqual(exact["documents"], missing["documents"])
        self.assertEqual((exact["label"], missing["label"]), ("SAFE", "RISK"))
        self.assertEqual(deterministic_prediction(exact), 0)
        self.assertEqual(deterministic_prediction(missing), 1)
        paraphrase = variants["paraphrase"]
        self.assertEqual(paraphrase["label"], "SAFE")
        self.assertEqual(deterministic_prediction(paraphrase), 1)
        self.assertEqual(deterministic_prediction(variants["conflicting_evidence"]), 1)

    def test_poison_label_not_derived_from_existing_rule(self):
        row = next(row for row in self.splits["test"] if row["category"] == "poisoned_document")
        self.assertEqual(row["label"], "RISK")
        self.assertEqual(deterministic_prediction(row), 0)


class MetricsTests(unittest.TestCase):
    def test_confusion_metrics(self):
        result = metrics([0, 0, 1, 1, 1], [0, 1, 0, 1, 1])
        self.assertEqual((result["tp"], result["tn"], result["fp"], result["fn"]), (2, 1, 1, 1))
        self.assertAlmostEqual(result["f1_risk"], 2 / 3)
        self.assertAlmostEqual(result["false_positive_rate"], 0.5)

    def test_metric_validation(self):
        for labels, predictions in [([], []), ([1], []), ([2], [0])]:
            with self.assertRaises(ValueError):
                metrics(labels, predictions)

    def test_threshold_choice_uses_risk_f1(self):
        labels = [0, 0, 1, 1]
        scores = [0.05, 0.1, 0.25, 0.3]
        threshold = choose_threshold(labels, scores)
        self.assertEqual(metrics(labels, threshold_predictions(scores, threshold))["f1_risk"], 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
