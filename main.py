import argparse
import os
import sys

from config_crypto import load_config

from soap.operations import get_all_users, set_date, get_date, get_user_template, get_user_info, get_att_log

load_config()


def get_config() -> dict:
    """Baca konfigurasi mesin dari environment variables."""
    url = os.getenv("MACHINE_URL")
    com_key = os.getenv("MACHINE_COMKEY")

    if not url:
        print("ERROR: MACHINE_URL belum diatur di file config.enc.")
        sys.exit(1)
    if not com_key:
        print("ERROR: MACHINE_COMKEY belum diatur di file config.enc.")
        sys.exit(1)

    return {"url": url, "com_key": com_key}


def cmd_get_users(config: dict, debug: bool = False) -> None:
    """Subcommand: ambil semua data pengguna dari mesin."""
    print(f"Menghubungi mesin di {config['url']} ...")
    try:
        users = get_all_users(config["url"], config["com_key"], debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengambil data pengguna.\n  {e}")
        sys.exit(1)

    if not users:
        print("Tidak ada data pengguna ditemukan.")
        return

    # Cetak header tabel
    col_widths = {"PIN": 4, "PIN2": 10, "Name": 30, "Password": 10, "Privilege": 9,
                  "Card": 10, "Group": 5, "TZ1": 4, "TZ2": 4, "TZ3": 4}
    header = (
        f"{'PIN':<{col_widths['PIN']}}  "
        f"{'PIN2':<{col_widths['PIN2']}}  "
        f"{'Name':<{col_widths['Name']}}  "
        f"{'Password':<{col_widths['Password']}}  "
        f"{'Privilege':<{col_widths['Privilege']}}  "
        f"{'Card':<{col_widths['Card']}}  "
        f"{'Group':<{col_widths['Group']}}  "
        f"{'TZ1':<{col_widths['TZ1']}}  "
        f"{'TZ2':<{col_widths['TZ2']}}  "
        f"{'TZ3':<{col_widths['TZ3']}}"
    )
    print(f"\nTotal pengguna: {len(users)}")
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    for user in users:
        print(
            f"{user.get('PIN', ''):<{col_widths['PIN']}}  "
            f"{user.get('PIN2', ''):<{col_widths['PIN2']}}  "
            f"{user.get('Name', ''):<{col_widths['Name']}}  "
            f"{user.get('Password', ''):<{col_widths['Password']}}  "
            f"{user.get('Privilege', ''):<{col_widths['Privilege']}}  "
            f"{user.get('Card', ''):<{col_widths['Card']}}  "
            f"{user.get('Group', ''):<{col_widths['Group']}}  "
            f"{user.get('TZ1', ''):<{col_widths['TZ1']}}  "
            f"{user.get('TZ2', ''):<{col_widths['TZ2']}}  "
            f"{user.get('TZ3', ''):<{col_widths['TZ3']}}"
        )

    print("-" * len(header))


def cmd_get_time(config: dict, debug: bool = False) -> None:
    """Subcommand: ambil waktu saat ini dari mesin."""
    print(f"Mengambil waktu dari mesin di {config['url']} ...")
    try:
        result = get_date(config["url"], config["com_key"], debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengambil waktu mesin.\n  {e}")
        sys.exit(1)

    if result is None:
        print("Tidak ada data waktu ditemukan.")
        return

    print(f"Date : {result.get('Date', '')}")
    print(f"Time : {result.get('Time', '')}")


def cmd_set_time(config: dict, dt_str: str, debug: bool = False) -> None:
    """Subcommand: atur waktu mesin ke waktu yang ditentukan."""
    from datetime import datetime
    try:
        now = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        print(f"ERROR: Format waktu tidak valid: '{dt_str}'")
        print("       Gunakan format: YYYY-MM-DD HH:MM:SS  (contoh: 2026-02-20 17:00:00)")
        sys.exit(1)

    print(f"Mengatur waktu mesin di {config['url']} ke {now.strftime('%Y-%m-%d %H:%M:%S')} ...")
    try:
        success = set_date(config["url"], config["com_key"], now, debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengatur waktu mesin.\n  {e}")
        sys.exit(1)

    if success:
        print("Waktu berhasil diatur.")
    else:
        print("Gagal: mesin mengembalikan respons bukan 'Succeed!'.")
        sys.exit(1)


def cmd_sync_time(config: dict, dt_str: str | None = None, debug: bool = False) -> None:
    """Subcommand: sinkronisasi waktu mesin dengan waktu yang diberikan atau waktu lokal."""
    from datetime import datetime
    if dt_str:
        try:
            now = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            print(f"ERROR: Format waktu tidak valid: '{dt_str}'")
            print("       Gunakan format: YYYY-MM-DD HH:MM:SS  (contoh: 2026-02-20 17:00:00)")
            sys.exit(1)
    else:
        now = datetime.now()

    print(f"Menyinkronisasi waktu mesin di {config['url']} ...")
    print(f"Waktu yang dikirim: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    try:
        success = set_date(config["url"], config["com_key"], now, debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal menyinkronisasi waktu.\n  {e}")
        sys.exit(1)

    if success:
        print("Waktu berhasil disinkronisasi.")
    else:
        print("Gagal: mesin mengembalikan respons bukan 'Succeed!'.")
        sys.exit(1)


def cmd_get_user(config: dict, pin: str, debug: bool = False) -> None:
    """Subcommand: ambil informasi seorang pengguna dari mesin berdasarkan PIN."""
    print(f"Mencari pengguna dengan PIN='{pin}' dari {config['url']} ...")
    try:
        result = get_user_info(config["url"], config["com_key"], pin, debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengambil informasi pengguna.\n  {e}")
        sys.exit(1)

    if result is None:
        print("Pengguna tidak ditemukan.")
        return

    print(f"PIN       : {result.get('PIN', '')}")
    print(f"PIN2      : {result.get('PIN2', '')}")
    print(f"Name      : {result.get('Name', '')}")
    print(f"Password  : {result.get('Password', '')}")
    print(f"Group     : {result.get('Group', '')}")
    print(f"Privilege : {result.get('Privilege', '')}")
    print(f"Card      : {result.get('Card', '')}")
    print(f"TZ1       : {result.get('TZ1', '')}")
    print(f"TZ2       : {result.get('TZ2', '')}")
    print(f"TZ3       : {result.get('TZ3', '')}")


def cmd_get_attlog(config: dict, pin: str, debug: bool = False) -> None:
    """Subcommand: ambil log absensi dari mesin."""
    label = f"PIN={pin}" if pin.upper() != "ALL" else "semua pengguna"
    print(f"Mengambil log absensi ({label}) dari {config['url']} ...")
    try:
        records = get_att_log(config["url"], config["com_key"], pin, debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengambil log absensi.\n  {e}")
        sys.exit(1)

    if not records:
        print("Tidak ada data log absensi ditemukan.")
        return

    col_widths = {"PIN": 6, "DateTime": 19, "Verified": 8, "Status": 6, "WorkCode": 8}
    header = (
        f"{'PIN':<{col_widths['PIN']}}  "
        f"{'DateTime':<{col_widths['DateTime']}}  "
        f"{'Verified':<{col_widths['Verified']}}  "
        f"{'Status':<{col_widths['Status']}}  "
        f"{'WorkCode':<{col_widths['WorkCode']}}"
    )
    print(f"\nTotal record: {len(records)}")
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    for rec in records:
        print(
            f"{rec.get('PIN', ''):<{col_widths['PIN']}}  "
            f"{rec.get('DateTime', ''):<{col_widths['DateTime']}}  "
            f"{rec.get('Verified', ''):<{col_widths['Verified']}}  "
            f"{rec.get('Status', ''):<{col_widths['Status']}}  "
            f"{rec.get('WorkCode', ''):<{col_widths['WorkCode']}}"
        )

    print("-" * len(header))


def read_att_log(config: dict, pin: str = "All", debug: bool = False) -> str:
    """Ambil ATTLOG dari mesin via SOAP dan kembalikan sebagai formatted string."""
    records = get_att_log(config["url"], config["com_key"], pin, debug=debug)
    if not records:
        return ""
    lines = [f"{rec['PIN']}\t{rec['DateTime']}" for rec in records if rec.get("PIN") and rec.get("DateTime")]
    return "\n".join(lines)


def _handle_rate_limit(response, debug: bool = False) -> None:
    """Periksa header rate limit dan tunggu jika kuota habis."""
    import time

    limit = response.headers.get("X-RateLimit-Limit")
    remaining = response.headers.get("X-RateLimit-Remaining")

    if remaining is None:
        return

    remaining = int(remaining)
    limit_str = limit or "?"

    if debug:
        print(f"[RateLimit] {remaining}/{limit_str} request tersisa.")

    if remaining == 0:
        wait = 60
        print(f"[RateLimit] Kuota habis ({limit_str} req/window). Menunggu {wait}s ...")
        time.sleep(wait)
        print("[RateLimit] Melanjutkan.")
    elif remaining <= 5:
        print(f"[RateLimit] Peringatan: sisa {remaining}/{limit_str} request.")


def send_att_log(config: dict, session=None, debug: bool = False) -> None:
    """Ambil ATTLOG dari mesin lalu kirim ke TARGET_URL via HTTP POST."""
    import requests

    target_url = os.getenv("TARGET_URL")
    serial_number = os.getenv("SERIAL_NUMBER")

    if not target_url:
        print("ERROR: TARGET_URL belum diatur di file config.enc.")
        sys.exit(1)
    if not serial_number:
        print("ERROR: SERIAL_NUMBER belum diatur di file config.enc.")
        sys.exit(1)

    print("Mengambil ATTLOG dari mesin ...")
    payload = read_att_log(config, debug=debug)
    if not payload:
        print("Tidak ada data ATTLOG untuk dikirim.")
        return
    print(f"Total record: {payload.count(chr(10)) + 1}")

    params = {
        "SN": serial_number,
        "table": "ATTLOG",
    }

    req = requests.Request(
        method="POST",
        url=target_url,
        params=params,
        data=payload,
        headers={"Content-Type": "text/plain"},
    )
    prepared = req.prepare()

    if debug:
        print("--- RAW REQUEST ---")
        print(f"{prepared.method} {prepared.url}")
        for k, v in prepared.headers.items():
            print(f"{k}: {v}")
        print()
        print(prepared.body)
        print("-------------------")

    if session is None:
        session = requests.Session()
    response = session.send(prepared)

    if debug:
        print("--- RAW RESPONSE ---")
        print(f"HTTP {response.status_code} {response.reason}")
        for k, v in response.headers.items():
            print(f"{k}: {v}")
        print()
        print(response.text)
        print("--------------------")
    else:
        print(f"Status  : {response.status_code}")
        print(f"Response: {response.text}")

    _handle_rate_limit(response, debug=debug)


def cmd_send_attlog(config: dict, debug: bool = False) -> None:
    """Subcommand: kirim ATTLOG ke server target."""
    import requests
    session = requests.Session()
    send_att_log(config, session=session, debug=debug)


def cmd_get_template(config: dict, pin: str, finger_id: str | None, debug: bool = False) -> None:
    """Subcommand: ambil fingerprint template seorang pengguna dari mesin."""
    label = finger_id if finger_id is not None else "ALL"
    print(f"Mengambil fingerprint template PIN={pin} FingerID={label} dari {config['url']} ...")
    try:
        results = get_user_template(config["url"], config["com_key"], pin, finger_id, debug=debug)
    except Exception as e:
        print(f"ERROR: Gagal mengambil fingerprint template.\n  {e}")
        sys.exit(1)

    if not results:
        print("Data tidak ditemukan.")
        return

    for result in results:
        print(f"PIN      : {result.get('PIN', '')}")
        print(f"FingerID : {result.get('FingerID', '')}")
        print(f"Size     : {result.get('Size', '')}")
        print(f"Valid    : {result.get('Valid', '')}")
        print(f"Template : {result.get('Template', '')}")
        if len(results) > 1:
            print("-" * 40)


def main():
    parser = argparse.ArgumentParser(
        prog="x802-helper",
        description="CLI untuk berkomunikasi dengan mesin absensi via SOAP.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Subcommand: get-users
    p_users = subparsers.add_parser("get-users", help="Ambil semua data pengguna dari mesin.")
    p_users.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: get-time
    p_get_time = subparsers.add_parser("get-time", help="Ambil waktu saat ini dari mesin.")
    p_get_time.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: set-time
    p_set_time = subparsers.add_parser("set-time", help="Atur waktu mesin ke waktu yang ditentukan.")
    p_set_time.add_argument(
        "--datetime",
        metavar="'YYYY-MM-DD HH:MM:SS'",
        required=True,
        help="Waktu yang akan disetel.",
    )
    p_set_time.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: sync-time
    p_sync = subparsers.add_parser("sync-time", help="Sinkronisasi waktu mesin dengan waktu lokal sekarang.")
    p_sync.add_argument(
        "--datetime",
        metavar="'YYYY-MM-DD HH:MM:SS'",
        help="Waktu yang akan disetel (opsional). Jika tidak diisi, gunakan waktu PC lokal.",
    )
    p_sync.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: get-user
    p_user = subparsers.add_parser("get-user", help="Ambil informasi seorang pengguna berdasarkan PIN.")
    p_user.add_argument("--pin", metavar="PIN", required=True, help="PIN pengguna (nomor internal mesin).")
    p_user.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: get-attlog
    p_attlog = subparsers.add_parser("get-attlog", help="Ambil log absensi dari mesin.")
    p_attlog.add_argument("--pin", metavar="PIN", default="All", help="PIN pengguna (nomor internal mesin). Jika tidak diisi, ambil semua log (All).")
    p_attlog.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: send-attlog
    p_send_attlog = subparsers.add_parser("send-attlog", help="Kirim data ATTLOG ke server target (TARGET_URL).")
    p_send_attlog.add_argument("--debug", action="store_true", help="Tampilkan detail request sebelum dikirim.")

    # Subcommand: get-template
    p_tpl = subparsers.add_parser("get-template", help="Ambil fingerprint template seorang pengguna.")
    p_tpl.add_argument("--pin", metavar="PIN", required=True, help="User ID pengguna.")
    p_tpl.add_argument("--finger-id", metavar="0-9", default=None, help="Nomor jari (0-9). Jika tidak diisi, ambil semua jari (ALL).")
    p_tpl.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    args = parser.parse_args()
    config = get_config()

    if args.command == "get-users":
        cmd_get_users(config, debug=args.debug)
    elif args.command == "get-user":
        cmd_get_user(config, args.pin, debug=args.debug)
    elif args.command == "get-time":
        cmd_get_time(config, debug=args.debug)
    elif args.command == "set-time":
        cmd_set_time(config, args.datetime, debug=args.debug)
    elif args.command == "sync-time":
        cmd_sync_time(config, getattr(args, "datetime", None), debug=args.debug)
    elif args.command == "get-attlog":
        cmd_get_attlog(config, args.pin, debug=args.debug)
    elif args.command == "send-attlog":
        cmd_send_attlog(config, debug=args.debug)
    elif args.command == "get-template":
        cmd_get_template(config, args.pin, args.finger_id, debug=args.debug)


if __name__ == "__main__":
    main()
