from __future__ import annotations

import math
from dataclasses import dataclass, field

from src.dataset import CLASS_INFO, CLASS_ORDER


def entropy(labels: list[str]) -> float:
    total = len(labels)
    if total == 0:
        return 0.0
    counts: dict[str, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    result = 0.0
    for count in counts.values():
        p = count / total
        if p > 0:
            result -= p * math.log2(p)
    return result


def gini(labels: list[str]) -> float:
    total = len(labels)
    if total == 0:
        return 0.0
    counts: dict[str, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return 1.0 - sum((count / total) ** 2 for count in counts.values())


@dataclass
class TreeNode:
    node_id: int
    depth: int
    samples: int
    class_counts: dict[str, int]
    prediction: str
    confidence: float
    impurity: float
    feature: str | None = None
    threshold: float | None = None
    gain: float = 0.0
    left: TreeNode | None = None
    right: TreeNode | None = None
    rule_id: str | None = None

    @property
    def is_leaf(self) -> bool:
        return self.feature is None


@dataclass
class DecisionTreeKBS:
    criterion: str = "entropy"
    max_depth: int = 5
    min_samples_split: int = 20
    min_samples_leaf: int = 10
    root: TreeNode | None = field(default=None, init=False)
    feature_meta: dict[str, dict] = field(default_factory=dict, init=False)
    _node_counter: int = field(default=0, init=False)
    _impurity_gains: dict[str, float] = field(default_factory=dict, init=False)
    _rules_cache: list[dict] = field(default_factory=list, init=False)

    def _impurity(self, labels: list[str]) -> float:
        return entropy(labels) if self.criterion == "entropy" else gini(labels)

    def fit(
        self,
        X: list[dict[str, float]],
        y: list[str],
        feature_meta: list[dict],
    ) -> DecisionTreeKBS:
        self.feature_meta = {f["key"]: f for f in feature_meta}
        self._node_counter = 0
        self._impurity_gains = {f["key"]: 0.0 for f in feature_meta}
        self.root = self._build_node(X, y, depth=0)
        self._rules_cache = self._compile_rules()
        return self

    def _build_node(
        self, X: list[dict[str, float]], y: list[str], depth: int
    ) -> TreeNode:
        node_id = self._node_counter
        self._node_counter += 1

        counts = {cls: y.count(cls) for cls in CLASS_ORDER}
        total = len(y)
        prediction = max(CLASS_ORDER, key=lambda cls: counts[cls])
        confidence = counts[prediction] / total if total else 0.0
        node_impurity = self._impurity(y)

        node = TreeNode(
            node_id=node_id,
            depth=depth,
            samples=total,
            class_counts=counts,
            prediction=prediction,
            confidence=confidence,
            impurity=node_impurity,
        )

        if (
            depth >= self.max_depth
            or total < self.min_samples_split
            or node_impurity <= 1e-9
        ):
            return node

        best = self._find_best_split(X, y, node_impurity)
        if best is None:
            return node

        feat_key, threshold, gain, left_idx, right_idx = best
        self._impurity_gains[feat_key] += gain * total
        node.feature = feat_key
        node.threshold = threshold
        node.gain = gain
        node.left = self._build_node(
            [X[i] for i in left_idx], [y[i] for i in left_idx], depth + 1
        )
        node.right = self._build_node(
            [X[i] for i in right_idx], [y[i] for i in right_idx], depth + 1
        )
        return node

    def _impurity_from_counts(self, counts: dict[str, int], total: int) -> float:
        if total == 0:
            return 0.0
        if self.criterion == "entropy":
            result = 0.0
            for count in counts.values():
                if count > 0:
                    p = count / total
                    result -= p * math.log2(p)
            return result
        return 1.0 - sum((count / total) ** 2 for count in counts.values())

    def _find_best_split(
        self,
        X: list[dict[str, float]],
        y: list[str],
        parent_impurity: float,
    ) -> tuple[str, float, float, list[int], list[int]] | None:
        total = len(y)
        best_gain = 1e-9
        best_feat: str | None = None
        best_threshold = 0.0

        for feat_key in self.feature_meta:
            pairs = sorted(
                ((X[i][feat_key], y[i]) for i in range(total)),
                key=lambda item: item[0],
            )
            right_counts = {cls: 0 for cls in CLASS_ORDER}
            for _, label in pairs:
                right_counts[label] += 1
            left_counts = {cls: 0 for cls in CLASS_ORDER}

            for idx in range(total - 1):
                val, label = pairs[idx]
                left_counts[label] += 1
                right_counts[label] -= 1
                next_val = pairs[idx + 1][0]
                if val == next_val:
                    continue

                left_n = idx + 1
                right_n = total - left_n
                if left_n < self.min_samples_leaf or right_n < self.min_samples_leaf:
                    continue

                weighted = (left_n / total) * self._impurity_from_counts(
                    left_counts, left_n
                ) + (right_n / total) * self._impurity_from_counts(
                    right_counts, right_n
                )
                gain = parent_impurity - weighted
                if gain > best_gain:
                    best_gain = gain
                    best_feat = feat_key
                    best_threshold = round((val + next_val) / 2.0, 1)

        if best_feat is None:
            return None

        left_idx = [i for i in range(total) if X[i][best_feat] <= best_threshold]
        right_idx = [i for i in range(total) if X[i][best_feat] > best_threshold]
        if len(left_idx) < self.min_samples_leaf or len(right_idx) < self.min_samples_leaf:
            return None
        return best_feat, best_threshold, best_gain, left_idx, right_idx

    def _format_condition(self, feat_key: str, threshold: float, branch: str) -> str:
        if feat_key == "gender":
            return "Jenis Kelamin = Perempuan" if branch == "left" else "Jenis Kelamin = Laki-laki"
        op = "≤" if branch == "left" else ">"
        if feat_key == "age_months":
            val_str = f"{threshold:.1f}" if threshold % 1 != 0 else f"{int(threshold)}"
            return f"Umur {op} {val_str} bln"
        return f"Tinggi {op} {threshold:.1f} cm"

    def _format_human_reason(
        self, feat_key: str, threshold: float, branch: str, val: float
    ) -> str:
        if feat_key == "gender":
            return (
                "Jenis kelamin balita Perempuan"
                if branch == "left"
                else "Jenis kelamin balita Laki-laki"
            )
        if feat_key == "age_months":
            comp = f"di bawah atau sama dengan {threshold:.1f} bulan" if branch == "left" else f"lebih dari {threshold:.1f} bulan"
            return f"Umur balita ({int(val)} bulan) berada {comp}"
        comp = f"≤ {threshold:.1f} cm" if branch == "left" else f"> {threshold:.1f} cm"
        return f"Tinggi badan ({val:.1f} cm) berada pada rentang {comp}"

    def _compile_rules(self) -> list[dict]:
        rules: list[dict] = []
        if self.root is None:
            return rules

        def walk(node: TreeNode, conditions: list[str]) -> None:
            if node.is_leaf:
                rule_id = f"R{len(rules) + 1:02d}"
                node.rule_id = rule_id
                cond_list = conditions if conditions else ["Semua Balita"]
                info = CLASS_INFO[node.prediction]
                rule_text = f"IF {' AND '.join(cond_list)} THEN {info['label']}"
                rules.append(
                    {
                        "id": rule_id,
                        "node_id": node.node_id,
                        "conditions": list(cond_list),
                        "prediction": node.prediction,
                        "prediction_label": info["label"],
                        "short_label": info["short_label"],
                        "severity": info["severity"],
                        "confidence": round(node.confidence * 100, 1),
                        "support": node.samples,
                        "class_counts": node.class_counts,
                        "rule_text": rule_text,
                    }
                )
                return

            assert node.feature is not None and node.threshold is not None
            left_cond = self._format_condition(node.feature, node.threshold, "left")
            right_cond = self._format_condition(node.feature, node.threshold, "right")
            if node.left is not None:
                walk(node.left, [*conditions, left_cond])
            if node.right is not None:
                walk(node.right, [*conditions, right_cond])

        walk(self.root, [])
        return rules

    def extract_rules(self) -> list[dict]:
        return list(self._rules_cache)

    def predict_with_trace(self, sample: dict[str, float]) -> dict:
        if self.root is None:
            raise RuntimeError("Model belum dilatih.")

        node = self.root
        path_node_ids = [node.node_id]
        trace: list[dict] = []

        while not node.is_leaf:
            assert node.feature is not None and node.threshold is not None
            val = float(sample[node.feature])
            go_left = val <= node.threshold
            branch = "left" if go_left else "right"
            meta = self.feature_meta[node.feature]

            trace.append(
                {
                    "step": len(trace) + 1,
                    "node_id": node.node_id,
                    "feature": node.feature,
                    "feature_label": meta["label"],
                    "student_value": round(val, 1),
                    "threshold": node.threshold,
                    "condition_text": self._format_condition(
                        node.feature, node.threshold, branch
                    ),
                    "human_reason": self._format_human_reason(
                        node.feature, node.threshold, branch, val
                    ),
                    "branch": branch,
                    "impurity": round(node.impurity, 4),
                    "gain": round(node.gain, 4),
                    "samples": node.samples,
                }
            )
            node = node.left if go_left else node.right
            assert node is not None
            path_node_ids.append(node.node_id)

        rule_lookup = {r["id"]: r for r in self._rules_cache}
        matched_rule = rule_lookup[node.rule_id] if node.rule_id else None
        total = node.samples or 1
        probs = {
            cls: round((node.class_counts[cls] / total) * 100, 1)
            for cls in CLASS_ORDER
        }
        info = CLASS_INFO[node.prediction]

        return {
            "prediction": node.prediction,
            "prediction_label": info["label"],
            "short_label": info["short_label"],
            "severity": info["severity"],
            "summary": info["summary"],
            "advice": info["advice"],
            "confidence": round(node.confidence * 100, 1),
            "probabilities": probs,
            "leaf_samples": node.samples,
            "rule_id": node.rule_id,
            "rule_text": matched_rule["rule_text"] if matched_rule else "",
            "path_node_ids": path_node_ids,
            "trace": trace,
        }

    def evaluate(
        self, X_test: list[dict[str, float]], y_test: list[str]
    ) -> dict:
        idx_map = {cls: idx for idx, cls in enumerate(CLASS_ORDER)}
        matrix = [[0 for _ in CLASS_ORDER] for _ in CLASS_ORDER]
        correct = 0

        for sample, actual in zip(X_test, y_test):
            pred = self.predict_with_trace(sample)["prediction"]
            matrix[idx_map[actual]][idx_map[pred]] += 1
            if pred == actual:
                correct += 1

        total = len(y_test) or 1
        accuracy = correct / total

        total_gain = sum(self._impurity_gains.values()) or 1.0
        importance = sorted(
            (
                {
                    "key": key,
                    "label": self.feature_meta[key]["label"],
                    "score": round((val / total_gain) * 100, 1),
                }
                for key, val in self._impurity_gains.items()
            ),
            key=lambda item: item["score"],
            reverse=True,
        )

        return {
            "accuracy": round(accuracy, 4),
            "test_samples": len(y_test),
            "labels": list(CLASS_ORDER),
            "label_names": [CLASS_INFO[c]["short_label"] for c in CLASS_ORDER],
            "confusion_matrix": matrix,
            "feature_importance": importance,
        }

    def to_tree_dict(self) -> dict:
        if self.root is None:
            return {}

        def serialize(node: TreeNode) -> dict:
            info = CLASS_INFO[node.prediction]
            data = {
                "id": node.node_id,
                "depth": node.depth,
                "is_leaf": node.is_leaf,
                "samples": node.samples,
                "class_counts": node.class_counts,
                "prediction": node.prediction,
                "short_label": info["short_label"],
                "severity": info["severity"],
                "confidence": round(node.confidence * 100, 1),
                "impurity": round(node.impurity, 4),
                "rule_id": node.rule_id,
            }
            if not node.is_leaf and node.feature is not None and node.threshold is not None:
                meta = self.feature_meta[node.feature]
                data["feature"] = node.feature
                data["feature_label"] = meta["short_label"]
                data["threshold"] = node.threshold
                data["gain"] = round(node.gain, 4)
                data["left_label"] = self._format_condition(
                    node.feature, node.threshold, "left"
                )
                data["right_label"] = self._format_condition(
                    node.feature, node.threshold, "right"
                )
                data["left"] = serialize(node.left) if node.left else None
                data["right"] = serialize(node.right) if node.right else None
            return data

        return serialize(self.root)
