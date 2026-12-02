# 01 — Konsep Sistem & Alur Kerja (Deteksi Stunting Balita Indonesia)

**Mata Kuliah:** Sistem Cerdas (Semester 5)  
**Metode:** Knowledge-Based Learning — Decision Tree (`Entropy / Information Gain` & `Gini Impurity`)  
**Dataset:** `data/data_balita.csv` (*Stunting Toddler / Balita Detection*, 120.999 data balita berbahasa Indonesia, standar Permenkes RI No. 2/2020 & WHO)

---

## 1. Masalah yang Diselesaikan

Menyediakan aplikasi sederhana seperti **alat bantu kader Posyandu / orang tua** untuk mengecek status pertumbuhan balita (`0–60 bulan`) berdasarkan **3 data utama**:
1. **Jenis Kelamin** (`laki-laki` / `perempuan`)
2. **Umur Balita** (`0 – 60 bulan`)
3. **Tinggi Badan** (`40 – 128 cm`)

Sistem akan mengelompokkan balita ke dalam **4 kategori status gizi**:
- **Sangat Pendek** (`severely stunted`)
- **Pendek** (`stunted`)
- **Normal** (`normal`)
- **Tinggi** (`tinggi`)

---

## 2. Alur Kerja Sistem (*End-to-End Flow*)

```text
[1. Dataset data_balita.csv (120.999 baris)]
                 │
                 ▼  (Stratified sampling 6.000 data representatif → 80% Latih / 20% Uji)
[2. Mesin Learning: Decision Tree Python Murni]
     • Menghitung Entropy & Information Gain (atau Gini)
     • Membentuk Pohon Keputusan & Basis Pengetahuan (Aturan IF-THEN)
                 │
                 ▼
[3. Pengguna Membuka Halaman 1: "Cek Balita"]
     • Kondisi awal: panel hasil & riwayat masih KOSONG (menunggu input)
     • Pengguna memilih Jenis Kelamin + Umur + Tinggi Badan → klik "Cek Status Balita"
                 │
                 ▼
[4. Inferensi & Penjelasan Transparan]
     • Sistem menelusuri Pohon Keputusan dari akar ke daun
     • Menampilkan: Status Gizi + Keyakinan (%) + Alasan + Aturan IF-THEN + Saran Tindakan
     • Mencatat hasil ke Riwayat Cek Sesi Ini
```

---

## 3. Pembagian Dataset & Performa

- **File Sumber:** `data/data_balita.csv` (120.999 baris asli: `normal` 67.755, `severely stunted` 19.869, `tinggi` 19.560, `stunted` 13.815).
- **Stratified Sampling (6.000 data, seed tetap `42`):**
  - Mengambil proporsi yang **persis sama** untuk keempat kelas agar proses *learning* di Python murni berjalan super cepat (< 0,5 detik) saat kamu mengganti kedalaman pohon (`4`, `5`, `6`, `7`) atau kriteria (`Entropy` / `Gini`) di depan dosen.
  - **Data Latih (80%):** 4.800 balita.
  - **Data Uji (20%):** 1.200 balita (belum pernah dilihat sistem saat *learning*, dipakai menghitung Akurasi & Confusion Matrix 4×4).

---

## 4. Arsitektur Teknis (Ringkas & Tanpa `pip install`)

- **Backend & AI Engine (`Python 3.14` Standard Library saja):**
  - `src/dataset.py` — Loader `data_balita.csv`, *stratified sampling*, *stratified split* 80/20, dan definisi saran tindakan per status gizi.
  - `src/decision_tree.py` — Implementasi murni **Multi-Class Decision Tree** (4 kelas), mendukung `entropy` & `gini`, ekstraksi aturan `IF-THEN`, jejak penalaran (*trace*), serta evaluasi 4×4 *Confusion Matrix*.
  - `src/service.py` & `app.py` — Validasi input, *caching* model per `(max_depth, criterion)`, dan server HTTP lokal (`http://localhost:8000`).
- **Frontend (`web/`):**
  - HTML5 + CSS3 (**Neo-Brutalism Light**) + Vanilla JavaScript + SVG pohon keputusan interaktif.
- **Pengujian (`tests/`):**
  - Unit test otomatis untuk memastikan dataset, algoritma Decision Tree, aturan `IF-THEN`, dan API selalu benar.
