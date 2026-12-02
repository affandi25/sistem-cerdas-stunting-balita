import unittest
from pathlib import Path

from src.dataset import (
    CLASS_INFO,
    CLASS_ORDER,
    FEATURES,
    SAMPLE_PRESETS,
    load_dataset,
    stratified_split,
)

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "data_balita.csv"


class TestStuntingDataset(unittest.TestCase):
    def test_load_dataset_returns_stratified_sample_and_summary(self):
        X, y, summary = load_dataset(DATA_PATH, sample_size=6000, seed=42)
        self.assertEqual(len(X), 6000)
        self.assertEqual(len(y), 6000)
        self.assertEqual(summary["total_raw"], 120999)
        self.assertEqual(summary["total_sampled"], 6000)
        self.assertEqual(set(summary["class_counts"].keys()), set(CLASS_ORDER))

        expected_keys = {f["key"] for f in FEATURES}
        self.assertEqual(expected_keys, {"gender", "age_months", "height_cm"})
        self.assertEqual(set(X[0].keys()), expected_keys)
        self.assertTrue(all(isinstance(v, float) for v in X[0].values()))

    def test_stratified_split_is_deterministic_80_20(self):
        X, y, _ = load_dataset(DATA_PATH, sample_size=6000, seed=42)
        X_tr1, y_tr1, X_te1, y_te1 = stratified_split(X, y, test_ratio=0.2, seed=42)
        X_tr2, y_tr2, X_te2, y_te2 = stratified_split(X, y, test_ratio=0.2, seed=42)

        self.assertEqual(len(X_tr1), 4800)
        self.assertEqual(len(X_te1), 1200)
        self.assertEqual(y_tr1, y_tr2)
        self.assertEqual(y_te1, y_te2)

    def test_presets_and_class_info_complete(self):
        self.assertEqual(len(SAMPLE_PRESETS), 3)
        for cls_name in CLASS_ORDER:
            self.assertIn(cls_name, CLASS_INFO)
            self.assertGreater(len(CLASS_INFO[cls_name]["advice"]), 0)


if __name__ == "__main__":
    unittest.main()
