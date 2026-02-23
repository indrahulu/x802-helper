# x802-helper

CLI Python untuk berkomunikasi dengan mesin absensi via SOAP API. Mesin menggunakan raw XML di atas HTTP — bukan SOAP envelope standar.

Didistribusikan ke kantor sebagai `main.exe` + `config.enc`. Source code dan kunci enkripsi tidak dibagikan ke end user.

---

## Dependensi

| Package | Kegunaan |
|---|---|
| `requests` | HTTP client untuk SOAP call dan POST ATTLOG |
| `python-dotenv` | Fallback `.env` di mode development |
| `cryptography` | Enkripsi Fernet untuk `config.enc` |
| `ntplib` | Sinkronisasi waktu via NTP |
| `pytz` | Konversi timezone untuk waktu NTP |

---

## Setup (Developer)

**1. Siapkan virtual env dan dependensi:**
```bash
python -m venv .\venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**2. Siapkan modul kunci enkripsi:**
```bash
copy config_crypto.example.py config_crypto.py
```
Generate kunci baru dan isi ke `FERNET_KEY` di `config_crypto.py`:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"
```
> Copy hasilnya, lalu paste di `config_crypto.py` baris ke-26. Simpan kunci di tempat aman, semua `config.enc` yang sudah didistribusikan harus dicompile ulang jika kunci berubah.

**3. Siapkan konfigurasi dev:**

Opsi A (untuk dev) — buat `.env` di direktori yang sama:
```env
NAMA_OPD=Nama Kantor
MACHINE_IP=192.168.1.201
MACHINE_COMKEY=your_comm_key
TARGET_URL=https://example.com/
SERIAL_NUMBER=ABC123456
TIME_SYNC_INTERVAL=10
NTP_SERVER=pool.ntp.org
TIMEZONE=Asia/Jakarta
```

Opsi B (untuk production) — generate `config.enc` via `config_gen.py`:
```bash
python config_gen.py
```

Jika `config.enc` tidak ditemukan dan berjalan sebagai dev (bukan dijalankan dari `.exe`), aplikasi otomatis fallback ke `.env`.

---

## Konfigurasi

| Variabel | Wajib | Default | Keterangan |
|---|---|---|---|
| `NAMA_OPD` | Ya | — | Nama kantor / OPD |
| `MACHINE_IP` | Ya | — | IP address mesin absensi |
| `MACHINE_COMKEY` | Ya | — | Communication key mesin |
| `TARGET_URL` | Untuk `send-attlog` | `""` | URL tujuan POST ATTLOG |
| `SERIAL_NUMBER` | Untuk `send-attlog` | `""` | Serial number mesin (dikirim sebagai `?SN=`) |
| `TIME_SYNC_INTERVAL` | Tidak | `10` | Interval (detik) loop sinkronisasi waktu di menu interaktif |
| `NTP_SERVER` | Tidak | `pool.ntp.org` | NTP server untuk pengambilan waktu resmi |
| `TIMEZONE` | Tidak | `Asia/Jakarta` | Timezone lokasi mesin (format pytz, misal `Asia/Makassar`) |

`MACHINE_IP` bisa di-override tanpa mengubah `config.enc` dengan membuat file `ip-address.txt` berisi satu baris IP di direktori yang sama dengan executable. Berguna saat IP mesin berubah tanpa harus membuat ulang `config.enc`.

---

## Cara Pakai

### CLI

```
python main.py <perintah> [opsi]
```

| Perintah | Keterangan |
|---|---|
| `get-users` | Tampilkan semua pengguna terdaftar di mesin |
| `get-user --pin <PIN>` | Tampilkan informasi satu pengguna |
| `get-time` | Baca waktu saat ini dari mesin |
| `set-time` | Atur waktu mesin ke waktu resmi dari NTP server |
| `sync-time` | Sinkronkan waktu mesin ke waktu resmi dari NTP server |
| `get-attlog [--pin <PIN>]` | Ambil log absensi (semua atau per-PIN) |
| `send-attlog` | Ambil ATTLOG lalu POST ke `TARGET_URL` |
| `get-template --pin <PIN> [--finger-id 0-9]` | Ambil fingerprint template pengguna |

Tambahkan `--debug` di perintah mana pun untuk melihat raw XML request/response.

### Interactive menu

Jalankan tanpa argumen untuk membuka menu:

```bash
python main.py
```

| Opsi | Aksi |
|---|---|
| `1` | Perbaiki jam mesin — loop sync setiap `TIME_SYNC_INTERVAL` detik (Ctrl+C untuk berhenti) |
| `2` | Kirim data presensi ke `TARGET_URL` |
| `3` | Ganti IP mesin — tulis ulang `ip-address.txt` |
| `4` | Keluar |

### Contoh

```bash
python main.py get-users
python main.py sync-time
python main.py send-attlog --debug
python main.py get-template --pin 5 --finger-id 0
```

---

## Distribusi ke Kantor

Kantor hanya menerima dua file: `main.exe` + `config.enc`.

**1. Buat `config.enc` per kantor:**
```bash
python config_gen.py --output kantor_A.enc
```
Tool akan meminta pengisian variabel secara interaktif. Kirim file hasil dan rename ke `config.enc`.

**2. Build executable:**
```bash
pip install pyinstaller
pyinstaller --onefile main.py       # → dist/main.exe  (untuk kantor)
pyinstaller --onefile config_gen.py # → dist/config_gen.exe  (admin only)
```

`FERNET_KEY` tertanam di dalam binary — `config.enc` tidak bisa didekripsi tanpa binary yang cocok.

---

## Catatan

- `send-attlog` mengirim data sebagai `text/plain` format `PIN\tDateTime` per baris, dengan query params `?SN=<serial>&table=ATTLOG`. Setelah server merespons sukses, ATTLOG di mesin **otomatis dihapus** (`ClearData`).
- Jika server mengembalikan header `X-RateLimit-Remaining`, skrip otomatis menunggu 60 detik saat kuota habis dan memberi peringatan jika tersisa ≤5.
- `set-time` dan `sync-time` mengambil waktu resmi dari NTP server (`NTP_SERVER`). Jika port UDP 123 diblokir firewall, otomatis fallback ke [worldtimeapi.org](http://worldtimeapi.org).
- Referensi lengkap SOAP API: [`docs/manual-soap.md`](docs/manual-soap.md).
