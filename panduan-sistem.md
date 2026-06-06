Berikut rancangan sistem yang cocok untuk kebutuhan Anda. Saya sarankan sistem ini dibuat sebagai **aplikasi desktop Windows berbasis batch processing**, karena foto pas siswa biasanya berjumlah banyak, ukuran file besar, dan lebih aman diproses secara lokal tanpa upload ke server.

## 1. Konsep Nama Sistem

Nama sementara yang cocok:

**PasFoto Siswa Batch Manager**

Fungsi utama sistem:

> Aplikasi untuk mengelola foto siswa secara kolektif, mulai dari import foto mentah, hapus background otomatis, crop otomatis berdasarkan posisi wajah, pencocokan nama siswa secara manual, sampai export foto akhir dengan nama file yang rapi.

Sistem ini **bukan face recognition otomatis**, tetapi **human-assisted labeling**. Artinya sistem membantu memproses foto, lalu manusia tetap menentukan nama siswa agar tidak salah identitas.

---

## 2. Masalah yang Diselesaikan

Masalah utama:

1. Foto siswa masih memiliki background berbeda-beda.
2. Crop pas foto masih manual dan memakan waktu.
3. Penamaan file sering lambat, rawan salah ketik, dan sulit jika jumlah siswa banyak.
4. Operator harus mencocokkan foto dengan daftar nama siswa satu per satu.
5. Hasil akhir harus siap dipakai untuk administrasi sekolah, kartu pelajar, database siswa, ijazah, atau arsip.

Solusi sistem:

1. Sistem memproses semua foto secara otomatis.
2. Background dihapus otomatis.
3. Wajah dideteksi untuk menentukan titik tengah crop.
4. Foto dipotong otomatis sampai area setengah badan.
5. Operator tinggal mencari nama siswa dari daftar Excel/CSV dan menetapkan nama ke foto.
6. Sistem export hasil akhir dengan format nama file yang konsisten.

---

## 3. Teknologi yang Cocok

Saya sarankan menggunakan stack berikut:

| Bagian                 | Teknologi                            |
| ---------------------- | ------------------------------------ |
| Aplikasi desktop       | Python + PySide6 / PyQt              |
| Hapus background       | `rembg`                              |
| Deteksi wajah          | MediaPipe Face Detection / Face Mesh |
| Crop dan resize gambar | OpenCV                               |
| Import Excel/CSV       | Pandas + OpenPyXL                    |
| Database lokal         | SQLite                               |
| Export file            | Python Pillow / OpenCV               |
| Packaging Windows      | PyInstaller                          |

Alasannya: `rembg` memang dibuat untuk background removal dan berjalan dengan ONNX Runtime, sehingga cocok untuk pemrosesan gambar lokal di komputer. ([GitHub][1]) MediaPipe Face Mesh dapat mendeteksi banyak landmark wajah secara real-time, sehingga cocok untuk menentukan posisi wajah dan titik tengah crop. ([GitHub][2]) OpenCV cocok dipakai untuk image processing seperti resize, crop, konversi warna, validasi dimensi, dan manipulasi gambar. ([GitHub][3])

---

## 4. Alur Kerja Sistem

Alur ideal aplikasinya:

```mermaid
flowchart TD
    A[Import Foto Mentah] --> B[Import Daftar Nama Excel/CSV]
    B --> C[Validasi Data Nama Siswa]
    A --> D[Batch Processing Foto]
    D --> E[Hapus Background Otomatis]
    E --> F[Deteksi Wajah]
    F --> G[Auto Crop Setengah Badan]
    G --> H[Preview Foto Hasil]
    C --> I[Panel Pencarian Nama Siswa]
    H --> J[Manual Matching Foto dengan Nama]
    I --> J
    J --> K[Simpan Assignment]
    K --> L[Export Foto Final]
    L --> M[Folder Hasil: Nama Siswa.jpg]
```

---

## 5. Modul Utama Sistem

### A. Modul Import Foto

Fungsi:

1. Import banyak foto sekaligus.
2. Support format `.jpg`, `.jpeg`, `.png`.
3. Menampilkan jumlah foto yang berhasil dibaca.
4. Menandai foto yang gagal dibaca.
5. Menyimpan path foto asli ke database.

Contoh tampilan data:

| No | Preview | Nama File Asli | Status         |
| -- | ------- | -------------- | -------------- |
| 1  | Foto    | IMG_001.jpg    | Belum Diproses |
| 2  | Foto    | IMG_002.jpg    | Belum Diproses |

