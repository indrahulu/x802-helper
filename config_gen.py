"""
Tool admin untuk membuat file config.enc terenkripsi.

Digunakan oleh admin untuk membuat file konfigurasi per kantor.
File ini TIDAK didistribusikan ke kantor — hanya untuk keperluan admin.

Penggunaan:
    python config_gen.py
    python config_gen.py --output kantor_A.enc
"""

import argparse
import os
import sys

from config_crypto import encrypt_config

VARIABLES = [
    {
        "key": "MACHINE_URL",
        "prompt": "URL endpoint mesin absensi (contoh: http://192.168.1.201/endpoint)",
        "required": True,
        "default": None,
    },
    {
        "key": "MACHINE_COMKEY",
        "prompt": "Communication key mesin",
        "required": True,
        "default": None,
    },
    {
        "key": "TARGET_URL",
        "prompt": "URL target pengiriman ATTLOG (contoh: http://server.kantor.com/attlog)",
        "required": False,
        "default": "",
    },
    {
        "key": "SERIAL_NUMBER",
        "prompt": "Serial number mesin",
        "required": False,
        "default": "",
    },
]


def prompt_config() -> dict:
    """Minta admin mengisi semua variabel konfigurasi secara interaktif."""
    print("=" * 60)
    print("  x802-helper — Pembuat File Konfigurasi Terenkripsi")
    print("=" * 60)
    print("Isi setiap variabel di bawah ini.")
    print("Tekan Enter untuk menggunakan nilai default (jika ada).\n")

    config = {}
    for var in VARIABLES:
        key = var["key"]
        prompt_text = var["prompt"]
        default = var["default"]
        required = var["required"]

        if default:
            full_prompt = f"{key} — {prompt_text} [{default}]: "
        else:
            full_prompt = f"{key} — {prompt_text}: "

        while True:
            value = input(full_prompt).strip()
            if not value:
                if default is not None:
                    value = default
                elif required:
                    print(f"  ✗ {key} wajib diisi.\n")
                    continue
            config[key] = value
            break

    return config


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Buat file konfigurasi terenkripsi (config.enc) untuk x802-helper."
    )
    parser.add_argument(
        "--output",
        "-o",
        default="config.enc",
        help="Nama file output (default: config.enc)",
    )
    args = parser.parse_args()

    config = prompt_config()

    print("\nRingkasan konfigurasi yang akan dienkripsi:")
    print("-" * 40)
    for key, value in config.items():
        if key in ("MACHINE_COMKEY", "SERIAL_NUMBER") and value:
            # Sensor nilai sensitif di preview
            display = value[:2] + "*" * (len(value) - 2) if len(value) > 2 else "***"
        else:
            display = value if value else "(kosong)"
        print(f"  {key} = {display}")
    print("-" * 40)

    confirm = input("\nLanjutkan enkripsi dan simpan? [y/N]: ").strip().lower()
    if confirm != "y":
        print("Dibatalkan.")
        sys.exit(0)

    try:
        encrypted = encrypt_config(config)
        with open(args.output, "wb") as f:
            f.write(encrypted)
        print(f"\n✓ File konfigurasi berhasil disimpan ke '{args.output}'.")
        print(f"  Ukuran file: {os.path.getsize(args.output)} bytes")
        print(f"\nKirimkan file '{args.output}' (rename menjadi 'config.enc')")
        print("ke kantor yang sesuai, bersama dengan 'main.exe'.")
    except Exception as e:
        print(f"\nERROR: Gagal menyimpan file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
