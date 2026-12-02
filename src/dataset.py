from __future__ import annotations

import csv
import random
from pathlib import Path

CLASS_ORDER: tuple[str, ...] = (
    "severely stunted",
    "stunted",
    "normal",
    "tinggi",
)

CLASS_INFO: dict[str, dict] = {
    "severely stunted": {
        "label": "Sangat Pendek (Severely Stunted)",
        "short_label": "Sangat Pendek",
        "severity": "critical",
        "summary": "Tinggi badan balita jauh di bawah standar usianya (indikasi stunting berat).",
        "advice": [
            "Segera periksakan balita ke Puskesmas atau dokter anak untuk evaluasi menyeluruh.",
            "Lakukan pemantauan tinggi dan berat badan setiap bulan secara ketat di Posyandu.",
            "Prioritaskan asupan protein hewani (telur, ikan, ayam, susu) serta konsultasikan PMT (Pemberian Makanan Tambahan).",
        ],
    },
    "stunted": {
        "label": "Pendek (Stunted)",
        "short_label": "Pendek",
        "severity": "warning",
        "summary": "Tinggi badan balita berada di bawah rentang normal usianya (indikasi stunting).",
        "advice": [
            "Jadwalkan konsultasi gizi di Posyandu atau Puskesmas terdekat.",
            "Tingkatkan kualitas MP-ASI/makanan harian dengan protein hewani, sayur, dan buah secara rutin.",
            "Pantau kurva pertumbuhan di Buku KIA setiap bulan untuk mengejar ketertinggalan tinggi badan.",
        ],
    },
    "normal": {
        "label": "Normal",
        "short_label": "Normal",
        "severity": "normal",
        "summary": "Pertumbuhan tinggi badan balita sesuai dengan standar usianya.",
        "advice": [
            "Pertahankan pola makan bergizi seimbang (karbohidrat, protein hewani, lemak sehat, dan mikronutrien).",
            "Tetap lakukan penimbangan dan pengukuran tinggi badan rutin setiap bulan di Posyandu.",
            "Pastikan jadwal imunisasi lengkap dan waktu tidur anak tercukupi.",
        ],
    },
    "tinggi": {
        "label": "Tinggi",
        "short_label": "Tinggi",
        "severity": "tall",
        "summary": "Pertumbuhan tinggi badan balita berada di atas rata-rata standar usianya.",
        "advice": [
            "Pertahankan asupan nutrisi seimbang agar pertumbuhan tetap proporsional antara tinggi dan berat badan.",
            "Lanjutkan pemantauan rutin di Posyandu untuk memastikan tumbuh kembang tetap optimal.",
        ],
    },
}

FEATURES: list[dict] = [
    {
        "key": "gender",
        "csv_col": "Jenis Kelamin",
        "label": "Jenis Kelamin",
        "short_label": "Jenis Kelamin",
        "type": "binary",
        "min": 0,
        "max": 1,
        "step": 1,
        "unit": "",
        "default": 1,
        "options": [
            {"value": 1, "label": "Laki-laki"},
            {"value": 0, "label": "Perempuan"},
        ],
    },
    {
        "key": "age_months",
        "csv_col": "Umur (bulan)",
        "label": "Umur Balita",
        "short_label": "Umur",
        "type": "number",
        "min": 0,
        "max": 60,
        "step": 1,
        "unit": "bulan",
        "default": 24,
    },
    {
        "key": "height_cm",
        "csv_col": "Tinggi Badan (cm)",
        "label": "Tinggi Badan",
        "short_label": "Tinggi Badan",
        "type": "number",
        "min": 40,
        "max": 128,
        "step": 0.5,
        "unit": "cm",
        "default": 86,
    },
]

