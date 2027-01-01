# Product Price Monitoring System (UAS Automation Systems)

Project UAS Mata Kuliah **Automation Systems** — Teknik Informatika, Universitas Pelita Bangsa (Semester Ganjil TA 2026/2027).

## Anggota Kelompok
- **Muhammad Rizky Efendi** (312310252)
- **Muhammad Hilman Hasabi** (312310235)
- **Naswa Apriyansyah** (312310259)

## Fitur & Integrasi Materi Wajib
1. **Scraping & Preprocessing (Fitur UTS):** Mengambil data produk & harga publik, membersihkan format harga, dan menyimpan ke CSV.
2. **Backup Otomatis (Fitur UTS):** Membuat `backup/database_backup.db` dan `backup/backup_data.zip`.
3. **Chapter 14 — Excel Spreadsheets (`OpenPyXL`):** Generate laporan perbandingan harga otomatis di `output/laporan.xlsx` dengan highlight warna hijau untuk harga di bawah target.
4. **Chapter 15 — Google Sheets (`gspread`):** Sinkronisasi (baca & perbarui) data produk/harga ke Google Sheets melalui Python.
5. **Chapter 16 — SQLite Databases:** Penyimpanan relasional (`products` dan `price_history`), operasi CRUD, dan query `JOIN`.
6. **Chapter 20 — Notifikasi Otomatis (`smtplib`):** Mengirim email peringatan saat harga baru lebih rendah atau sama dengan harga target + log di `output/notification_log.txt`.
7. **Chapter 22 — OCR (`pytesseract`):** Ekstraksi teks & harga dari gambar struk/brosur promo, disimpan ke `output/hasil_ocr.txt` dan dicatat ke database.

## Cara Menjalankan
1. Buat virtual environment & install library:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Salin `.env.example` menjadi `.env`, lalu isi konfigurasi SMTP & Google Sheets (jangan pernah upload `.env` atau `credentials.json`).
3. Jalankan aplikasi:
   ```powershell
   python main.py
   ```
4. Buka browser di `http://127.0.0.1:5000`.
