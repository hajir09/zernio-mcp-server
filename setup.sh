#!/usr/bin/env bash
# =============================================================================
# ZERNIO MCP SERVER — SETUP & VERIFIKASI CEPAT
# =============================================================================
# Kompatibel dengan: Termux (Android), Ubuntu/Debian, Fedora, Arch, macOS
# =============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

echo "============================================================"
echo "  🚀 INAFA AI — ZERNIO MCP SERVER SETUP"
echo "============================================================"

# 1. Cek Python
if command -v python3 >/dev/null 2>&1; then
    PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PY_BIN="python"
else
    echo "❌ Python tidak ditemukan! Harap pasang Python 3.8+ terlebih dahulu."
    echo "   Termux : pkg install python"
    echo "   Ubuntu : sudo apt install python3"
    exit 1
fi

PY_VER=$($PY_BIN -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
echo "✓ Menggunakan Python: $PY_BIN (versi $PY_VER)"

# 2. Atur permission eksekusi
chmod +x server.py
echo "✓ Izin eksekusi server.py telah disetel."

# 3. Buat konfigurasi awal jika belum ada
if [ ! -f "zernio_config.json" ] && [ ! -f "$HOME/.config/zernio/config.json" ]; then
    if [ -n "$ZERNIO_API_KEY" ]; then
        echo "✓ Menemukan ZERNIO_API_KEY dari environment variable."
        $PY_BIN server.py --set-key "$ZERNIO_API_KEY" >/dev/null 2>&1
    else
        echo "ℹ Berkas konfigurasi belum ada. Menyalin contoh konfigurasi..."
        cp zernio_config.example.json zernio_config.json
        echo "✓ Dibuat berkas template: zernio_config.json"
        echo "  Silakan isi API Key Anda di zernio_config.json atau jalankan:"
        echo "  python server.py --set-key <API_KEY>"
    fi
fi

# 4. Verifikasi alat MCP
echo ""
echo "------------------------------------------------------------"
echo "🛠  Daftar Alat MCP yang Tersedia:"
echo "------------------------------------------------------------"
$PY_BIN server.py --list-tools | grep "• Tool:"

echo ""
echo "------------------------------------------------------------"
echo "🔍 Diagnostik Kesiapan:"
echo "------------------------------------------------------------"
$PY_BIN server.py --check || true

echo ""
echo "============================================================"
echo "🎉 Setup Selesai!"
echo "Untuk menjalankan server MCP:"
echo "  $PY_BIN server.py"
echo "============================================================"