---

### B. Modul Import Daftar Nama

Daftar nama siswa diambil dari Excel atau CSV.

Contoh format file Excel:

| No | NIS   | Nama Siswa        | Kelas |
| -- | ----- | ----------------- | ----- |
| 1  | 10231 | Andi Saputra      | IX A  |
| 2  | 10232 | Bunga Lestari     | IX A  |
| 3  | 10233 | Christian Tumundo | IX B  |

Kolom minimal yang dibutuhkan:

1. `Nama Siswa`
2. `Kelas`
3. `NIS` jika ada

Sistem sebaiknya punya fitur **mapping kolom**, agar jika nama kolom Excel berbeda, operator tetap bisa memilih kolom mana yang dianggap sebagai nama siswa.

---

### C. Modul Background Removal

Fungsi:

1. Menghapus background foto siswa.
2. Menyimpan hasil sebagai PNG transparan.
3. Memberi opsi background akhir:

   * Transparan
   * Putih
   * Biru
   * Merah
   * Custom warna

Output antara:

```text
/raw/IMG_001.jpg
/processed/bg_removed/IMG_001.png
```

---

### D. Modul Deteksi Wajah

Fungsi:

1. Mendeteksi posisi wajah.
2. Menentukan titik tengah wajah.
3. Menentukan ukuran crop berdasarkan wajah.
4. Memberi status jika wajah tidak terdeteksi.

Contoh status:

| Foto        | Status Deteksi         |
| ----------- | ---------------------- |
| IMG_001.jpg | Wajah Terdeteksi       |
| IMG_002.jpg | Wajah Tidak Terdeteksi |
| IMG_003.jpg | Lebih dari 1 Wajah     |

Jika wajah tidak terdeteksi, foto masuk ke tab **Perlu Review Manual**.

---

### E. Modul Auto Crop Setengah Badan

Logika crop yang cocok:

1. Ambil titik tengah wajah.
2. Buat area crop portrait.
3. Posisi wajah diletakkan di bagian atas-tengah, bukan pas di tengah gambar.
4. Area bawah diperpanjang sampai dada/setengah badan.
5. Hasil disesuaikan ke ukuran pas foto.

Rumus sederhana:

```text
face_center_x = titik tengah wajah
face_center_y = titik tengah wajah

crop_width  = lebar wajah x 4 sampai 5
crop_height = crop_width x rasio pas foto

crop_top    = face_center_y - tinggi_wajah x 1.6
crop_bottom = crop_top + crop_height
```

Untuk ukuran output, bisa dibuat preset:

| Preset | Rasio |   Ukuran Pixel |
| ------ | ----: | -------------: |
| 3x4    |   3:4 |  900 x 1200 px |
| 4x6    |   2:3 | 1200 x 1800 px |
| 2x3    |   2:3 |   600 x 900 px |
| Custom | Bebas |         Manual |

---

## 6. Desain Tampilan Aplikasi

### Halaman 1 — Dashboard Project

Isi:

1. Tombol **Buat Project Baru**
2. Tombol **Buka Project**
3. Informasi jumlah foto
4. Informasi jumlah nama siswa
5. Progress proses otomatis
6. Ringkasan:

   * Total foto
   * Sudah diproses
   * Sudah diberi nama
   * Belum diberi nama
   * Perlu review

---

### Halaman 2 — Import Data

Layout:

```text
+--------------------------------------------------+
| Import Data                                      |
+----------------------+---------------------------+
| Import Foto          | Import Daftar Nama        |
| [Pilih Folder Foto]  | [Upload Excel/CSV]        |
| Total: 250 foto      | Total: 250 siswa          |
|                      |                           |
| Preview Foto Mentah  | Preview Tabel Nama        |
+----------------------+---------------------------+
| [Lanjut ke Proses Otomatis]                      |
+--------------------------------------------------+
```

---

### Halaman 3 — Batch Processing

Isi:

1. Progress bar proses foto.
2. Daftar foto sedang diproses.
3. Status:

   * Removing background
   * Detecting face
   * Cropping
   * Done
   * Failed
4. Tombol:

   * Mulai Proses
   * Pause
   * Stop
   * Proses Ulang Foto Gagal

---

### Halaman 4 — Review dan Penamaan Manual

Ini halaman paling penting.

