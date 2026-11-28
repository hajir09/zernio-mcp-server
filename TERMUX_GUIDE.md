# Panduan Instalasi & Eksekusi Zernio MCP Server di Termux (Android) 📱

Panduan ini memandu Anda mengoperasikan **Zernio MCP Server** secara mandiri di smartphone Android menggunakan **Termux**. Server ini 100% menggunakan pustaka standar Python sehingga **tidak membutuhkan kompilasi native atau root access**.

---

## 1. Persiapan Awal di Termux

Buka aplikasi **Termux** di perangkat Android Anda, kemudian jalankan pembaruan paket sistem dasar:

```bash
# 1. Update repository dan paket dasar
pkg update -y && pkg upgrade -y

# 2. Pasang Git dan Python 3
pkg install git python -y

# 3. (Opsional) Berikan izin akses penyimpanan internal jika ingin memposting file lokal
termux-setup-storage
```

---

## 2. Unduh Repositori Proyek

Clone repositori Zernio MCP Server ke dalam direktori Termux Anda:

```bash
git clone https://github.com/hajir09/zernio-mcp-server.git
cd zernio-mcp-server
```

---

## 3. Konfigurasi API Key Zernio

Anda dapat menyetel API Key Zernio langsung menggunakan perintah bawaan server:

```bash
# Simpan API Key Anda
python server.py --set-key "ZERNIO_API_KEY_ANDA"
```
Konfigurasi akan otomatis disimpan secara aman di `zernio_config.json` lokal Termux Anda.

Jika Anda ingin menyetel akun default untuk platform tertentu (misalnya TikTok atau YouTube), Anda dapat menjalankannya langsung:
```bash
# Contoh mapping ID akun default:
python server.py --set-account tiktok 65a8e0f12345
python server.py --set-account youtube UC_x5XG1OV2P6uZZ5FSM9Ttw
```

---

## 4. Uji Koneksi & Verifikasi

Jalankan perintah pengecekan diagnostik untuk memastikan Termux Anda dapat berkomunikasi dengan API Zernio:

```bash
python server.py --check
```

Bila berhasil, Anda akan melihat pesan:
```
[OK] Berhasil terhubung ke Zernio API! Ditemukan X akun.
     1. [TIKTOK] AkunSaya (ID: 65a8e0f12345) - Status: active
     2. [YOUTUBE] ChannelSaya (ID: UC_x5X...) - Status: active
```

---

## 5. Menjalankan Server MCP di Termux

### A. Mode Stdio (Untuk Klien MCP / AI Agent Lokal)
```bash
python server.py
```
Server akan mendengarkan protokol input/output JSON-RPC 2.0 melalui terminal.

### B. Otomatisasi Terjadwal via Crontab Termux (Opsional)
Jika Anda ingin smartphone Android Anda bertindak sebagai worker background posting mandiri:
```bash
# Pasang cronie di Termux
pkg install cronie -y

# Tambahkan task terjadwal
crontab -e
```

---

## 6. Integrasi dengan Klien MCP Mobile atau SSH Remote

Jika Anda menghubungkan aplikasi LLM Desktop / Laptop ke Termux melalui SSH (`sshd`):

Pada konfigurasi MCP desktop Anda (`claude_desktop_config.json` atau `mcp.json`):
```json
{
  "mcpServers": {
    "zernio-termux": {
      "command": "ssh",
      "args": [
        "-p", "8022",
        "u0_a123@IP_ANDROID",
        "python", "~/zernio-mcp-server/server.py"
      ]
    }
  }
}
```

---

## 7. Pemecahan Masalah (Troubleshooting)

- **Masalah SSL Certificate di Termux:**
  Jika Anda menemui galat sertifikat SSL saat menghubungi endpoint API:
  ```bash
  pkg install ca-certificates -y
  update-ca-trust
  ```

- **Termux Dihentikan oleh Sistem Android (Battery Saver):**
  Agar server tetap dapat berjalan di latar belakang:
  1. Masuk ke Pengaturan HP Android Anda -> Aplikasi -> Termux.
  2. Pilih Penggunaan Baterai -> Ubah menjadi **Tanpa Batasan (Unrestricted)**.
  3. Buka notifikasi Termux dan pilih tombol **Acquire Wakelock**.

Selamat mencoba! Server Zernio kini aktif di genggaman Anda.
