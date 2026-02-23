"""
Modul enkripsi/dekripsi konfigurasi aplikasi.

SETUP (lakukan sekali sebelum pertama kali pakai):
  1. Salin file ini: copy config_crypto.example.py config_crypto.py
  2. Generate kunci baru:
       python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"
  3. Tempel hasil kunci ke baris FERNET_KEY di config_crypto.py

PENTING:
  - config_crypto.py ada di .gitignore — JANGAN commit ke repo.
  - Simpan kunci di tempat aman (misalnya password manager).
  - Jangan ubah kunci setelah config.enc sudah didistribusikan ke kantor;
    semua file .enc yang ada tidak akan bisa dibaca lagi.
"""

import os
import sys

from cryptography.fernet import Fernet, InvalidToken

# ─── KUNCI ENKRIPSI ────────────────────────────────────────────────────────────
# Generate dengan:
#   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"
# Ganti nilai di bawah ini dengan kunci yang Anda generate.
FERNET_KEY: bytes = b"GANTI_DENGAN_KUNCI_YANG_DIHASILKAN_DARI_Fernet.generate_key()=="
# ───────────────────────────────────────────────────────────────────────────────

_fernet = Fernet(FERNET_KEY)


def encrypt_config(data: dict) -> bytes:
    """
    Enkripsi dictionary konfigurasi menjadi bytes terenkripsi.

    Format plaintext sebelum enkripsi: KEY=VALUE per baris (seperti .env).
    Nilai yang mengandung newline tidak didukung.
    """
    lines = "\n".join(f"{k}={v}" for k, v in data.items())
    return _fernet.encrypt(lines.encode("utf-8"))


def decrypt_config(encrypted_data: bytes) -> dict:
    """
    Dekripsi bytes terenkripsi menjadi dictionary konfigurasi.

    Raises:
        InvalidToken: Jika data rusak atau kunci tidak cocok.
    """
    try:
        plaintext = _fernet.decrypt(encrypted_data).decode("utf-8")
    except InvalidToken:
        raise InvalidToken("File config.enc rusak atau dibuat dengan kunci yang berbeda.")

    result = {}
    for line in plaintext.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        result[key.strip()] = value.strip()
    return result


def load_config(config_path: str = "config.enc") -> None:
    """
    Muat konfigurasi ke os.environ.

    Behavior:
    - Jika config.enc ditemukan: dekripsi dan inject ke os.environ.
    - Jika config.enc tidak ada dan berjalan sebagai .exe (frozen):
        cetak pesan error dan keluar.
    - Jika config.enc tidak ada dan berjalan sebagai Python biasa (dev):
        fallback ke .env dengan peringatan di console.
    """
    is_frozen = getattr(sys, "frozen", False)

    if os.path.isfile(config_path):
        try:
            with open(config_path, "rb") as f:
                encrypted_data = f.read()
            config = decrypt_config(encrypted_data)
        except InvalidToken:
            print(
                f"ERROR: File '{config_path}' tidak dapat didekripsi. "
                "File mungkin rusak atau tidak valid."
            )
            sys.exit(1)
        except Exception as e:
            print(f"ERROR: Gagal membaca '{config_path}': {e}")
            sys.exit(1)

        for key, value in config.items():
            os.environ.setdefault(key, value)
        return

    # config.enc tidak ditemukan
    if is_frozen:
        print(
            f"ERROR: File konfigurasi '{config_path}' tidak ditemukan.\n"
            "Pastikan file config.enc berada di folder yang sama dengan aplikasi."
        )
        sys.exit(1)
    else:
        # Mode dev: fallback ke .env
        print(
            f"[DEV] Peringatan: '{config_path}' tidak ditemukan. "
            "Menggunakan fallback .env untuk mode development."
        )
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            print("[DEV] Peringatan: python-dotenv tidak terinstall, melewati fallback .env.")
