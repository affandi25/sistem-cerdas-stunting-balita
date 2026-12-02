# 02 — Rancangan Layout & UI Tema Neo-Brutalism (Putih, Hijau Lime & Hitam)

Dokumen ini mengunci sistem visual **Neo-Brutalism 3-Warna** (**Putih `#FFFFFF`**, **Hijau Lime `#B8FF00`**, **Hitam `#000000`**) dan tata letak **2 halaman simpel** untuk aplikasi **Deteksi Stunting Balita Indonesia**.

---

## 1. Sistem Warna (3 Warna Inti — Kontras Tinggi & Konsisten)

| Token | Kode Warna | Peran di UI |
|---|---|---|
| **Canvas & Permukaan** | `#FFFFFF` (Putih Murni) | Latar belakang utama halaman & kartu |
| **Permukaan Sekunder** | `#F4F4F2` (Putih Abu Tipis) | Kotak input, area kosong (*empty state*), dan panel catatan |
| **Aksen Utama** | `#B8FF00` (Hijau Lime) | Tombol aksi utama, tab aktif, jalur aktif pohon AI, status **Normal** |
| **Aksen Hover** | `#A3E600` (Hijau Lime Gelap) | Efek hover tombol lime |
| **Lime Lembut** | `#F2FFD4` (Tint Lime) | Sorotan lembut untuk baris tabel / aturan aktif |
| **Tinta, Border & Shadow** | `#000000` (Hitam Solid) | Teks utama, garis border `2.5px`, *hard shadow* `4px 4px 0 #000000`, status peringatan tinggi |
| **Teks Sekunder** | `#3F3F46` (Abu Gelap) | Subjudul & keterangan pendukung (kontras > 9:1 di atas putih) |

### Pemetaan 4 Status Gizi Tetap Setia pada 3 Warna:
- **Normal:** Kartu **Hijau Lime (`#B8FF00`)**, teks **Hitam (`#000000`)** — langsung terasa aman & positif.
- **Tinggi:** Kartu **Putih (`#FFFFFF`)** + badge **Hijau Lime (`#B8FF00`)**, border hitam solid.
- **Pendek (*Stunted*):** Kartu **Putih Abu (`#F4F4F2`)** + badge **Hitam teks Lime (`#000000` / `#B8FF00`)** — peringatan tegas tanpa merusak palet.
- **Sangat Pendek (*Severely Stunted*):** Kartu **Hitam Solid (`#000000`)**, teks **Putih (`#FFFFFF`)**, angka keyakinan & badge **Hijau Lime (`#B8FF00`)** — kontras maksimal untuk prioritas rujukan!

### Tipografi & Karakter Neo-Brutalism
- **Font Judul & UI:** `Space Grotesk` (tebal, geometris, tegas).
- **Font Aturan `IF-THEN` & Angka:** `JetBrains Mono` (`tabular-nums`).
- **Border:** `2.5px solid #000000`.
- **Hard Offset Shadow:** `5px 5px 0 #000000` pada kartu, `3px 3px 0 #000000` pada tombol; saat diklik bergeser `translate(2px, 2px)` dengan shadow `1px 1px 0 #000000`.

---

## 2. Struktur Header & Navigasi (Cuma 2 Halaman)

```text
+-------------------------------------------------------------------------+
|  [LOGO LIME]  CEK STUNTING BALITA INDONESIA          [ Akurasi: 9x.x% ] |
|               Knowledge-Based Learning · Decision Tree (0 - 60 bulan)   |
+-------------------------------------------------------------------------+
|  [ 1. Cek Balita (LIME) ]     [ 2. Otak AI & Akurasi (PUTIH) ]          |
+-------------------------------------------------------------------------+
```

---

## 3. Sketsa Halaman 1: `Cek Balita`

