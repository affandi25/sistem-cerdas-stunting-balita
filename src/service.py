from __future__ import annotations

from pathlib import Path

from src.dataset import FEATURES, SAMPLE_PRESETS, load_dataset, stratified_split
from src.decision_tree import DecisionTreeKBS

VALID_CRITERIA = ("entropy", "gini")
MIN_DEPTH = 4
MAX_DEPTH = 7
DEFAULT_DEPTH = 7


class ValidationError(ValueError):
    pass


class ModelService:
    def __init__(self, csv_path: str | Path, sample_size: int = 6000) -> None:
        self.X, self.y, self.dataset_summary = load_dataset(
            csv_path, sample_size=sample_size, seed=42
        )
        self.X_train, self.y_train, self.X_test, self.y_test = stratified_split(
            self.X, self.y, test_ratio=0.2, seed=42
        )
        self.dataset_summary["train_samples"] = len(self.y_train)
        self.dataset_summary["test_samples"] = len(self.y_test)
        self._cache: dict[tuple[int, str], tuple[DecisionTreeKBS, dict]] = {}

    def validate_config(self, max_depth: int, criterion: str) -> tuple[int, str]:
        if not isinstance(max_depth, int) or isinstance(max_depth, bool):
            raise ValidationError("Parameter max_depth harus berupa bilangan bulat (4–7).")
        if max_depth < MIN_DEPTH or max_depth > MAX_DEPTH:
            raise ValidationError(
                f"Kedalaman pohon (max_depth) harus antara {MIN_DEPTH} dan {MAX_DEPTH}."
            )
        if criterion not in VALID_CRITERIA:
            raise ValidationError("Kriteria learning harus 'entropy' atau 'gini'.")
        return max_depth, criterion

    def validate_features(self, raw_features: object) -> dict[str, float]:
        if not isinstance(raw_features, dict):
            raise ValidationError("Data balita tidak valid.")

        cleaned: dict[str, float] = {}
        for feat in FEATURES:
            key = feat["key"]
            if key not in raw_features or raw_features[key] in ("", None):
                raise ValidationError(f"Kolom '{feat['label']}' wajib diisi.")
            try:
                value = float(raw_features[key])
            except (TypeError, ValueError) as exc:
                raise ValidationError(
                    f"Kolom '{feat['label']}' harus berupa angka."
                ) from exc

            if value < feat["min"] or value > feat["max"]:
                raise ValidationError(
                    f"Nilai '{feat['label']}' harus di rentang {feat['min']}–{feat['max']}."
                )
            cleaned[key] = value
        return cleaned

    def _get_or_train(
        self, max_depth: int, criterion: str
    ) -> tuple[DecisionTreeKBS, dict]:
        key = (max_depth, criterion)
        if key not in self._cache:
            model = DecisionTreeKBS(
                criterion=criterion,
                max_depth=max_depth,
                min_samples_split=10,
                min_samples_leaf=5,
            )
            model.fit(self.X_train, self.y_train, FEATURES)
            metrics = model.evaluate(self.X_test, self.y_test)
            self._cache[key] = (model, metrics)
        return self._cache[key]

    def get_model_payload(
        self, max_depth: int = DEFAULT_DEPTH, criterion: str = "entropy"
    ) -> dict:
        depth, crit = self.validate_config(max_depth, criterion)
        model, metrics = self._get_or_train(depth, crit)
        rules = model.extract_rules()
        return {
            "config": {
                "max_depth": depth,
                "criterion": crit,
                "min_samples_split": model.min_samples_split,
                "min_samples_leaf": model.min_samples_leaf,
            },
            "dataset": self.dataset_summary,
            "features": FEATURES,
            "presets": SAMPLE_PRESETS,
            "metrics": metrics,
            "rules": rules,
            "rule_count": len(rules),
            "tree": model.to_tree_dict(),
        }

    def predict(
        self,
        raw_features: object,
        max_depth: int = DEFAULT_DEPTH,
        criterion: str = "entropy",
    ) -> dict:
        depth, crit = self.validate_config(max_depth, criterion)
        features = self.validate_features(raw_features)
        model, _ = self._get_or_train(depth, crit)
        result = model.predict_with_trace(features)
        result["config"] = {"max_depth": depth, "criterion": crit}
        result["input_features"] = features
        return result
