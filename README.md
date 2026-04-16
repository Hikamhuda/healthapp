# Sistem Laporan Kesehatan Lingkungan (Flask)

Aplikasi web sederhana berbasis Python Flask untuk mencatat laporan kesehatan lingkungan dan menyimpan data ke MySQL (AWS RDS).

## Fitur

- Tambah laporan baru.
- Tampilkan daftar laporan.
- Update status laporan (`pending`, `process`, `resolved`).

## Struktur

- `app.py`: Aplikasi Flask utama.
- `templates/index.html`: Halaman web utama.
- `static/style.css`: Styling dasar.
- `schema.sql`: SQL pembuatan database dan tabel.
- `.env.example`: Contoh konfigurasi environment.

## Setup

1. Pastikan Python 3.10+ sudah terpasang.
2. Masuk folder project:
   - `cd healthapp`
3. Buat virtual environment dan aktifkan:
   - Windows PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`
4. Install dependencies:
   - `pip install -r requirements.txt`
5. Buat file `.env` dari `.env.example`, lalu isi kredensial AWS RDS.
6. Jalankan SQL di `schema.sql` pada instance RDS Anda.
7. Jalankan aplikasi:
   - `python app.py`
8. Buka browser ke:
   - `http://localhost:5000`

## Catatan Koneksi AWS RDS

- Pastikan Security Group RDS mengizinkan koneksi dari IP Anda pada port MySQL (umumnya `3306`).
- Pastikan `DB_HOST` menggunakan endpoint RDS yang benar.
- Jika koneksi timeout, biasanya masalah ada di Security Group, Network ACL, atau route VPC.
