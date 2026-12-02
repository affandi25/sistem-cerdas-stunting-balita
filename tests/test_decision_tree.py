import unittest
from pathlib import Path

from src.dataset import CLASS_ORDER, FEATURES, load_dataset, stratified_split
from src.decision_tree import DecisionTreeKBS, entropy, gini

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "data_balita.csv"


class TestStuntingDecisionTree(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.X, cls.y, _ = load_dataset(DATA_PATH, sample_size=6000, seed=42)
        cls.X_train, cls.y_train, cls.X_test, cls.y_test = stratified_split(
            cls.X, cls.y, test_ratio=0.2, seed=42
        )

    def test_multiclass_impurity_functions(self):
        self.assertAlmostEqual(entropy(["normal", "normal"]), 0.0)
        self.assertAlmostEqual(entropy(list(CLASS_ORDER)), 2.0)
        self.assertAlmostEqual(gini(["normal", "normal"]), 0.0)
        self.assertAlmostEqual(gini(list(CLASS_ORDER)), 0.75)
        self.assertAlmostEqual(entropy([]), 0.0)
        self.assertAlmostEqual(gini([]), 0.0)

    def test_identical_samples_terminate_cleanly(self):
        X_same = [{"gender": 1.0, "age_months": 24.0, "height_cm": 85.0} for _ in range(25)]
        y_mix = ["normal"] * 15 + ["stunted"] * 10
        model = DecisionTreeKBS(criterion="entropy", max_depth=5, min_samples_split=10)
        model.fit(X_same, y_mix, FEATURES)
        res = model.predict_with_trace(X_same[0])
        self.assertEqual(res["prediction"], "normal")
        self.assertEqual(len(model.extract_rules()), 1)

    def test_entropy_and_gini_multiclass_accuracy_and_rules(self):
        for criterion in ("entropy", "gini"):
            with self.subTest(criterion=criterion):
                model = DecisionTreeKBS(
                    criterion=criterion, max_depth=7, min_samples_split=10, min_samples_leaf=5
                )
                model.fit(self.X_train, self.y_train, FEATURES)
                metrics = model.evaluate(self.X_test, self.y_test)

                self.assertGreaterEqual(metrics["accuracy"], 0.82)
                self.assertEqual(metrics["labels"], list(CLASS_ORDER))
                matrix = metrics["confusion_matrix"]
                self.assertEqual(len(matrix), 4)
                self.assertEqual(sum(sum(row) for row in matrix), len(self.y_test))

                rules = model.extract_rules()
                self.assertGreater(len(rules), 4)
                rule_ids = {r["id"] for r in rules}

                for sample in self.X_test[:25]:
                    res = model.predict_with_trace(sample)
                    self.assertIn(res["prediction"], CLASS_ORDER)
                    self.assertIn(res["rule_id"], rule_ids)
                    self.assertEqual(len(res["trace"]), len(res["path_node_ids"]) - 1)


if __name__ == "__main__":
    unittest.main()
