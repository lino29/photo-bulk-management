# PasFoto Siswa Batch Manager

Aplikasi desktop lokal untuk membantu operator sekolah mengelola pas foto siswa secara batch. Sistem ini menghapus background, mendeteksi wajah, melakukan crop otomatis sampai area setengah badan, lalu membantu operator mencocokkan foto dengan nama siswa dari Excel/CSV secara manual.

Sistem ini bukan face recognition otomatis. Identitas siswa tetap dipilih oleh operator.

## Fitur Utama

- Membuat dan membuka project lokal.
- Struktur folder project otomatis: `raw/`, `processed/bg_removed/`, `processed/cropped/`, `processed/preview/`, `output/`, `data/`, `logs/`.
- Database SQLite per project.
- Import banyak foto dari folder (`JPG`, `JPEG`, `PNG`).
- Import daftar siswa dari Excel/CSV dengan mapping kolom.
- Batch processing dengan `rembg`, MediaPipe, OpenCV, dan Pillow.
- Fallback tetap berjalan jika `rembg` atau MediaPipe belum tersedia.
- Review dan penamaan manual dengan live search.
- Validasi nama siswa yang sudah dipakai.
- Edit crop manual sederhana.
- Export foto final ke JPG/PNG.
- Export laporan Excel.
- Settings per project.

## Install

```powershell
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## Menjalankan Aplikasi

```powershell
.\.venv\Scripts\python run_app.py
```

## Workflow

1. Buka aplikasi.
2. Klik `Buat Project Baru` atau `Buka Project`.
3. Masuk ke `Import Data`, lalu import folder foto dan file Excel/CSV siswa.
4. Masuk ke `Batch Processing`, klik `Mulai Proses`.
   Pilih `Preset automatic crop` untuk ukuran output dan `Komposisi crop` untuk posisi wajah. Jika preset crop diubah setelah foto pernah diproses, gunakan `Proses Ulang Semua Foto`.
5. Masuk ke `Review & Penamaan`, cari nama siswa, pilih, lalu klik `Simpan & Lanjut`.
6. Masuk ke `Export`, pilih format dan folder output, lalu export foto final.
7. Export laporan Excel untuk mengecek siswa yang sudah atau belum punya foto.

## Format Data Siswa

Kolom minimal:

- `Nama Siswa`

Kolom opsional:

- `NIS`
- `Kelas`

Jika nama kolom berbeda, dialog mapping kolom akan muncul saat import.

## Ukuran Foto

- `3x4`: 900 x 1200 px
- `4x6`: 1200 x 1800 px
- `2x3`: 600 x 900 px
- `Setengah badan`: 1000 x 1500 px
- `Kotak`: 1000 x 1000 px
- `Custom`: lebar dan tinggi bebas

## Komposisi Crop

Automatic crop memakai titik tengah wajah sebagai anchor. Sistem menempatkan titik wajah tersebut ke posisi target sesuai preset komposisi, lalu melakukan zoom in/out otomatis jika ukuran atau posisi wajah belum sesuai.

- `Pas foto dada - kepala dekat atas`: crop rapat untuk foto administrasi.
- `Setengah badan rapat`: lebih banyak badan, tetapi tetap fokus ke wajah.
- `Setengah badan longgar`: badan lebih banyak terlihat.
- `Wajah dan bahu`: crop lebih dekat ke wajah.

## Troubleshooting

- Jika aplikasi gagal membuka foto, cek apakah file rusak atau format bukan JPG/PNG.
- Jika background tidak terhapus, pastikan dependensi `rembg` berhasil terinstall.
- Jika wajah tidak terdeteksi, foto akan masuk status `Perlu Review` dan bisa disesuaikan lewat `Edit Crop`.
- Log error disimpan di folder `logs/processing.log` di dalam project.

## Packaging Windows

```powershell
.\.venv\Scripts\pyinstaller --noconfirm --windowed --name "PasFotoSiswaBatchManager" run_app.py
```
