"""
Operasi-operasi SOAP yang tersedia untuk mesin absensi.
Setiap fungsi merepresentasikan satu perintah dari SOAP API.

ATURAN DESAIN:
  - Setiap fungsi publik di modul ini hanya boleh memanggil send_request dan helper
    internal (_parse_rows, dsb.). Fungsi publik TIDAK BOLEH memanggil fungsi publik
    lain di modul ini.
  - Jika ada kebutuhan logika gabungan (misal: cari user lalu ambil template-nya),
    itu adalah tanggung jawab pemanggil (main.py atau layer di atasnya), bukan di sini.
  - Tujuannya: setiap fungsi mencerminkan tepat satu perintah SOAP ke mesin,
    mudah diuji secara terpisah, dan tidak menimbulkan side-effect tersembunyi.
"""

import xml.etree.ElementTree as ET
from datetime import datetime
from soap.client import send_request

# Field yang dikembalikan untuk berbagai tipe data
USER_FIELDS     = ["PIN", "Name", "Password", "Group", "Privilege", "Card", "PIN2", "TZ1", "TZ2", "TZ3"]
ATTLOG_FIELDS   = ["PIN", "DateTime", "Verified", "Status", "WorkCode"]
TEMPLATE_FIELDS = ["PIN", "FingerID", "Size", "Valid", "Template"]


def _parse_rows(response_element: ET.Element, fields: list[str]) -> list[dict]:
    """Parse semua elemen <Row> dari response XML menjadi list of dict."""
    results = []
    for row in response_element.findall(".//Row"):
        record = {}
        for field in fields:
            elem = row.find(field)
            record[field] = elem.text if (elem is not None and elem.text is not None) else ""
        results.append(record)
    return results


def _mask_password(record: dict) -> dict:
    """Mask password field dengan karakter asterisk sesuai panjang password."""
    if "Password" in record and record["Password"]:
        password_length = len(record["Password"])
        record["Password"] = "*" * password_length
    return record


# ── USER OPERATIONS ────────────────────────────────────────────────────────────

def get_user_info(url: str, com_key: str, pin: str, debug: bool = False) -> dict | None:
    """
    Ambil informasi seorang pengguna berdasarkan PIN (SOAP: GetUserInfo).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        pin: User ID (nomor registrasi pengguna)
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        Dict berisi PIN, Name, Password (disamarkan dengan *), Group, Privilege, Card, PIN2, TZ1, TZ2, TZ3;
        atau None jika pengguna tidak ditemukan.
    """
    body_xml = (
        f'<GetUserInfo>'
        f'<ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>'
        f'<Arg>'
        f'<PIN xsi:type="xsd:integer">{pin}</PIN>'
        f'</Arg>'
        f'</GetUserInfo>'
    )

    response = send_request(url, body_xml, debug=debug)
    rows = _parse_rows(response, USER_FIELDS)
    if rows:
        return _mask_password(rows[0])
    return None


def get_all_users(url: str, com_key: str, debug: bool = False) -> list[dict]:
    """
    Ambil semua data pengguna dari mesin absensi (SOAP: GetAllUserInfo).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        List of dict, masing-masing berisi: PIN, Name, Password (disamarkan dengan *), Group,
        Privilege, Card, PIN2, TZ1, TZ2, TZ3
    """
    body_xml = f"""<GetAllUserInfo>
    <ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>
  </GetAllUserInfo>"""

    response = send_request(url, body_xml, debug=debug)
    rows = _parse_rows(response, USER_FIELDS)
    return [_mask_password(row) for row in rows]


def get_user_template(url: str, com_key: str, pin: str, finger_id: str | None = None, debug: bool = False) -> list[dict]:
    """
    Ambil fingerprint template milik seorang pengguna (SOAP: GetUserTemplate).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        pin: User ID (nomor registrasi pengguna)
        finger_id: Nomor jari (0-9), atau None untuk mengambil semua jari (FingerID=ALL)
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        List of dict, masing-masing berisi PIN, FingerID, Size, Valid, Template.
        List kosong jika data tidak ditemukan.
    """
    if finger_id is None:
        finger_id_xml = '<FingerID>ALL</FingerID>'
    else:
        finger_id_xml = f'<FingerID xsi:type="xsd:integer">{finger_id}</FingerID>'

    body_xml = (
        f'<GetUserTemplate>'
        f'<ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>'
        f'<Arg>'
        f'<PIN xsi:type="xsd:integer">{pin}</PIN>'
        f'{finger_id_xml}'
        f'</Arg>'
        f'</GetUserTemplate>'
    )

    response = send_request(url, body_xml, debug=debug)
    return _parse_rows(response, TEMPLATE_FIELDS)


