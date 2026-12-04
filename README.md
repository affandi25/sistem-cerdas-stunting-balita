# Cek Stunting Balita Indonesia — Knowledge-Based Learning (Decision Tree)

Aplikasi Sistem Cerdas berbasis **Knowledge-Based Learning** dengan algoritma **Decision Tree** (Python murni tanpa library ML eksternal) untuk mendeteksi status gizi balita usia 0–60 bulan berdasarkan dataset publik balita Indonesia.

## Fitur Utama
- **1. Cek Balita:** Input 3 data utama (*Jenis Kelamin*, *Umur 0–60 bulan*, *Tinggi Badan 40–128 cm*) → menghasilkan klasifikasi status gizi (*Sangat Pendek*, *Pendek*, *Normal*, *Tinggi*), tingkat keyakinan, alasan bahasa manusia, saran tindak lanjut Posyandu, aturan `IF-THEN`, dan riwayat cek sesi.
- **2. Otak AI & Akurasi:** Visualisasi Pohon Keputusan SVG interaktif dengan sorotan jalur aktif, pengaturan kriteria (`Entropy / Information Gain` & `Gini Impurity`) dan kedalaman pohon (`4–7`), daftar aturan Basis Pengetahuan `IF-THEN`, serta evaluasi akurasi dan *Confusion Matrix 4×4*.

## Tech Stack
- **Backend & Mesin AI:** Python 3.14 Standard Library (`csv`, `math`, `random`, `json`, `http.server`, `unittest`) — zero `pip install`.
- **Frontend:** HTML5, CSS3 (Neo-Brutalism: Putih, Hijau Lime, Hitam), Vanilla JavaScript, dan SVG interaktif.
- **Dataset:** `data/data_balita.csv` (120.999 data balita Indonesia, standar Permenkes RI No. 2/2020 & WHO).

## Cara Menjalankan

### 1. Versi Streamlit (Sesuai Deploy Streamlit Community Cloud)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### 2. Versi Lokal Tanpa `pip install` (Python Standard Library)
```bash
python app.py
```
Buka browser ke `http://localhost:8000`.

## Menjalankan Unit Test
```bash
python -m unittest discover -s tests -v
```

## Dokumentasi
- `docs/01-KONSEP-DAN-ALUR.md`
- `docs/02-RANCANGAN-UI-NEOBRUTALISM.md`
- `docs/03-ARSITEKTUR-SISTEM.md`
- `PANDUAN_PRESENTASI.md`
