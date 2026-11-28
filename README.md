# Zernio MCP Server (Standalone & Portable) 🚀

Server **Model Context Protocol (MCP)** mandiri, ringan, dan portabel untuk integrasi **Zernio API** (multi-platform social media auto-posting & native scheduling).

Dirancang khusus dengan prinsip **Zero-Dependency** menggunakan pustaka standar Python murni. Server ini dapat langsung dijalankan di lingkungan desktop (Linux, macOS, Windows) maupun smartphone Android melalui **Termux** tanpa memerlukan kompilasi native atau instalasi paket eksternal (`pip install`).

---

## ✨ Fitur Utama

- **Zero-Dependency & Super Ringan:** Berjalan langsung di atas Python 3.8+ murni menggunakan `urllib.request`, `json`, `ssl`, dan `argparse`. Sangat hemat memori (< 25 MB RAM).
- **Protokol Standar Stdio MCP (JSON-RPC 2.0):** Kompatibel penuh dengan **Antigravity IDE**, **Claude Desktop**, **Cursor**, **Continue**, **Roo Code**, dan klien MCP lainnya.
- **Garansi Zero Log-Pollution:** Saluran `stdout` dijaga 100% murni hanya untuk paket pesan JSON-RPC MCP. Semua log, notifikasi diagnostik, dan debug dialirkan ke `stderr`.
- **Multi-Platform Posting & Scheduling:**
  - **YouTube:** Mendukung YouTube Shorts dan Video reguler dengan parameter judul (`title`, maks 100 karakter), deskripsi/caption, visibilitas (`public`, `unlisted`, `private`), penanda `madeForKids`, tag, dan otomatis konversi payload video tunggal yang taat format API Zernio.
  - **TikTok:** Mendukung unggah Video pendek maupun Foto Carousel, caption, hashtag, dan izin interaksi (komentar, duet, stitch).
  - **Instagram:** Reels dan Feed carousel otomatis terdeteksi berdasarkan tipe media (video vs gambar).
  - **Facebook, X (Twitter), Pinterest, LinkedIn, Threads:** Dukungan payload posting lintas platform secara terpadu.
- **Deteksi Media Cerdas:** Otomatis memvalidasi ekstensi berkas (`.mp4`, `.mov`, `.webm`, `.jpg`, `.png`, dll.) dari URL media.
- **Penjadwalan Asli (Native Scheduling):** Mendukung parameter `scheduled_at` (ISO 8601) untuk antrian jadwal server Zernio atau publikasi instan (`publishNow=true`).
- **Proteksi Duplikasi (Graceful 409):** Translasi pesan error yang jelas bagi AI Agent saat mendeteksi konten duplikat yang baru saja dijadwalkan.
- **Manajemen Konfigurasi Fleksibel & Aman:** Resolusi API Key dan ID Akun default bertingkat (`CLI` > `Environment Variables` > `zernio_config.json` lokal > `~/.config/zernio/config.json`) dengan proteksi sanitasi `.gitignore` anti-kebocoran rahasia.

---

## 📂 Struktur Proyek

```
zernio-mcp-server/
├── server.py                  # Entrypoint CLI & peluncur Stdio MCP Server
├── setup.sh                   # Skrip otomatisasi setup & verifikasi cepat
├── pyproject.toml             # Standar packaging Python (PEP 517/621)
├── requirements.txt           # Catatan dependensi (Zero mandatory packages)
├── .gitignore                 # Filter berkas kredensial, cache, & runtime
├── .env.example               # Template environment variables portabel
├── zernio_config.example.json # Template konfigurasi JSON portabel
├── README.md                  # Dokumentasi utama (Desktop & Server)
├── TERMUX_GUIDE.md            # Panduan instalasi langkah-demi-langkah di Termux Android
└── zernio_mcp/
    ├── __init__.py            # Inisialisasi package
    ├── server.py              # Handler protokol JSON-RPC 2.0 Stdio
    ├── client.py              # Klien REST API Zernio (urllib zero-dep)
    ├── config.py              # Pengelola konfigurasi (file + env + runtime)
    └── tools.py               # Skema & eksekutor alat MCP
```

---

## ⚡ Panduan Cepat (Desktop & Server Linux / macOS / Windows)