# ── TIME OPERATIONS ────────────────────────────────────────────────────────────

def get_machine_time(url: str, com_key: str, debug: bool = False) -> dict | None:
    """
    Ambil waktu saat ini dari mesin absensi (SOAP: GetDate).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        Dict berisi Date (YYYY-MM-DD) dan Time (HH:MM:SS);
        atau None jika gagal.
    """
    body_xml = (
        f'<GetDate>'
        f'<ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>'
        f'</GetDate>'
    )

    response = send_request(url, body_xml, debug=debug)
    rows = _parse_rows(response, ["Date", "Time"])
    return rows[0] if rows else None


def set_machine_time(url: str, com_key: str, dt: datetime | None = None, debug: bool = False) -> bool:
    """
    Sinkronisasi waktu mesin absensi dengan waktu yang diberikan (SOAP: SetDate).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        dt: Waktu yang akan disetel. Jika None, menggunakan waktu lokal saat ini.
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        True jika berhasil, False jika gagal.
    """
    if dt is None:
        dt = datetime.now()

    date_str = dt.strftime("%Y-%m-%d")
    time_str = dt.strftime("%H:%M:%S")

    body_xml = f"""<SetDate>
    <ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>
    <Arg>
      <Date xsi:type="xsd:string">{date_str}</Date>
      <Time xsi:type="xsd:string">{time_str}</Time>
    </Arg>
  </SetDate>"""

    response = send_request(url, body_xml, debug=debug)
    result_elem = response.find(".//Result")
    # Mesin mengembalikan "1" untuk sukses (dokumentasi menyebut "Succeed!",
    # tapi response nyata menggunakan "1")
    return result_elem is not None and result_elem.text in ("1", "Succeed!")


# ── ATTENDANCE LOG OPERATIONS ──────────────────────────────────────────────────

def get_att_log(url: str, com_key: str, pin: str = "All", debug: bool = False) -> list[dict]:
    """
    Ambil log absensi dari mesin (SOAP: GetAttLog).

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        pin: User ID untuk filter (nomor registrasi), atau "All" untuk semua pengguna
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        List of dict, masing-masing berisi PIN, DateTime, Verified, Status, WorkCode.
        List kosong jika tidak ada data.
    """
    body_xml = (
        f'<GetAttLog>'
        f'<ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>'
        f'<Arg>'
        f'<PIN xsi:type="xsd:integer">{pin}</PIN>'
        f'</Arg>'
        f'</GetAttLog>'
    )

    response = send_request(url, body_xml, debug=debug)
    return _parse_rows(response, ATTLOG_FIELDS)


def clear_att_log(url: str, com_key: str, debug: bool = False) -> bool:
    """
    Hapus semua log absensi dari mesin (SOAP: ClearData Value=1).

    Fungsi ini hanya untuk keperluan internal — tidak didaftarkan sebagai
    subcommand CLI maupun pilihan menu interaktif.

    Args:
        url: URL endpoint SOAP mesin
        com_key: Communication password mesin
        debug: Jika True, cetak raw XML response ke stdout

    Returns:
        True jika mesin melaporkan sukses, False jika gagal.
    """
    body_xml = (
        f'<ClearData>'
        f'<ArgComKey xsi:type="xsd:integer">{com_key}</ArgComKey>'
        f'<Arg>'
        f'<Value xsi:type="xsd:integer">1</Value>'
        f'</Arg>'
        f'</ClearData>'
    )

    response = send_request(url, body_xml, debug=debug)
    result_elem = response.find(".//Result")
    return result_elem is not None and result_elem.text in ("1", "Succeed!")
