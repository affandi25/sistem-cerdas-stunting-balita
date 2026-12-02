import json
import unittest
from pathlib import Path

from app import dispatch_api
from src.dataset import CLASS_ORDER, SAMPLE_PRESETS
from src.service import ModelService

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "data_balita.csv"


class TestStuntingAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = ModelService(DATA_PATH)

    def test_get_model_valid_and_invalid_params(self):
        status, body = dispatch_api(
            self.service, "GET", "/api/model?max_depth=7&criterion=entropy"
        )
        self.assertEqual(status, 200)
        self.assertIn("tree", body)
        self.assertIn("rules", body)
        self.assertIn("metrics", body)
        self.assertEqual(body["config"]["max_depth"], 7)
        self.assertEqual(body["config"]["criterion"], "entropy")

        bad_depth, err1 = dispatch_api(
            self.service, "GET", "/api/model?max_depth=99&criterion=entropy"
        )
        self.assertEqual(bad_depth, 400)
        self.assertIn("error", err1)

        bad_crit, err2 = dispatch_api(
            self.service, "GET", "/api/model?max_depth=5&criterion=invalid"
        )
        self.assertEqual(bad_crit, 400)
        self.assertIn("error", err2)

    def test_predict_valid_and_validation_errors(self):
        normal_preset = SAMPLE_PRESETS[0]["values"]
        payload = json.dumps(
            {"features": normal_preset, "max_depth": 7, "criterion": "entropy"}
        ).encode("utf-8")
        status, body = dispatch_api(self.service, "POST", "/api/predict", payload)
        self.assertEqual(status, 200)
        self.assertIn(body["prediction"], CLASS_ORDER)
        self.assertEqual(body["prediction"], "normal")
        self.assertGreater(len(body["advice"]), 0)
        self.assertIn("rule_id", body)

        severe_preset = SAMPLE_PRESETS[2]["values"]
        status_sev, body_sev = dispatch_api(
            self.service,
            "POST",
            "/api/predict",
            json.dumps({"features": severe_preset, "max_depth": 7, "criterion": "entropy"}).encode("utf-8"),
        )
        self.assertEqual(status_sev, 200)
        self.assertEqual(body_sev["prediction"], "severely stunted")

        bad_missing, err1 = dispatch_api(
            self.service,
            "POST",
            "/api/predict",
            json.dumps({"features": {"gender": 1}}).encode("utf-8"),
        )
        self.assertEqual(bad_missing, 400)
        self.assertIn("error", err1)

        bad_range = {"gender": 1, "age_months": 999, "height_cm": 85}
        status_range, err2 = dispatch_api(
            self.service,
            "POST",
            "/api/predict",
            json.dumps({"features": bad_range}).encode("utf-8"),
        )
        self.assertEqual(status_range, 400)
        self.assertIn("error", err2)


if __name__ == "__main__":
    unittest.main()
