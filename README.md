# x802-helper

CLI sederhana berbasis Python untuk berkomunikasi dengan mesin absensi via SOAP API. Mesin ini menggunakan endpoint dengan raw XML — tanpa SOAP envelope standar.

---

## Konfigurasi

Salin `.env.example` ke `.env`, lalu isi sesuai kondisi jaringan:

```env
# URL endpoint SOAP mesin (wajib)
MACHINE_URL=http://192.168.1.201/<endpoint>

# Communication key / password mesin (default: 0)
MACHINE_COMKEY=0

# URL server tujuan pengiriman ATTLOG (untuk perintah send-attlog)
TARGET_URL=https://example.com/

# Serial number mesin (dikirim sebagai parameter SN)
SERIAL_NUMBER=ABC123456
```

Install dependensi:

```bash
pip install -r requirements.txt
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

## Catatan

- Mesin harus dapat diakses dari jaringan yang sama (atau routing yang sesuai).
- `send-attlog` memformat data sebagai `PIN\tDateTime` per baris, dikirim sebagai `text/plain` dengan parameter `?SN=...&table=ATTLOG`.
- Jika server mengembalikan header `X-RateLimit-Remaining`, skrip akan otomatis berhenti sejenak saat kuota hampir habis.
- Referensi SOAP API tersedia di [`docs/manual-soap.md`](docs/manual-soap.md).
