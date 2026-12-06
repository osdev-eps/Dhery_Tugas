# Simulasi CRUD MySQL dengan Stream XOR

Tugas Sesi 6 — Implementasi Kriptografi

Aplikasi web ini menyimpan NIM, nama, dan program studi mahasiswa dalam bentuk terenkripsi. Halaman utama menampilkan data yang sudah didekripsi dan menyediakan pilihan **Lihat payload** untuk memeriksa nilai yang disimpan di MySQL.

## Persiapan

Gunakan Python 3.10 atau lebih baru dan MySQL 8 yang sudah berjalan. Jika menggunakan XAMPP, nyalakan layanan database dan impor `database.sql` lewat phpMyAdmin. Dari terminal dengan klien MySQL, jalankan perintah berikut dari direktori proyek.

```sh
mysql -u root -p -e "source database.sql"
python -m venv .venv
```

Aktifkan virtual environment sesuai sistem operasi.

| Terminal | Perintah |
| --- | --- |
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Linux atau macOS | `source .venv/bin/activate` |

```sh
python -m pip install -r requirements.txt
python -c "import secrets; print(secrets.token_hex(32))"
```

Simpan kunci yang tercetak dan pakai kembali setiap kali aplikasi dijalankan agar data lama bisa dibaca. Isi pengaturan di terminal yang sama. Contoh di bawah memakai akun lokal `root` tanpa kata sandi. Masukkan kata sandi yang sesuai jika akun MySQL membutuhkannya.

**Windows PowerShell**

```powershell
$env:DB_USER = "root"
$env:DB_PASSWORD = ""
$env:STREAM_XOR_KEY = "TEMPEL_KUNCI_64_DIGIT_HEKSADESIMAL"
python -m flask --app app run
```

**Linux atau macOS**

```sh
export DB_USER="root"
export DB_PASSWORD=""
export STREAM_XOR_KEY="TEMPEL_KUNCI_64_DIGIT_HEKSADESIMAL"
python -m flask --app app run
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000). Jika konfigurasi MySQL berbeda, atur juga `DB_HOST`, `DB_PORT`, dan `DB_NAME`. Nilai bawaannya adalah `127.0.0.1`, `3306`, dan `crud_stream_xor`.

## Cara menguji

| Operasi | Langkah | Hasil yang diharapkan |
| --- | --- | --- |
| Create | Klik **Tambah data**. Masukkan NIM `24040001`, nama `Ayu Pratama`, dan prodi `Informatika`, lalu simpan. | Data muncul di tabel. |
| Read | Klik **Lihat payload**. Jalankan query di bawah pada MySQL. | Kolom payload di aplikasi cocok dengan nilai di MySQL. Aplikasi juga menampilkan tiga bidang hasil dekripsi. |
| Update | Klik **Ubah**, ganti prodi menjadi `Sistem Informasi`, lalu simpan. | Prodi berubah dan payload baru tersimpan pada ID yang sama. |
| Delete | Klik **Hapus** dan konfirmasi. | Data hilang dari tabel aplikasi dan query MySQL. |

```sql
SELECT id, payload FROM crud_stream_xor.mahasiswa;
```

## Cara kerja Stream XOR

1. Aplikasi mengubah data mahasiswa ke JSON UTF-8 dan membuat nonce acak 16 byte baru untuk setiap penyimpanan.
2. HMAC-SHA256 menghasilkan blok keystream dari kunci, nonce, dan counter berurutan. Blok-blok ini digabung dan dipotong mengikuti panjang plaintext.
3. Setiap byte plaintext di-XOR dengan byte keystream pada posisi yang sama. Hasilnya adalah ciphertext. Aplikasi juga menghitung tag HMAC untuk memeriksa integritas nonce dan ciphertext.
4. Nonce, tag, dan ciphertext digabung lalu diubah ke Base64 agar bisa disimpan sebagai teks pada kolom `payload`. Base64 hanya berfungsi sebagai format penyimpanan.
5. Saat membaca data, aplikasi memverifikasi tag dan membangun keystream yang sama. XOR kedua mengembalikan plaintext karena `(P XOR S) XOR S = P`.

MySQL menyimpan ID baris dan payload. Operasi ubah membuat payload baru, sedangkan hapus hanya memerlukan ID. Skema enkripsi ini digunakan untuk praktikum lokal.

## Isi proyek

| Berkas | Fungsi |
| --- | --- |
| `app.py` | Rute Flask, validasi input, dan operasi CRUD MySQL. |
| `stream_xor.py` | Pembentukan keystream, XOR, dan verifikasi tag. |
| `templates/` dan `static/` | Halaman aplikasi dan CSS. |
| `database.sql` | Dump struktur yang bisa langsung diimpor. Data contoh dimasukkan lewat aplikasi. |
| `requirements.txt` | Dependensi Python. |

## Pengumpulan lewat GitHub atau GitLab

Ekstrak paket proyek. Buat repositori kosong pada akun sendiri, lalu jalankan perintah berikut dari direktori proyek. Ganti URL dengan URL clone repositori tersebut.

```sh
git init -b main
git add .
git commit -m "Implementasi CRUD MySQL dengan Stream XOR"
git remote add origin https://github.com/USERNAME/crud-stream-xor.git
git push -u origin main
```

Kumpulkan tautan repositori. Jika repositori privat, berikan akses kepada pengajar.