### A. Kondisi Awal (Sebelum Ada Input — Kanan Kosong & Riwayat Tersembunyi)
```text
+-----------------------------------+  +-----------------------------------+
| ISI 3 DATA BALITA                 |  | HASIL PENGECEKAN                  |
|                                   |  |                                   |
| 1. Jenis Kelamin                  |  |   +---------------------------+   |
| [ Laki-laki ]  [ Perempuan ]      |  |   |   Belum ada balita dicek. |   |
|                                   |  |   |                           |   |
| 2. Umur Balita (0 - 60 bulan)     |  |   |   Isi 3 data di kiri lalu |   |
| [ 24 ] bulan   [====o-------]     |  |   |   klik "Cek Status Balita"|   |
|                                   |  |   |   untuk melihat hasil &   |   |
| 3. Tinggi Badan (40 - 128 cm)     |  |   |   saran di sini.          |   |
| [ 85 ] cm      [======o-----]     |  |   +---------------------------+   |
|                                   |  |                                   |
| [   CEK STATUS BALITA -> (LIME) ] |  |                                   |
|                                   |  |                                   |
| Contoh cepat (untuk demo):        |  |                                   |
| [Normal] [Pendek] [Sangat Pendek] |  |                                   |
+-----------------------------------+  +-----------------------------------+
```

### B. Kondisi Setelah Klik `Cek Status Balita`
```text
+-----------------------------------+  +-----------------------------------+
| ISI 3 DATA BALITA                 |  | HASIL PENGECEKAN                  |
|                                   |  |                                   |
| 1. Jenis Kelamin                  |  | +-------------------------------+ |
| [ Laki-laki* ] [ Perempuan ]      |  | | STATUS: NORMAL       [96.4%]  | |
|                                   |  | | (Kartu LIME / HITAM sesuai    | |
| 2. Umur Balita (0 - 60 bulan)     |  | |  kategori status gizi)        | |
| [ 24 ] bulan   [====o-------]     |  | +-------------------------------+ |
|                                   |  |                                   |
| 3. Tinggi Badan (40 - 128 cm)     |  | KENAPA HASILNYA BEGINI?           |
| [ 86 ] cm      [======o-----]     |  | 1. Tinggi badan > 81.5 cm (86 cm) |
|                                   |  | 2. Umur balita <= 28 bln (24 bln) |
| [   CEK STATUS BALITA -> (LIME) ] |  |                                   |
| [ Reset ]                         |  | +-------------------------------+ |
|                                   |  | | SARAN TINDAK LANJUT           | |
| Contoh cepat (untuk demo):        |  | | • Pertahankan pola makan gizi | |
| [Normal*] [Pendek] [Sangat Pendek]|  | | • Rutin timbang di Posyandu   | |
+-----------------------------------+  | +-------------------------------+ |
                                       |                                   |
                                       | ATURAN AI [R12]:                  |
                                       | IF Tinggi > 81.5 AND Umur <= 28...|
                                       | [ Lihat Jalur di Pohon AI -> ]    |
                                       +-----------------------------------+

+--------------------------------------------------------------------------+
| RIWAYAT CEK SESI INI (muncul otomatis setelah minimal 1 pengecekan)      |
| #1 · Laki-laki · 24 bln · 86 cm  → [ NORMAL ]        [Muat Ulang]        |
+--------------------------------------------------------------------------+
```

---

## 4. Sketsa Halaman 2: `Otak AI & Akurasi` (Untuk Presentasi Dosen)

```text
+--------------------------------------------------------------------------+
| 1. POHON KEPUTUSAN (SVG NEO-BRUTALISM)                                   |
| Kriteria: [ Entropy* ][ Gini ]    Kedalaman: [ 4 ][ 5* ][ 6 ][ 7 ]       |
+--------------------------------------------------------------------------+
|   • Jalur aktif disorot dengan kotak HIJAU LIME & garis HITAM TEBAL      |
|   • Simpul daun memakai warna status (Lime / Putih / Abu / Hitam)        |
|   • Klik simpul mana saja → muncul detail Sampel, Entropy/Gini & Gain    |
+--------------------------------------------------------------------------+

+--------------------------------------------------------------------------+
| 2. DAFTAR ATURAN BASIS PENGETAHUAN (IF-THEN)                             |
| Filter: [ Semua* ][ Sangat Pendek ][ Pendek ][ Normal ][ Tinggi ]        |
| (Aturan yang sedang aktif dari Halaman 1 otomatis ditandai HIJAU LIME)   |
+--------------------------------------------------------------------------+

+--------------------------------------------------------------------------+
| 3. AKURASI & INFO DATASET                                                |
| [ Akurasi Uji ]  [ Data Latih: 4.800 ]  [ Data Uji: 1.200 ]              |
| [ Tabel Confusion Matrix 4x4 ]    [ Info data_balita.csv (120.999 data) ]|
+--------------------------------------------------------------------------+
```
