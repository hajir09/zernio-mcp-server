# Zernio MCP Server (Standalone & Portable) 🚀

Server **Model Context Protocol (MCP)** mandiri, ringan, dan portabel untuk integrasi **Zernio API** (multi-platform social media auto-posting & native scheduling).

Dirancang khusus dengan prinsip **Zero-Dependency** menggunakan pustaka standar Python murni. Server ini dapat langsung dijalankan di lingkungan desktop (Linux, macOS, Windows) maupun perangkat bergerak Android melalui **Termux** tanpa memerlukan kompilasi native atau dependensi berat.

---

## ✨ Fitur Utama

- **Zero-Dependency & Ringan:** Berjalan langsung di atas Python 3.8+ tanpa `pip install` paket tambahan apa pun. Sangat hemat memori (< 25 MB RAM).
- **Protokol Standar Stdio MCP (JSON-RPC 2.0):** Kompatibel penuh dengan **Claude Desktop**, **Antigravity**, **Cursor**, **Continue**, **Roo Code**, dan klien MCP lainnya.
- **Garansi Zero Log-Pollution:** Saluran `stdout` dijaga 100% murni hanya untuk paket JSON-RPC MCP. Semua log dan diagnostik dialirkan ke `stderr`.
- **Multi-Platform Posting & Scheduling:**
  - **TikTok:** Mendukung unggah Video pendek maupun Foto Carousel, caption, hashtag, dan izin interaksi (komentar, duet, stitch).
  - **YouTube:** Mendukung YouTube Shorts dan Video reguler, penyesuaian judul (maksimal 100 karakter), visibilitas (`public`, `unlisted`, `private`), penanda `madeForKids`, kategori, dan tag.
  - **Instagram:** Reels dan Feed carousel otomatis terdeteksi berdasarkan tipe media.
  - **Facebook, X (Twitter), Pinterest, LinkedIn, Threads:** Dukungan payload lintas platform.
- **Deteksi Media Cerdas:** Otomatis mendeteksi tipe file (video vs gambar) dari URL atau ekstensi.
- **Penjadwalan Asli (Native Scheduling):** Mendukung parameter `scheduled_at` (ISO 8601) untuk antrian jadwal Zernio atau publish langsung saat itu juga (`publishNow=true`).
- **Proteksi Duplikasi (Graceful 409):** Mencegah penolakan posting beruntun dengan translasi pesan error yang jelas bagi LLM.
- **Manajemen Konfigurasi Fleksibel:** Pengaturan API Key dan ID Akun default dapat melalui CLI, environment variables, berkas `zernio_config.json`, atau langsung via tool MCP `zernio_configure`.

---

## 📂 Struktur Proyek

```
zernio-mcp-server/
├── server.py                  # Entrypoint CLI & peluncur Stdio MCP Server
├── setup.sh                   # Skrip otomatisasi instalasi & verifikasi
├── pyproject.toml             # Standar packaging Python (PEP 517/621)
├── requirements.txt           # Catatan dependensi (Zero mandatory packages)
├── .gitignore                 # Filter berkas kredensial & cache
├── .env.example               # Template environment variables
├── zernio_config.example.json # Template konfigurasi JSON
├── README.md                  # Dokumentasi utama
├── TERMUX_GUIDE.md            # Panduan instalasi langkah-demi-langkah di Termux Android
└── zernio_mcp/
    ├── __init__.py            # Inisialisasi package
    ├── server.py              # Handler protokol JSON-RPC 2.0 Stdio
    ├── client.py              # Klien REST API Zernio (urllib zero-dep)
    ├── config.py              # Pengelola konfigurasi (file + env + runtime)
    └── tools.py               # Skema & eksekutor alat MCP
```

---

## ⚡ Panduan Cepat (Desktop & Server)