SAMPLE_PRESETS: list[dict] = [
    {
        "id": "normal_child",
        "label": "Balita Normal",
        "description": "Laki-laki, 24 bulan, tinggi 87 cm.",
        "values": {"gender": 1, "age_months": 24, "height_cm": 87.0},
    },
    {
        "id": "stunted_child",
        "label": "Indikasi Pendek",
        "description": "Perempuan, 24 bulan, tinggi 78 cm.",
        "values": {"gender": 0, "age_months": 24, "height_cm": 78.0},
    },
    {
        "id": "severe_child",
        "label": "Sangat Pendek",
        "description": "Laki-laki, 36 bulan, tinggi 80 cm.",
        "values": {"gender": 1, "age_months": 36, "height_cm": 80.0},
    },
]


def load_dataset(
    csv_path: str | Path, sample_size: int = 6000, seed: int = 42
) -> tuple[list[dict[str, float]], list[str], dict]:
    path = Path(csv_path)
    grouped: dict[str, list[dict[str, float]]] = {cls: [] for cls in CLASS_ORDER}
    total_raw = 0

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            status = row["Status Gizi"].strip().lower()
            if status not in grouped:
                continue
            total_raw += 1
            gender_raw = row["Jenis Kelamin"].strip().lower()
            sample = {
                "gender": 1.0 if gender_raw == "laki-laki" else 0.0,
                "age_months": float(row["Umur (bulan)"]),
                "height_cm": float(row["Tinggi Badan (cm)"]),
            }
            grouped[status].append(sample)

    raw_counts = {cls: len(grouped[cls]) for cls in CLASS_ORDER}
    rng = random.Random(seed)
    X: list[dict[str, float]] = []
    y: list[str] = []

    if sample_size and sample_size < total_raw:
        allocated: dict[str, int] = {}
        assigned = 0
        for cls in CLASS_ORDER:
            n_cls = max(1, round(sample_size * (raw_counts[cls] / total_raw)))
            allocated[cls] = min(n_cls, raw_counts[cls])
            assigned += allocated[cls]

        diff = sample_size - assigned
        if diff != 0:
            largest = max(CLASS_ORDER, key=lambda c: raw_counts[c])
            allocated[largest] = max(1, allocated[largest] + diff)

        for cls in CLASS_ORDER:
            items = list(grouped[cls])
            rng.shuffle(items)
            chosen = items[: allocated[cls]]
            X.extend(chosen)
            y.extend([cls] * len(chosen))
    else:
        for cls in CLASS_ORDER:
            X.extend(grouped[cls])
            y.extend([cls] * len(grouped[cls]))

    combined = list(zip(X, y))
    rng.shuffle(combined)
    X = [item[0] for item in combined]
    y = [item[1] for item in combined]

    sampled_counts = {cls: y.count(cls) for cls in CLASS_ORDER}
    summary = {
        "source_name": "Stunting Toddler (Balita) Detection Indonesia",
        "source_authors": "Dataset Balita Indonesia — Kaggle / Repositori Sains Data ITERA (Standar Permenkes No. 2/2020 & WHO)",
        "source_url": "https://github.com/sains-data/Stunting_MLOps",
        "total_raw": total_raw,
        "total_sampled": len(y),
        "raw_class_counts": raw_counts,
        "class_counts": sampled_counts,
        "feature_count": len(FEATURES),
    }
    return X, y, summary


def stratified_split(
    X: list[dict[str, float]],
    y: list[str],
    test_ratio: float = 0.2,
    seed: int = 42,
) -> tuple[list[dict[str, float]], list[str], list[dict[str, float]], list[str]]:
    by_class: dict[str, list[int]] = {}
    for idx, label in enumerate(y):
        by_class.setdefault(label, []).append(idx)

    rng = random.Random(seed)
    train_idx: list[int] = []
    test_idx: list[int] = []

    for label in CLASS_ORDER:
        indices = list(by_class.get(label, []))
        rng.shuffle(indices)
        n_test = round(len(indices) * test_ratio)
        test_idx.extend(indices[:n_test])
        train_idx.extend(indices[n_test:])

    rng.shuffle(train_idx)
    rng.shuffle(test_idx)

    return (
        [X[i] for i in train_idx],
        [y[i] for i in train_idx],
        [X[i] for i in test_idx],
        [y[i] for i in test_idx],
    )