Layout yang saya sarankan:

```text
+---------------------------------------------------------------+
| Review & Penamaan Foto Siswa                                  |
+-----------------------------------+---------------------------+
| FOTO SISWA                        | DATA NAMA SISWA           |
|                                   |                           |
| [Preview Foto Hasil Crop]         | Search Nama: [_________]  |
|                                   |                           |
| [Sebelumnya] [Berikutnya]         | Hasil Pencarian:          |
|                                   | - Andi Saputra IX A       |
| Status: Belum diberi nama         | - Andi Setiawan IX B      |
|                                   | - Andre Lumenta IX A      |
| [Lihat Asli] [Edit Crop]          |                           |
|                                   | [Pilih Nama]              |
+-----------------------------------+---------------------------+
| Nama Terpilih: Andi Saputra                                   |
| [Simpan & Lanjut] [Lewati] [Tandai Review]                    |
+---------------------------------------------------------------+
```

Fitur penting di halaman ini:

1. **Live search nama siswa**
2. Preview foto besar
3. Tombol simpan dan lanjut otomatis
4. Status nama sudah digunakan
5. Peringatan jika nama yang sama dipakai dua kali
6. Shortcut keyboard:

   * `Enter` = Simpan & lanjut
   * `Ctrl + F` = Cari nama
   * `←` = Foto sebelumnya
   * `→` = Foto berikutnya
   * `R` = Tandai review

---

### Halaman 5 — Edit Manual Crop

Fitur:

1. Geser posisi crop.
2. Zoom in/out.
3. Atur tinggi area badan.
4. Reset ke auto crop.
5. Simpan hasil edit.

Ini penting karena tidak semua foto akan sempurna diproses otomatis, apalagi jika posisi badan miring, wajah terlalu kecil, atau foto diambil dari sudut berbeda.

---

### Halaman 6 — Export Hasil

Pengaturan export:

1. Format file:

   * JPG
   * PNG
2. Background:

   * Putih
   * Biru
   * Merah
   * Transparan
3. Ukuran:

   * 3x4
   * 4x6
   * Custom
4. Format nama file:

   * `{nama_siswa}.jpg`
   * `{kelas}_{nama_siswa}.jpg`
   * `{nis}_{nama_siswa}.jpg`
   * `{kelas}_{nis}_{nama_siswa}.jpg`

Contoh hasil export:

```text
/output/
  IX_A_10231_Andi_Saputra.jpg
  IX_A_10232_Bunga_Lestari.jpg
  IX_B_10233_Christian_Tumundo.jpg
```

---

## 7. Struktur Database

Gunakan SQLite agar project bisa disimpan dan dibuka lagi.

### Tabel `students`

| Field       | Fungsi                          |
| ----------- | ------------------------------- |
| id          | ID siswa                        |
| nis         | Nomor induk                     |
| name        | Nama siswa                      |
| class_name  | Kelas                           |
| is_assigned | Status sudah dipakai atau belum |

### Tabel `photos`

| Field               | Fungsi                        |
| ------------------- | ----------------------------- |
| id                  | ID foto                       |
| original_path       | Lokasi foto asli              |
| bg_removed_path     | Lokasi hasil hapus background |
| cropped_path        | Lokasi hasil crop             |
| final_path          | Lokasi hasil export           |
| face_detected       | Status deteksi wajah          |
| processing_status   | Status proses                 |
| assigned_student_id | ID siswa yang dipilih         |
| review_status       | Normal / Perlu Review         |

---

## 8. Struktur Folder Project

```text
Project_PasFoto_Siswa/
│
├── raw/
│   ├── IMG_001.jpg
│   ├── IMG_002.jpg
│
├── processed/
│   ├── bg_removed/
│   ├── cropped/
│   └── preview/
│
├── output/
│   ├── IX_A_10231_Andi_Saputra.jpg
│
├── data/
│   ├── students.xlsx
│   └── project.sqlite
│
└── logs/
    └── processing.log
```

---

## 9. Arsitektur Sistem

```mermaid
flowchart LR
    UI[Desktop UI PySide6/PyQt] --> Project[Project Manager]
    Project --> Importer[Import Foto & Excel/CSV]
    Project --> Queue[Batch Processing Queue]

    Queue --> BG[Background Removal Service]
    Queue --> Face[Face Detection Service]
    Queue --> Crop[Auto Crop Service]
    Queue --> QC[Quality Check Service]

    BG --> Storage[File Storage]
    Face --> Storage
    Crop --> Storage

    Importer --> DB[(SQLite Database)]
    UI --> DB
    UI --> Naming[Manual Naming Module]
    Naming --> DB

    DB --> Exporter[Export Service]
    Storage --> Exporter
    Exporter --> Output[Final Output Folder]
```