### 1. Kebutuhan Sistem
- Python 3.8 atau lebih baru.
- Akun dan API Key dari [Zernio Dashboard](https://zernio.com).

### 2. Pemasangan & Persiapan
```bash
# Clone repositori
git clone https://github.com/hajir09/zernio-mcp-server.git
cd zernio-mcp-server

# Jalankan skrip setup otomatis
chmod +x setup.sh && ./setup.sh
```

### 3. Konfigurasi API Key
Anda dapat menyetel API Key dengan salah satu metode berikut:

**Metode A: Melalui Perintah CLI (Disimpan Lokal)**
```bash
python server.py --set-key "ZERNIO_API_KEY_ANDA"
```

**Metode B: Melalui Environment Variable**
```bash
export ZERNIO_API_KEY="ZERNIO_API_KEY_ANDA"
```

**Metode C: Menggunakan Berkas `zernio_config.json`**
```json
{
  "api_key": "ZERNIO_API_KEY_ANDA",
  "base_url": "https://api.zernio.com/v1",
  "default_timezone": "Asia/Jakarta"
}
```

### 4. Uji Diagnostik & Koneksi
Pastikan koneksi ke API Zernio berhasil:
```bash
python server.py --check
```

---

## 📱 Panduan Pemasangan di Termux (Android)

Untuk panduan lengkap pemasangan di Android Termux, silakan baca [TERMUX_GUIDE.md](./TERMUX_GUIDE.md).

Ringkasan cepat di Termux:
```bash
pkg update && pkg install python git -y
git clone https://github.com/hajir09/zernio-mcp-server.git
cd zernio-mcp-server
python server.py --set-key "API_KEY_ANDA"
python server.py --check
```

---

## 🔌 Integrasi Klien AI & MCP

### 1. Antigravity IDE (`mcp.json`)
Tambahkan ke konfigurasi `mcp.json` Anda:
```json
{
  "mcpServers": {
    "zernio": {
      "command": "python3",
      "args": [
        "/path/ke/zernio-mcp-server/server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1",
        "ZERNIO_API_KEY": "ZERNIO_API_KEY_ANDA"
      }
    }
  }
}
```

### 2. Claude Desktop (`claude_desktop_config.json`)
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux:** `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "zernio": {
      "command": "python",
      "args": [
        "/ABSOLUTE/PATH/TO/zernio-mcp-server/server.py"
      ],
      "env": {
        "ZERNIO_API_KEY": "ZERNIO_API_KEY_ANDA"
      }
    }
  }
}
```

### 3. Cursor (`~/.cursor/mcp.json`)
```json
{
  "mcpServers": {
    "zernio": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/TO/zernio-mcp-server/server.py"]
    }
  }
}
```

---

## 🛠 Daftar Alat MCP (Tools Reference)

| Tool Name | Deskripsi | Parameter Utama |
|---|---|---|
| `zernio_post` | Mengunggah atau menjadwalkan konten (video/foto) ke platform sosial | `platform`, `media_urls`, `caption`, `title`, `scheduled_at`, `account_id` |
| `zernio_list_accounts` | Mengambil daftar semua akun media sosial yang terhubung di Zernio | *Tidak ada* |
| `zernio_list_posts` | Melihat riwayat atau antrian postingan aktif/terjadwal | `limit`, `page`, `status` |
| `zernio_get_post` | Melihat detail status publikasi berdasarkan ID postingan | `post_id` |
| `zernio_delete_post` | Membatalkan atau menghapus postingan terjadwal dari antrian | `post_id` |
| `zernio_configure` | Memeriksa atau memperbarui API key & preferensi akun lokal | `action` ('get'/'set'), `api_key`, `platform`, `account_id` |

### Contoh Pemanggilan Tool oleh AI (`zernio_post`)

```json
{
  "name": "zernio_post",
  "arguments": {
    "platform": "tiktok",
    "media_urls": [
      "https://example.com/assets/video_promo.mp4"
    ],
    "caption": "Tips cerdas meningkatkan penjualan online! #bisnis #marketing #fyp",
    "scheduled_at": "2026-11-28T18:00:00"
  }
}
```

---

## 💻 Perintah CLI yang Tersedia

```bash
# Menjalankan server MCP Stdio (default)
python server.py

# Diagnostik koneksi dan daftar akun terhubung
python server.py --check

# Menampilkan informasi skema semua alat MCP
python server.py --list-tools

# Menyimpan API Key
python server.py --set-key <API_KEY>

# Menyimpan ID Akun default per platform
python server.py --set-account tiktok <ACCOUNT_ID>
python server.py --set-account youtube <CHANNEL_ID>

# Melihat konfigurasi lokal saat ini
python server.py --info
```

---

## 📄 Lisensi
Didistribusikan di bawah lisensi MIT. Hak Cipta (c) 2026 INAFA AI Team.
