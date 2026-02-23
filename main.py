import argparse
import ipaddress
import logging
import os
import sys
import time
from logging.handlers import RotatingFileHandler

from config_crypto import load_config
from time_source import get_authoritative_time

from soap.operations import get_all_users, set_machine_time, get_machine_time, get_user_template, get_user_info, get_att_log, clear_att_log


_logger = logging.getLogger("x802")


def _setup_logger() -> None:
    """Pasang RotatingFileHandler ke root logger 'x802'. Dipanggil sekali di main()."""
    log_path = os.path.join(_get_base_dir(), "log.txt")
    handler = RotatingFileHandler(log_path, maxBytes=512 * 1024, backupCount=3, encoding="utf-8")
    handler.setLevel(logging.ERROR)
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logging.getLogger("x802").setLevel(logging.ERROR)
    logging.getLogger("x802").addHandler(handler)


def _get_base_dir() -> str:
    """Return direktori tempat exe (frozen) atau script (dev) berada."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _read_ip_from_file() -> str | None:
    """
    Cek apakah ada file ip-address.txt di direktori aplikasi.
    Jika ada dan berisi IP valid, return IP tersebut.
    Jika tidak ada atau tidak valid, return None.
    """
    path = os.path.join(_get_base_dir(), "ip-address.txt")
    if not os.path.isfile(path):
        return None

    content = open(path, encoding="utf-8").read().strip()
    if not content:
        print("[Peringatan] ip-address.txt kosong, diabaikan.")
        return None

    # Tolak jika lebih dari satu baris berisi konten
    lines = [ln.strip() for ln in content.splitlines() if ln.strip()]
    if len(lines) != 1:
        print("[Peringatan] ip-address.txt harus berisi tepat 1 IP address, diabaikan.")
        return None

    try:
        ipaddress.ip_address(lines[0])
        return lines[0]
    except ValueError:
        print(f"[Peringatan] ip-address.txt berisi nilai tidak valid: '{lines[0]}', diabaikan.")
        return None


def load_machine_config() -> dict:
    """Baca konfigurasi mesin dari environment variables, dengan override dari ip-address.txt."""
    ip = os.getenv("MACHINE_IP")
    com_key = os.getenv("MACHINE_COMKEY")

    if not ip:
        _logger.error("MACHINE_IP belum diatur di file config.enc.")
        print("ERROR: MACHINE_IP belum diatur di file config.enc.")
        sys.exit(1)
    if not com_key:
        _logger.error("MACHINE_COMKEY belum diatur di file config.enc.")
        print("ERROR: MACHINE_COMKEY belum diatur di file config.enc.")
        sys.exit(1)

    override = _read_ip_from_file()
    if override:
        ip = override

    ntp_server = os.getenv("NTP_SERVER", "pool.ntp.org")
    timezone = os.getenv("TIMEZONE", "Asia/Jakarta")

    url = f"http://{ip}/iWsService"
    return {"url": url, "ip": ip, "com_key": com_key, "ntp_server": ntp_server, "timezone": timezone}


def check_machine_connectivity(config: dict) -> bool:
    """Cek apakah mesin bisa dihubungi dengan mengambil waktu mesinnya."""
    print(f"Mengecek koneksi ke mesin...")
    try:
        result = get_machine_time(config["url"], config["com_key"])
        if result:
            print(f"Jam mesin saat ini: {result.get('Date', '')} {result.get('Time', '')}")
        return True
    except Exception as e:
        _logger.error("Mesin tidak dapat dihubungi di %s: %s", config["ip"], e)
        print(
            f"ERROR: Mesin tidak dapat dihubungi.\n"
            "Pastikan mesin menyala dan terhubung ke jaringan."
        )
        return False


def cmd_get_users(config: dict, debug: bool = False) -> None:
    """Subcommand: ambil semua data pengguna dari mesin."""
    print(f"Menghubungi mesin di {config['ip']} ...")
    try:
        users = get_all_users(config["url"], config["com_key"], debug=debug)
    except Exception as e:
        _logger.error("Gagal mengambil data pengguna dari %s: %s", config["ip"], e)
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
    print(f"Mengambil waktu dari mesin di {config['ip']} ...")
    try:
        result = get_machine_time(config["url"], config["com_key"], debug=debug)
    except Exception as e:
        _logger.error("Gagal mengambil waktu mesin dari %s: %s", config["ip"], e)
        print(f"ERROR: Gagal mengambil waktu mesin.\n  {e}")
        sys.exit(1)

    if result is None:
        print("Tidak ada data waktu ditemukan.")
        return

    print(f"Date : {result.get('Date', '')}")
    print(f"Time : {result.get('Time', '')}")


def cmd_set_time(config: dict, debug: bool = False) -> None:
    """Subcommand: atur waktu mesin menggunakan waktu resmi dari NTP server."""
    print(f"Mengambil waktu resmi dari NTP server '{config['ntp_server']}' ...")
    try:
        now = get_authoritative_time(config["ntp_server"], config["timezone"])
    except RuntimeError as e:
        _logger.error("set-time: gagal mengambil waktu resmi: %s", e)
        print(f"ERROR: {e}")
        sys.exit(1)

    print(f"Mengatur waktu mesin di {config['ip']} ke {now.strftime('%Y-%m-%d %H:%M:%S')} ...")
    try:
        success = set_machine_time(config["url"], config["com_key"], now, debug=debug)
    except Exception as e:
        _logger.error("set-time: gagal mengirim SetDate ke %s: %s", config["ip"], e)
        print(f"ERROR: Gagal mengatur waktu mesin.\n  {e}")
        sys.exit(1)

    if success:
        print("Waktu berhasil diatur.")
    else:
        _logger.error("set-time: mesin %s mengembalikan respons bukan 'Succeed!'.", config["ip"])
        print("Gagal: mesin mengembalikan respons bukan 'Succeed!'.")
        sys.exit(1)


def cmd_sync_time(config: dict, debug: bool = False, silent: bool = False) -> None:
    """Subcommand: sinkronisasi waktu mesin menggunakan waktu resmi dari NTP server."""
    try:
        now = get_authoritative_time(config["ntp_server"], config["timezone"])
    except RuntimeError as e:
        _logger.error("sync-time: gagal mengambil waktu resmi: %s", e)
        if not silent:
            print(f"ERROR: {e}")
        sys.exit(1)

    if not silent:
        print(f"Menyinkronisasi waktu mesin di {config['ip']} ...")
        print(f"Waktu dari NTP ('{config['ntp_server']}'): {now.strftime('%Y-%m-%d %H:%M:%S')}")
    try:
        success = set_machine_time(config["url"], config["com_key"], now, debug=debug)
    except Exception as e:
        _logger.error("sync-time: gagal mengirim SetDate ke %s: %s", config["ip"], e)
        if not silent:
            print(f"ERROR: Gagal menyinkronisasi waktu.\n  {e}")
        sys.exit(1)

    if success:
        if not silent:
            print("Waktu berhasil disinkronisasi.")
    else:
        _logger.error("sync-time: mesin %s mengembalikan respons bukan 'Succeed!'.", config["ip"])
        if not silent:
            print("Gagal: mesin mengembalikan respons bukan 'Succeed!'.")
        sys.exit(1)


def cmd_get_user(config: dict, pin: str, debug: bool = False) -> None:
    """Subcommand: ambil informasi seorang pengguna dari mesin berdasarkan PIN."""
    print(f"Mencari pengguna dengan PIN='{pin}' dari {config['ip']} ...")
    try:
        result = get_user_info(config["url"], config["com_key"], pin, debug=debug)
    except Exception as e:
        _logger.error("Gagal mengambil info pengguna PIN=%s dari %s: %s", pin, config["ip"], e)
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
    print(f"Mengambil log absensi ({label}) dari {config['ip']} ...")
    try:
        records = get_att_log(config["url"], config["com_key"], pin, debug=debug)
    except Exception as e:
        _logger.error("Gagal mengambil attlog dari %s: %s", config["ip"], e)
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


def _fetch_attlog_payload(config: dict, pin: str = "All", debug: bool = False) -> str:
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
        _logger.error("send-attlog: TARGET_URL belum diatur di file config.enc.")
        print("ERROR: TARGET_URL belum diatur di file config.enc.")
        sys.exit(1)
    if not serial_number:
        _logger.error("send-attlog: SERIAL_NUMBER belum diatur di file config.enc.")
        print("ERROR: SERIAL_NUMBER belum diatur di file config.enc.")
        sys.exit(1)

    print("Mengambil ATTLOG dari mesin ...")
    payload = _fetch_attlog_payload(config, debug=debug)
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
    try:
        response = session.send(prepared)
    except Exception as e:
        _logger.error("send-attlog: gagal mengirim HTTP POST ke %s: %s", target_url, e)
        print(f"ERROR: Gagal mengirim data ke server target.\n  {e}")
        sys.exit(1)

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

    if response.ok:
        print("ATTLOG berhasil dikirim. Menghapus ATTLOG di mesin ...")
        try:
            cleared = clear_att_log(config["url"], config["com_key"], debug=debug)
            if cleared:
                print("ATTLOG di mesin berhasil dihapus.")
                _logger.info("send-attlog: ATTLOG di mesin berhasil dihapus setelah pengiriman.")
            else:
                print("PERINGATAN: ATTLOG terkirim, tapi gagal menghapus ATTLOG di mesin.")
                _logger.warning("send-attlog: gagal menghapus ATTLOG di mesin setelah pengiriman sukses.")
        except Exception as e:
            print(f"PERINGATAN: ATTLOG terkirim, tapi terjadi error saat menghapus ATTLOG di mesin.\n  {e}")
            _logger.warning("send-attlog: error saat menghapus ATTLOG di mesin: %s", e)


def cmd_send_attlog(config: dict, debug: bool = False) -> None:
    """Subcommand: kirim ATTLOG ke server target."""
    if not check_machine_connectivity(config):
        return
    import requests
    session = requests.Session()
    send_att_log(config, session=session, debug=debug)


def _now_str() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def cmd_sync_time_loop(config: dict) -> None:
    """Loop sinkronisasi waktu mesin secara berkala sampai Ctrl+C ditekan."""
    raw = os.getenv("TIME_SYNC_INTERVAL", "10")
    try:
        interval = int(raw)
        if interval <= 0:
            raise ValueError
    except ValueError:
        print(f"[Peringatan] TIME_SYNC_INTERVAL='{raw}' tidak valid, menggunakan 10 detik.")
        interval = 10

    if not check_machine_connectivity(config):
        return

    print(f"\nMemulai sinkronisasi jam. Interval: {interval} detik.")
    print("Tekan Ctrl+C untuk berhenti.")
    print()
    try:
        while True:
            try:
                cmd_sync_time(config, silent=True)
                print(".", end="", flush=True)
            except SystemExit:
                print("x", end="", flush=True)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nSinkronisasi dihentikan.")


def cmd_update_ip(config: dict) -> None:
    """Menu interaktif: ganti IP mesin dan simpan ke ip-address.txt."""
    current_ip = config["ip"]
    ip_file = os.path.join(_get_base_dir(), "ip-address.txt")
    source = "ip-address.txt" if os.path.isfile(ip_file) else "config.enc"

    print(f"IP mesin saat ini : {current_ip}  (dari {source})")
    print("Masukkan IP address baru, atau kosongkan untuk batal.")

    while True:
        raw = input("IP baru: ").strip()
        if not raw:
            print("Dibatalkan.")
            return
        try:
            ipaddress.ip_address(raw)
            break
        except ValueError:
            print(f"  '{raw}' bukan IP address yang valid, coba lagi.")

    with open(ip_file, "w", encoding="utf-8") as f:
        f.write(raw + "\n")

    config["url"] = f"http://{raw}/iWsService"
    config["ip"] = raw
    print(f"IP berhasil diganti ke {raw}. Tersimpan di ip-address.txt.")


def cmd_get_template(config: dict, pin: str, finger_id: str | None, debug: bool = False) -> None:
    """Subcommand: ambil fingerprint template seorang pengguna dari mesin."""
    label = finger_id if finger_id is not None else "ALL"
    print(f"Mengambil fingerprint template PIN={pin} FingerID={label} dari {config['ip']} ...")
    try:
        results = get_user_template(config["url"], config["com_key"], pin, finger_id, debug=debug)
    except Exception as e:
        _logger.error("Gagal mengambil fingerprint template PIN=%s dari %s: %s", pin, config["ip"], e)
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


def interactive_menu() -> None:
    """Mode interaktif: tampilkan menu utama dan tangani pilihan user."""
    config = load_machine_config()

    nama_opd = os.getenv("NAMA_OPD", "(tidak diatur)")

    print()
    print("=" * 50)
    print("Pemko Gunungsitoli — Pengelola Mesin Absensi")
    print("=" * 50)
    print(f"Perangkat Daerah: {nama_opd}")
    print()

    try:
        while True:
            print("Menu Utama:")
            print("  1. Perbaiki jam mesin")
            print("  2. Kirim data presensi")
            print("  3. Ganti IP mesin")
            print("  4. Keluar")
            print()
            print("Menu 1 dan 2 harus terkoneksi ke mesin absensi dan terkoneksi ke internet!")
            print()
            pilihan = input("Pilih [1/2/3/4]: ").strip()

            if pilihan == "1":
                print()
                cmd_sync_time_loop(config)
                print()
            elif pilihan == "2":
                print()
                cmd_send_attlog(config)
                print()
            elif pilihan == "3":
                print()
                cmd_update_ip(config)
                print()
            elif pilihan == "4":
                print()
                print("Sampai jumpa.")
                print()
                sys.exit(0)
            else:
                print("Pilihan tidak valid, coba lagi.\n")
    except KeyboardInterrupt:
        print("\nKeluar.")
        sys.exit(0)


def main():
    load_config()
    _setup_logger()

    if not sys.argv[1:]:
        interactive_menu()
        return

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
    p_set_time = subparsers.add_parser("set-time", help="Atur waktu mesin menggunakan waktu resmi dari NTP server.")
    p_set_time.add_argument("--debug", action="store_true", help="Tampilkan raw XML response dari mesin.")

    # Subcommand: sync-time
    p_sync = subparsers.add_parser("sync-time", help="Sinkronisasi waktu mesin dengan waktu resmi dari NTP server.")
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
    config = load_machine_config()

    if args.command == "get-users":
        cmd_get_users(config, debug=args.debug)
    elif args.command == "get-user":
        cmd_get_user(config, args.pin, debug=args.debug)
    elif args.command == "get-time":
        cmd_get_time(config, debug=args.debug)
    elif args.command == "set-time":
        cmd_set_time(config, debug=args.debug)
    elif args.command == "sync-time":
        cmd_sync_time(config, debug=args.debug)
    elif args.command == "get-attlog":
        cmd_get_attlog(config, args.pin, debug=args.debug)
    elif args.command == "send-attlog":
        cmd_send_attlog(config, debug=args.debug)
    elif args.command == "get-template":
        cmd_get_template(config, args.pin, args.finger_id, debug=args.debug)


if __name__ == "__main__":
    main()
