# x802-helper

CLI sederhana berbasis Python untuk berkomunikasi dengan mesin absensi via SOAP API. Mesin ini menggunakan endpoint dengan raw XML — tanpa SOAP envelope standar.

---

## Konfigurasi

Konfigurasi aplikasi disimpan dalam file `config.enc` — file terenkripsi yang tidak bisa dibaca sebagai teks biasa. Lihat bagian [Distribusi ke Kantor](#distribusi-ke-kantor) untuk cara membuatnya.

### Variabel konfigurasi

| Variabel | Wajib | Default | Keterangan |
|---|---|---|---|
| `MACHINE_URL` | Ya | — | URL endpoint SOAP mesin, contoh: `http://192.168.1.201/endpoint` |
| `MACHINE_COMKEY` | Ya | — | Communication key / password mesin |
| `TARGET_URL` | Untuk `send-attlog` | — | URL server tujuan pengiriman ATTLOG |
| `SERIAL_NUMBER` | Untuk `send-attlog` | — | Serial number mesin (dikirim sebagai parameter `?SN=`) |

### Setup awal (developer)

**1. Buat `config_crypto.py` dari template:**
```bash
copy config_crypto.example.py config_crypto.py
```

**2. Generate kunci enkripsi baru:**
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"
```
Tempel hasil kunci ke baris `FERNET_KEY` di `config_crypto.py`.

> **Simpan kunci ini di tempat aman** (misalnya password manager). Semua `config.enc` yang sudah didistribusikan harus dibuat ulang jika kunci berubah.

**3. Install dependensi:**
```bash
pip install -r requirements.txt
```

**4. Buat `config.enc` untuk development:**
```bash
python config_gen.py
```

### Fallback mode development

Jika `config.enc` tidak ditemukan dan aplikasi berjalan sebagai script Python biasa (bukan `.exe`), aplikasi akan otomatis fallback ke file `.env` di direktori yang sama. Ini memudahkan pengembangan tanpa perlu membuat `config.enc` setiap saat.

```env
# .env (hanya untuk development)
MACHINE_URL=http://192.168.1.201/endpoint
MACHINE_COMKEY=your_comm_key
TARGET_URL=https://example.com/
SERIAL_NUMBER=ABC123456
```

---

## Cara Pakai

```
python main.py <perintah> [opsi]
```

| Perintah | Keterangan |
|---|---|
| `get-users` | Tampilkan semua pengguna terdaftar di mesin |
| `get-user --pin <PIN>` | Tampilkan informasi satu pengguna |
| `get-time` | Baca waktu saat ini dari mesin |
| `set-time --datetime 'YYYY-MM-DD HH:MM:SS'` | Atur waktu mesin ke waktu tertentu |
| `sync-time [--datetime ...]` | Sinkronkan waktu mesin ke waktu PC (atau waktu yang ditentukan) |
| `get-attlog [--pin <PIN>]` | Ambil log absensi (semua atau per-PIN) |
| `send-attlog` | Ambil ATTLOG lalu POST ke `TARGET_URL` |
| `get-template --pin <PIN> [--finger-id 0-9]` | Ambil fingerprint template pengguna |

Tambahkan `--debug` di perintah mana pun untuk melihat raw XML request/response.

**Contoh:**

```bash
# Lihat semua pengguna
python main.py get-users

# Sinkronkan waktu mesin ke waktu PC sekarang
python main.py sync-time

# Kirim ATTLOG ke server dengan debug
python main.py send-attlog --debug

# Ambil fingerprint semua jari untuk PIN 5
python main.py get-template --pin 5
```

---

## Distribusi ke Kantor

Aplikasi didistribusikan ke kantor dalam bentuk `main.exe` + `config.enc`. User kantor hanya menerima kedua file ini — tidak mendapat source code maupun kunci enkripsi.

### Membuat `config.enc` untuk satu kantor

Jalankan tool admin berikut (tidak ikut didistribusikan ke kantor):

```bash
python config_gen.py --output kantor_A.enc
```

Tool akan meminta pengisian variabel secara interaktif, lalu mengenkripsi dan menyimpan hasilnya. Kirim file tersebut ke kantor yang sesuai dengan nama `config.enc`.

### Kompilasi ke `.exe`

```bash
pip install pyinstaller
pyinstaller --onefile main.py       # → dist/main.exe  (didistribusikan ke kantor)
pyinstaller --onefile config_gen.py # → dist/config_gen.exe  (dipegang admin)
```

Letakkan `config.enc` di folder yang sama dengan `main.exe`. Jika `config.enc` tidak ditemukan, aplikasi akan berhenti dengan pesan error.

---

## Catatan

- Mesin harus dapat diakses dari jaringan yang sama (atau routing yang sesuai).
- `send-attlog` memformat data sebagai `PIN\tDateTime` per baris, dikirim sebagai `text/plain` dengan parameter `?SN=...&table=ATTLOG`.
- Jika server mengembalikan header `X-RateLimit-Remaining`, skrip akan otomatis berhenti sejenak saat kuota hampir habis.
- Referensi SOAP API tersedia di [`docs/manual-soap.md`](docs/manual-soap.md).
