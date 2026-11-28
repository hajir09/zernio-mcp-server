#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
ZERNIO MCP SERVER — STANDALONE RUNNER & CLI
=============================================================================
Entry point Model Context Protocol (MCP) Server untuk Zernio API.
Ringan, portabel, tanpa dependensi eksternal (pure Python standard library).
Mendukung eksekusi di Termux (Android), Linux, macOS, dan Windows.

Penggunaan:
  1. Mode Default (Stdio JSON-RPC MCP Server untuk Claude, Antigravity, Cursor):
     python server.py

  2. Cek Konfigurasi & Konektivitas Akun Zernio:
     python server.py --check

  3. Lihat Daftar Alat (Tools) yang Tersedia:
     python server.py --list-tools

  4. Simpan API Key Zernio ke Konfigurasi Lokal:
     python server.py --set-key <YOUR_ZERNIO_API_KEY>

  5. Atur Akun Default per Platform:
     python server.py --set-account <PLATFORM> <ACCOUNT_ID>
     Contoh: python server.py --set-account tiktok 65a8e0f12345
             python server.py --set-account youtube UC_x5XG1OV2P6uZZ5FSM9Ttw

  6. Lihat Status Konfigurasi Aktif:
     python server.py --info
=============================================================================
"""

import sys
import os
import json
import argparse
import logging

# Ensure root package is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from zernio_mcp.config import ConfigManager
from zernio_mcp.client import ZernioClient, ZernioError
from zernio_mcp.server import StdioMCPServer, SERVER_NAME, SERVER_VERSION


def setup_logging():
    """Route all loggers strictly to stderr to keep stdout 100% clean for JSON-RPC."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stderr,
    )


def cmd_check(config: ConfigManager):
    """Verify API key and test connection to Zernio API."""
    print("=" * 60)
    print(f"  {SERVER_NAME.upper()} v{SERVER_VERSION} — DIAGNOSTIK KONEKSI")
    print("=" * 60)

    cfg_dict = config.as_dict()
    print(f"Berkas Konfigurasi : {cfg_dict['config_path']}")
    print(f"Base URL Zernio    : {cfg_dict['base_url']}")
    print(f"Status API Key     : {cfg_dict['api_key_masked']}")
    print(f"Default Timezone   : {cfg_dict['default_timezone']}")

    accounts_map = cfg_dict.get("accounts", {})
    if accounts_map:
        print("Pemetaan Akun Default:")
        for p, acc in accounts_map.items():
            print(f"  - {p.upper():<12}: {acc}")
    else:
        print("Pemetaan Akun Default: Belum ada (dapat diatur dengan --set-account)")

    print("-" * 60)
    api_key = config.get_api_key()
    if not api_key:
        print("[!] PERINGATAN: ZERNIO_API_KEY belum dikonfigurasi!")
        print("    Gunakan perintah: python server.py --set-key <API_KEY>")
        print("    Atau export ZERNIO_API_KEY='<API_KEY>' di environment.")
        return 1

    print("[*] Menguji koneksi ke endpoint https://api.zernio.com/v1/accounts ...")
    client = ZernioClient(api_key=api_key, base_url=config.get_base_url())

    try:
        accounts = client.list_accounts()
        print(f"[OK] Berhasil terhubung ke Zernio API! Ditemukan {len(accounts)} akun.")
        for idx, acc in enumerate(accounts, 1):
            acc_id = acc.get("id") or acc.get("_id") or "N/A"
            platform = acc.get("platform", "unknown")
            username = acc.get("username") or acc.get("name") or acc.get("displayName") or "N/A"
            status = acc.get("status", "active")
            print(f"     {idx}. [{platform.upper()}] {username} (ID: {acc_id}) - Status: {status}")
        print("=" * 60)
        return 0
    except ZernioError as err:
        print(f"[X] Gagal terhubung ke Zernio API: {err.message} (HTTP {err.status_code})")
        if err.details:
            print(f"    Detail: {json.dumps(err.details, ensure_ascii=False)}")
        print("=" * 60)
        return 1
    except Exception as exc:
        print(f"[X] Kesalahan tak terduga: {exc}")
        print("=" * 60)
        return 1


def cmd_list_tools(server: StdioMCPServer):
    """Print available MCP tools in readable format."""
    print("=" * 60)
    print(f"  {SERVER_NAME.upper()} — DAFTAR ALAT (MCP TOOLS)")
    print("=" * 60)
    for tool in server.tools.get_definitions():
        name = tool["name"]
        desc = tool["description"]
        props = tool["inputSchema"].get("properties", {})
        req = tool["inputSchema"].get("required", [])
        print(f"• Tool: {name}")
        print(f"  Deskripsi: {desc}")
        print(f"  Parameter:")
        for p_name, p_info in props.items():
            req_flag = " (Wajib)" if p_name in req else " (Opsional)"
            p_desc = p_info.get("description", "")
            print(f"    - {p_name}{req_flag}: {p_desc}")
        print()


def main():
    setup_logging()

    parser = argparse.ArgumentParser(
        description="Zernio Standalone MCP Server (Pure Python Stdio Runner)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--config", "-c", help="Jalur kustom ke berkas konfigurasi JSON")
    parser.add_argument("--check", action="store_true", help="Cek kesiapan konfigurasi & uji koneksi Zernio")
    parser.add_argument("--list-tools", action="store_true", help="Tampilkan daftar alat MCP beserta skema input")
    parser.add_argument("--info", action="store_true", help="Tampilkan informasi konfigurasi aktif saat ini")
    parser.add_argument("--set-key", metavar="API_KEY", help="Simpan Zernio API Key ke berkas konfigurasi")
    parser.add_argument(
        "--set-account",
        nargs=2,
        metavar=("PLATFORM", "ACCOUNT_ID"),
        help="Simpan ID Akun default untuk platform tertentu (contoh: --set-account tiktok 12345)",
    )

    args = parser.parse_args()

    config = ConfigManager(config_path=args.config)

    # 1. Action: Set API Key
    if args.set_key:
        if config.set_api_key(args.set_key):
            print(f"[OK] Zernio API Key berhasil disimpan ke: {config.config_path}")
            return 0
        else:
            print("[X] Gagal menyimpan API Key ke berkas konfigurasi.", file=sys.stderr)
            return 1

    # 2. Action: Set Account ID
    if args.set_account:
        plat, acc_id = args.set_account
        if config.set_account_id(plat, acc_id):
            print(f"[OK] Akun default untuk {plat.upper()} berhasil disimpan ({acc_id}) ke: {config.config_path}")
            return 0
        else:
            print(f"[X] Gagal menyimpan akun default untuk {plat}.", file=sys.stderr)
            return 1

    # 3. Action: Info
    if args.info:
        print(json.dumps(config.as_dict(), indent=2, ensure_ascii=False))
        return 0

    # 4. Action: Check
    if args.check:
        return cmd_check(config)

    server = StdioMCPServer(config=config)

    # 5. Action: List Tools
    if args.list_tools:
        cmd_list_tools(server)
        return 0

    # 6. Default Mode: Run Stdio MCP Server
    server.run()
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
