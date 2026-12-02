# 03 — Arsitektur Sistem (Deteksi Stunting Balita Indonesia)

Dokumen ini menjelaskan struktur kode, alur data antar-lapisan, kontrak API, dan strategi pengujian aplikasi **Deteksi Stunting Balita Indonesia** berbasis **Knowledge-Based Learning (Decision Tree)**.

---

## 1. Diagram Arsitektur Keseluruhan

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    BROWSER PENGGUNA (web/)                              │
│  index.html + styles.css (Neo-Brutalism: Putih, Hijau Lime, Hitam)      │
│  app.js (State 2 Halaman, Form 3 Input, Riwayat Sesi)                   │
│  tree_viz.js (Visualisasi SVG Pohon Keputusan & Sorot Jalur Aktif)      │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │  HTTP JSON (localhost:8000)
                                │  • GET  /api/model?max_depth=5&criterion=entropy
                                │  • POST /api/predict
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                PYTHON HTTP SERVER (app.py)                              │
│  ThreadingHTTPServer (Python Standard Library — 0 external packages)    │
│  • dispatch_api()  : routing & validasi payload JSON                    │
│  • _serve_static() : menyajikan file di web/ dengan proteksi path       │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                MODEL SERVICE & CACHE (src/service.py)                   │
│  • Memuat dataset sekali saat startup                                   │
│  • Cache model per kombinasi (max_depth: 4..7, criterion: entropy/gini) │
│  • Validasi input: gender (0/1), age_months (0..60), height_cm (40..128)│
└───────────────┬─────────────────────────────────────┬───────────────────┘
                │                                     │
                ▼                                     ▼
┌───────────────────────────────────┐   ┌─────────────────────────────────┐
│  DATASET LOADER (src/dataset.py)  │   │  AI ENGINE (src/decision_tree)  │
│  • Baca data/data_balita.csv      │   │  • Multi-Class Decision Tree    │
│    (120.999 data balita Indonesia)│   │    (4 kelas status gizi)        │
│  • Stratified sample → 6.000 data │   │  • entropy() & gini() murni     │
│  • Stratified split 80% / 20%     │   │  • extract_rules() → IF-THEN    │
│    (4.800 latih / 1.200 uji)      │   │  • predict_with_trace()         │
│  • Metadata saran tindakan        │   │  • evaluate() → Matrix 4×4      │
└───────────────────────────────────┘   └─────────────────────────────────┘
```

---

## 2. Struktur Folder Proyek Final

```text
projek/
├── app.py                          # Entry point server: cukup jalankan `python app.py`
├── PANDUAN_PRESENTASI.md           # Materi belajar, rumus, skenario demo & Q&A dosen
├── data/
│   └── data_balita.csv             # Dataset publik balita Indonesia (120.999 baris)
├── docs/
│   ├── 01-KONSEP-DAN-ALUR.md       # Konsep sistem & alur kerja
│   ├── 02-RANCANGAN-UI-NEOBRUTALISM.md # Sistem desain Putih-Lime-Hitam & wireframe 2 halaman
│   └── 03-ARSITEKTUR-SISTEM.md     # Dokumen arsitektur ini
├── src/
│   ├── __init__.py
│   ├── dataset.py                  # Loader CSV, stratified sample & split, preset & saran gizi
│   ├── decision_tree.py            # Algoritma Decision Tree 4-kelas (Python murni)
│   └── service.py                  # Validasi input, caching model, pembentuk JSON response
├── web/
│   ├── index.html                  # 2 Halaman: (1) Cek Balita, (2) Otak AI & Akurasi
│   ├── styles.css                  # Neo-Brutalism (Canvas #FFFFFF, Lime #B8FF00, Hitam #000000)
│   ├── tree_viz.js                 # Renderer pohon keputusan SVG Neo-Brutalism
│   └── app.js                      # Logika UI, empty state awal, riwayat cek sesi
└── tests/
    ├── test_dataset.py             # Uji loader CSV, sampling 6.000, split 80/20
    ├── test_decision_tree.py       # Uji Entropy/Gini, akurasi 4-kelas, integritas aturan
    └── test_api.py                 # Uji endpoint GET /api/model & POST /api/predict + error 400
```

---

## 3. Kontrak API JSON

### A. `GET /api/model?max_depth=5&criterion=entropy`
- **Validasi:** `max_depth` ∈ `{4, 5, 6, 7}`, `criterion` ∈ `{"entropy", "gini"}`. Di luar itu → HTTP `400`.
- **Response (`200 OK`):**
  ```json
  {
    "config": { "max_depth": 5, "criterion": "entropy" },
    "dataset": {
      "source_name": "Stunting Toddler (Balita) Detection Indonesia",
      "total_raw": 120999,
      "total_sampled": 6000,
      "train_samples": 4800,
      "test_samples": 1200,
      "class_counts": { "normal": 3360, "severely stunted": 985, "tinggi": 970, "stunted": 685 }
    },
    "presets": [ ... ],
    "metrics": {
      "accuracy": 0.91,
      "labels": ["severely stunted", "stunted", "normal", "tinggi"],
      "confusion_matrix": [[...], [...], [...], [...]],
      "feature_importance": [ ... ]
    },
    "rules": [ ... ],
    "rule_count": 24,
    "tree": { ... }
  }
  ```

### B. `POST /api/predict`
- **Request Body:**
  ```json
  {
    "features": {
      "gender": 1,
      "age_months": 24,
      "height_cm": 78.0
    },
    "max_depth": 5,
    "criterion": "entropy"
  }
  ```
  *(Catatan: `gender`: `1` = Laki-laki, `0` = Perempuan; `age_months`: `0–60`; `height_cm`: `40–128`.)*
- **Response (`200 OK`):**
  ```json
  {
    "prediction": "stunted",
    "prediction_label": "Pendek (Stunted)",
    "severity": "warning",
    "confidence": 92.4,
    "probabilities": { "severely stunted": 3.1, "stunted": 92.4, "normal": 4.5, "tinggi": 0.0 },
    "advice": ["...", "..."],
    "rule_id": "R08",
    "rule_text": "IF ... THEN Pendek (Stunted)",
    "leaf_samples": 145,
    "path_node_ids": [0, 1, 4, 9],
    "trace": [ ... ]
  }
  ```

---

## 4. Keamanan & Kualitas Kode

- **Zero external dependencies:** 100% Python Standard Library (`csv`, `math`, `random`, `json`, `http.server`, `unittest`) — pasti jalan di Python 3.14 tanpa error `pip`.
- **Proteksi input & file:** Validasi ketat rentang angka & tipe data (HTTP `400` dengan pesan jelas dalam bahasa Indonesia), batas ukuran payload JSON (`64 KB`), dan pencegahan *path traversal* di static file handler.
- **TDD & Verifikasi:** Seluruh perubahan backend diuji dengan `python -m unittest discover -s tests -v`, dan seluruh JavaScript dicek dengan `node --check`.