---

## 10. Status Foto dalam Sistem

Agar operator mudah bekerja, setiap foto harus punya status.

| Status           | Arti                           |
| ---------------- | ------------------------------ |
| Belum Diproses   | Foto baru diimport             |
| Diproses         | Sedang hapus background/crop   |
| Selesai Diproses | Siap diberi nama               |
| Perlu Review     | Ada masalah deteksi/crop       |
| Sudah Dinamai    | Sudah dipasangkan dengan siswa |
| Siap Export      | Foto sudah final               |
| Exported         | Sudah masuk folder hasil       |

---

## 11. Fitur yang Sangat Disarankan

Selain fitur utama, tambahkan fitur berikut:

1. **Auto skip nama yang sudah digunakan**
   Agar nama siswa tidak dipakai dua kali.

2. **Filter foto belum diberi nama**
   Supaya operator fokus menyelesaikan sisa foto.

3. **Filter siswa belum punya foto**
   Berguna untuk mengecek siapa yang belum difoto.

4. **Preview sebelum/sesudah**
   Operator bisa membandingkan foto asli dan hasil crop.

5. **Batch reprocess**
   Jika operator mengganti warna background atau ukuran foto, sistem bisa proses ulang tanpa import ulang.

6. **Export laporan Excel**
   Berisi daftar siswa, status foto, dan nama file final.

Contoh laporan:

| Nama Siswa        | Kelas | Status Foto | File                   |
| ----------------- | ----- | ----------- | ---------------------- |
| Andi Saputra      | IX A  | Ada         | IX_A_Andi_Saputra.jpg  |
| Bunga Lestari     | IX A  | Ada         | IX_A_Bunga_Lestari.jpg |
| Christian Tumundo | IX B  | Belum Ada   | -                      |

---

## 12. MVP yang Paling Cocok Dibuat Pertama

Untuk versi awal, jangan langsung terlalu kompleks. Buat MVP seperti ini:

### Versi 1

1. Import folder foto.
2. Import daftar nama dari Excel/CSV.
3. Hapus background otomatis.
4. Deteksi wajah otomatis.
5. Auto crop 3x4 atau 4x6.
6. Halaman preview foto.
7. Search nama siswa.
8. Simpan pasangan foto + nama.
9. Export hasil dengan nama file otomatis.

### Versi 2

1. Edit crop manual.
2. Custom warna background.
3. Laporan siswa belum punya foto.
4. Batch reprocess.
5. Keyboard shortcut.
6. Quality check foto buram/gelap.

### Versi 3

1. Deteksi duplikat foto.
2. Auto grouping berdasarkan wajah mirip.
3. Template pas foto sekolah.
4. Export ZIP.
5. Multi-project per sekolah/tahun ajaran.

---

## 13. Kesimpulan Desain Sistem

Desain sistem yang paling cocok adalah:

> **Aplikasi desktop lokal berbasis batch processing dengan human-in-the-loop naming.**

AI/computer vision digunakan untuk:

1. Menghapus background.
2. Mendeteksi wajah.
3. Menentukan crop otomatis.
4. Menyiapkan foto final.

Manusia tetap digunakan untuk:

1. Memastikan identitas siswa.
2. Memilih nama dari daftar.
3. Mengoreksi crop jika hasil otomatis kurang tepat.

Dengan desain ini, sistem akan jauh lebih aman, cepat, dan realistis untuk kebutuhan sekolah karena tidak bergantung pada internet, tidak perlu face recognition yang rumit, dan tetap menjaga akurasi penamaan siswa.

[1]: https://github.com/danielgatis/rembg "GitHub - danielgatis/rembg: Rembg is a tool to remove images background · GitHub"
[2]: https://github.com/google-ai-edge/mediapipe/blob/master/docs/solutions/face_mesh.md "mediapipe/docs/solutions/face_mesh.md at master · google-ai-edge/mediapipe · GitHub"
[3]: https://github.com/opencv/opencv "GitHub - opencv/opencv: Open Source Computer Vision Library · GitHub"
