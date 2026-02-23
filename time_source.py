"""
Modul pengambil waktu resmi dari sumber eksternal terpercaya.

Urutan prioritas:
  1. NTP server (primer) — akurat, ringan, standar industri
  2. HTTP Time API / worldtimeapi.org (fallback) — menembus firewall yang blokir UDP 123
  3. Gagalkan operasi — jika keduanya tidak tersedia

TIDAK menggunakan jam lokal PC, karena jam PC dapat dimanipulasi.
"""

import logging
import socket
from datetime import datetime

import ntplib
import pytz
import requests

_logger = logging.getLogger("x802.time")


def get_authoritative_time(ntp_server: str = "pool.ntp.org", timezone: str = "Asia/Jakarta") -> datetime:
    """
    Ambil waktu resmi dan kembalikan sebagai datetime lokal (naive, tanpa tzinfo).

    Args:
        ntp_server: Alamat NTP server. Default: pool.ntp.org.
        timezone:   Nama timezone pytz, misal 'Asia/Jakarta'. Default: Asia/Jakarta.

    Returns:
        datetime naive (tanpa tzinfo) sudah dikonversi ke timezone yang diminta.

    Raises:
        RuntimeError: Jika NTP dan HTTP Time API keduanya tidak dapat dijangkau.
    """
    tz = pytz.timezone(timezone)

    # ── Primer: NTP ───────────────────────────────────────────────────────────
    try:
        client = ntplib.NTPClient()
        response = client.request(ntp_server, version=3)
        utc_dt = datetime.utcfromtimestamp(response.tx_time)
        local_dt = pytz.utc.localize(utc_dt).astimezone(tz)
        return local_dt.replace(tzinfo=None)
    except (ntplib.NTPException, socket.gaierror, socket.timeout, OSError) as e:
        _logger.error("NTP '%s' gagal: %s", ntp_server, e)

    # ── Fallback: HTTP Time API (worldtimeapi.org) ────────────────────────────
    try:
        url = f"http://worldtimeapi.org/api/timezone/{timezone}"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        # Field 'datetime' sudah dalam timezone yang diminta, e.g. "2026-02-23T08:00:00.123456+07:00"
        local_dt = datetime.fromisoformat(data["datetime"])
        return local_dt.replace(tzinfo=None)
    except Exception as e:
        _logger.error("HTTP Time API gagal: %s", e)

    # ── Gagalkan ──────────────────────────────────────────────────────────────
    raise RuntimeError(
        "Tidak dapat mengambil waktu resmi dari sumber terpercaya.\n"
        f"  - NTP server '{ntp_server}' tidak dapat dijangkau (port UDP 123 mungkin diblokir).\n"
        "  - HTTP Time API (worldtimeapi.org) tidak dapat dijangkau.\n"
        "Pastikan perangkat terhubung ke internet dan coba lagi."
    )
