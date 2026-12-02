# Panduan Presentasi & Belajar — Deteksi Stunting Balita Indonesia

Panduan ringkas ini disusun agar kamu benar-benar paham konsep, alur kode, dan siap menjawab pertanyaan dosen saat presentasi mata kuliah **Sistem Cerdas**.

---

## 1. Ringkasan Proyek (Jawaban Cepat: "Ini Aplikasi Apa?")

- **Judul:** Aplikasi Sistem Cerdas Deteksi Stunting Balita Indonesia (`0–60 bulan`).
- **Metode Sistem Cerdas:** **Knowledge-Based Learning** dengan algoritma **Decision Tree** (mendukung **Entropy / Information Gain** dan **Gini Impurity**).
- **Kenapa masuk *Knowledge-Based*?**
  Sistem tidak menebak secara *black-box*, melainkan **mempelajari ribuan data balita Indonesia** lalu otomatis membentuk **Basis Pengetahuan (*Knowledge Base*)** berupa pohon keputusan dan aturan `IF ... AND ... THEN ...` yang bisa dibaca, diaudit, dan dijelaskan alasannya.
- **Sumber Dataset:** `data/data_balita.csv` (*Stunting Toddler / Balita Detection Indonesia*, Kaggle / Repositori Sains Data ITERA, sesuai standar Permenkes RI No. 2/2020 & WHO).
  - Total data asli: **120.999 balita** (100% berbahasa Indonesia).
  - Sampel terstratifikasi untuk training cepat (< 0,5 detik): **6.000 balita** dengan proporsi kelas identik → dibagi **80% Data Latih (4.800)** dan **20% Data Uji (1.200)**.
  - **3 Input Utama:** `Jenis Kelamin` (Laki-laki / Perempuan), `Umur (0–60 bulan)`, dan `Tinggi Badan (40–128 cm)`.
  - **4 Output Status Gizi:** `Sangat Pendek (Severely Stunted)`, `Pendek (Stunted)`, `Normal`, dan `Tinggi`.

---

## 2. Rumus Inti di Kode (`src/decision_tree.py`)

Saat dosen meminta melihat kode algoritmanya, buka [src/decision_tree.py](src/decision_tree.py):

1. **Entropy** (mengukur tingkat ketidakpastian / keragaman 4 kelas di sebuah simpul):
   $$H(S) = -\sum_{i=1}^{4} p_i \log_2(p_i)$$
   - `Entropy = 0` artinya simpul sudah murni (semua balita di simpul itu 1 status gizi yang sama).
   - Lihat fungsi `entropy()` dan `_impurity_from_counts()`.

2. **Information Gain** (memilih fitur dan batas angka terbaik untuk memecah data):
   $$IG(S, A) = H(S) - \left(\frac{|S_{\text{kiri}}|}{|S|} H(S_{\text{kiri}}) + \frac{|S_{\text{kanan}}|}{|S|} H(S_{\text{kanan}})\right)$$
   - Lihat metode `_find_best_split()`.

3. **Gini Impurity** (opsi pembanding CART yang bisa diganti langsung dari UI):
   $$Gini(S) = 1 - \sum_{i=1}^{4} p_i^2$$

---

## 3. Hasil Evaluasi Nyata (Data Uji 1.200 Balita)

- **Kriteria `Entropy` (`max_depth = 7`):** Akurasi **84,6%** | **88 aturan `IF-THEN`**
- **Kriteria `Gini` (`max_depth = 7`):** Akurasi **83,1%** | **88 aturan `IF-THEN`**
- **Faktor paling dominan:** **Tinggi Badan** (~62%) dan **Umur Balita** (~38%) — sangat masuk akal karena stunting memang ditentukan oleh rasio Tinggi Badan terhadap Umur (`TB/U`).

---

## 4. Cara Menjalankan & Alur Demo 3 Menit

1. Jalankan di terminal:
   ```powershell
   python app.py
   ```
2. Buka browser ke **`http://localhost:8000`**.
3. **Urutan demo di depan dosen:**
   - **Langkah 1 (Halaman `1. Cek Balita`):** Tunjukkan kondisi awal yang bersih/kosong, lalu isi 3 data (atau klik tombol contoh *Balita Normal* → *Indikasi Pendek* → *Sangat Pendek*). Tunjukkan perubahan warna status, alasan bahasa manusia, saran Posyandu, aturan `IF-THEN`, dan **Riwayat Cek** di bawah.
   - **Langkah 2 (Halaman `2. Otak AI & Akurasi`):** Klik **"Lihat Jalur di Pohon AI →"** untuk melihat jalur keputusan menyala hijau lime di diagram SVG. Klik salah satu kotak pohon untuk menunjukkan nilai `Entropy` & `Gain`.
   - **Langkah 3 (Eksperimen Langsung & Bukti Ilmiah):** Coba ganti kedalaman pohon (`4` → `7`) atau `Entropy` → `Gini`, lalu gulir ke bawah untuk menunjukkan daftar aturan `IF-THEN`, akurasi **84,6%**, dan **Confusion Matrix 4×4**.

---

## 5. Prediksi Pertanyaan Dosen & Cara Menjawabnya

1. **"Kenapa inputnya cuma 3 (Jenis Kelamin, Umur, Tinggi Badan)?"**
   - *Jawab:* "Karena secara medis resmi di Indonesia (Permenkes RI No. 2 Tahun 2020 tentang Standar Antropometri Anak), stunting memang diukur dari indeks **Tinggi Badan menurut Umur (TB/U)** berdasarkan jenis kelamin."
2. **"Ini pakai library `scikit-learn` atau bikin sendiri?"**
   - *Jawab:* "Saya tulis sendiri dengan **Python murni** di `src/decision_tree.py` tanpa library ML eksternal—mulai dari perhitungan Entropy, Information Gain, Gini, pemisahan simpul, ekstraksi aturan `IF-THEN`, sampai Confusion Matrix 4×4."
3. **"Kenapa dari 120.999 data diambil sampel 6.000?"**
   - *Jawab:* "Menggunakan *stratified sampling* dengan proporsi 4 kelas yang sama persis dengan dataset aslinya agar proses *learning* di Python murni berjalan di bawah 1 detik saat parameter kedalaman pohon atau kriteria diubah secara langsung waktu demo."
4. **"Kenapa akurasinya naik saat kedalaman pohon ditambah dari 4 ke 7?"**
   - *Jawab:* "Karena standar tinggi balita berubah mulus setiap bulan dari 0 sampai 60 bulan. Pohon yang terlalu dangkal (depth 4) memotong rentang umur terlalu kasar, sedangkan di depth 7 batas umur dan tinggi menjadi lebih presisi (akurasi naik dari ~67% menjadi 84,6%)."