### 1. Kebutuhan Sistem
- Python 3.8 atau lebih baru.
- Akun dan API Key dari [Zernio Dashboard](https://zernio.com).

### 2. Pemasangan & Persiapan
```bash
# Clone repositori mandiri
git clone https://github.com/hajir09/zernio-mcp-server.git
cd zernio-mcp-server

# Berikan izin dan jalankan skrip setup otomatis
chmod +x setup.sh && ./setup.sh
```

### 3. Konfigurasi API Key & Akun Default
Pilih salah satu metode berikut:

**Metode A: Melalui Perintah CLI Bawaan (Disimpan Aman di `zernio_config.json`)**
```bash
# Simpan API Key Zernio
python server.py --set-key "ZERNIO_API_KEY_ANDA"

# (Opsional) Simpan ID Akun default agar tidak perlu mengisi account_id setiap posting
python server.py --set-account youtube "ID_AKUN_YOUTUBE_ANDA"
python server.py --set-account tiktok "ID_AKUN_TIKTOK_ANDA"
```

**Metode B: Melalui Environment Variable**
```bash
export ZERNIO_API_KEY="ZERNIO_API_KEY_ANDA"
export ZERNIO_ACCOUNT_ID_YOUTUBE="ID_AKUN_YOUTUBE_ANDA"
export ZERNIO_ACCOUNT_ID_TIKTOK="ID_AKUN_TIKTOK_ANDA"
```

**Metode C: Menggunakan Berkas `zernio_config.json`**
Salin `zernio_config.example.json` menjadi `zernio_config.json`:
```json
{
  "api_key": "ZERNIO_API_KEY_ANDA",
  "base_url": "https://api.zernio.com/v1",
  "default_timezone": "Asia/Jakarta",
  "accounts": {
    "youtube": "ID_AKUN_YOUTUBE_ANDA",
    "tiktok": "ID_AKUN_TIKTOK_ANDA"
  }
}
```

### 4. Uji Diagnostik & Koneksi
Pastikan koneksi ke API Zernio berhasil:
```bash
python server.py --check
```
Output sukses akan menampilkan daftar akun media sosial yang terhubung beserta ID uniknya.

---

## 📱 Panduan Pemasangan di Termux (Android)

Untuk panduan mendalam tentang setup di Android Termux (termasuk background execution dan SSH bridge), silakan baca [TERMUX_GUIDE.md](./TERMUX_GUIDE.md).

### Ringkasan Cepat di Termux:
```bash
# 1. Update paket dan pasang git + python
pkg update -y && pkg install git python -y

# 2. Clone repositori
git clone https://github.com/hajir09/zernio-mcp-server.git
cd zernio-mcp-server

# 3. Simpan API Key Zernio Anda
python server.py --set-key "ZERNIO_API_KEY_ANDA"

# 4. Verifikasi koneksi
python server.py --check

# 5. Jalankan server MCP Stdio
python server.py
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
        "/ABSOLUTE/PATH/TO/zernio-mcp-server/server.py"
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
- **Linux:** `~/.config/Claude/claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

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
      "args": [
        "/ABSOLUTE/PATH/TO/zernio-mcp-server/server.py"
      ]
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
    "platform": "youtube",
    "media_urls": [
      "https://example.com/assets/video_shorts.mp4"
    ],
    "title": "Benda Paling Rapuh vs Matras Superkuat #Shorts",
    "caption": "Eksperimen ketahanan matras superkuat terhadap benturan ekstrem! #viral #science",
    "scheduled_at": "2026-11-28T18:00:00"
  }
}
```

---

## 💻 Perintah CLI yang Tersedia

```bash
# Menjalankan server MCP Stdio (default mode)
python server.py

# Diagnostik koneksi dan melihat daftar akun media sosial yang aktif
python server.py --check

# Menampilkan informasi skema semua alat MCP
python server.py --list-tools

# Menyimpan API Key ke konfigurasi lokal
python server.py --set-key <API_KEY>

# Menyimpan ID Akun default per platform
python server.py --set-account youtube <ACCOUNT_ID>
python server.py --set-account tiktok <ACCOUNT_ID>

# Melihat status konfigurasi aktif (API Key tersensor aman)
python server.py --info
```

---

## 🔒 Keamanan & Sanitasi Kredensial

- Berkas `zernio_config.json`, `.env`, dan berkas lokal kredensial lainnya telah didaftarkan dalam `.gitignore` sehingga tidak akan pernah ikut terunggah ke repositori Git publik.
- Jangan pernah membagikan API Key pribadi Anda kepada pihak yang tidak berwenang. Gunakan template `.env.example` dan `zernio_config.example.json` untuk berbagi konfigurasi proyek.

---

## 📄 Lisensi
Didistribusikan di bawah lisensi MIT. Hak Cipta (c) 2026 INAFA AI Team.
