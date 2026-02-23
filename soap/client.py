"""
Low-level SOAP client untuk mesin absensi.
Mengirim raw XML langsung via HTTP POST (tanpa SOAP envelope),
sesuai perilaku perangkat yang menggunakan endpoint /iWsService.
"""

import xml.etree.ElementTree as ET
import requests


def send_request(url: str, body_xml: str, timeout: int = 10, debug: bool = False) -> ET.Element:
    """
    Kirim request ke mesin absensi.

    Perangkat ini menggunakan raw XML tanpa SOAP envelope —
    body XML dikirim langsung sebagai payload HTTP POST.

    Args:
        url: URL endpoint mesin (misal http://192.168.1.201/iWsService)
        body_xml: Perintah XML (misal <GetAllUserInfo>...</GetAllUserInfo>)
        timeout: Timeout request dalam detik
        debug: Jika True, cetak raw XML response ke stdout sebelum parsing

    Returns:
        Elemen root dari XML response

    Raises:
        requests.exceptions.ConnectionError: Jika tidak bisa terhubung ke mesin
        requests.exceptions.Timeout: Jika request melewati batas waktu
        ValueError: Jika response bukan XML yang valid
    """
    headers = {
        "Content-Type": "text/xml",
    }

    if debug:
        print("\n--- RAW REQUEST ---")
        print(body_xml)
        print("-------------------\n")

    response = requests.post(url, data=body_xml.encode("utf-8"), headers=headers, timeout=timeout)
    response.raise_for_status()

    if debug:
        print("\n--- RAW RESPONSE ---")
        print(response.text)
        print("--------------------\n")

    try:
        root = ET.fromstring(response.text)
    except ET.ParseError as e:
        raise ValueError(f"Response bukan XML yang valid: {e}\nResponse: {response.text[:500]}")

    return root


