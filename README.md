# ubp-auto-attendance

Automated attendance script for UBP Karawang e-learning (Moodle BOC) and SIKUROBE using Python, Playwright, and GitHub Actions.

# 🤖 UBP Auto Attendance Bot

*Otomatisasi Presensi E-Learning (BOC) & SIKUROBE UBP Karawang via GitHub Actions, Playwright, dan Bot Telegram*

[![Python Version](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/playwright-chromium-green.svg)](https://playwright.dev/)
[![GitHub Actions](https://img.shields.io/badge/github-actions-2088FF.svg)](https://github.com/features/actions)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

## 📌 Deskripsi

*UBP Auto Attendance* adalah bot presensi otomatis yang dirancang khusus untuk sistem perkuliahan Universitas Buana Perjuangan (UBP) Karawang, mencakup **E-Learning (BOC Moodle)** maupun **SIKUROBE**.

Proyek ini berjalan di cloud menggunakan *GitHub Actions* sesuai jadwal perkuliahan maupun pemicu manual lewat Telegram tanpa memerlukan server aktif atau menyalakan PC/HP secara terus-menerus.

## ✨ Fitur Utama

- ⏰ **Otomatisasi Terjadwal (Cron):** Berjalan otomatis mengikuti slot jam perkuliahan Moodle (BOC) pada hari Senin, Selasa, Kamis, dan Jumat.
- 📍 **Presensi SIKUROBE + Mock GPS:** Mendukung presensi link scan QR SIKUROBE (`kurobe.ubpkarawang.ac.id`) dengan koordinat GPS otomatis di area Kampus UBP Karawang.
- 💬 **Kontrol via Bot Telegram:** Mendukung pemicu absensi manual lewat perintah `/absen` (Moodle) dan `/kurobe <link>` (SIKUROBE) dengan validasi keamanan Chat ID.
- ⚡ **Headless Automation:** Menggunakan Playwright Chromium untuk navigasi browser yang cepat dan andal.
- 🔐 **Keamanan Terjamin:** Kredensial akun disimpan terenkripsi menggunakan *GitHub Repository Secrets*.
- 📸 **Validasi & Bukti Layar:** Mengambil *screenshot* bukti keberhasilan/kegagalan presensi secara otomatis, mengirimkannya ke Telegram, lalu membersihkan file sementara.

## 📅 Pemetaan Jadwal Perkuliahan (Kelas IF24C)

Sistem akan mengecek dan memproses mata kuliah Moodle (BOC) sesuai dengan hari perkuliahan aktif:

| **Hari** | **Jam (WIB)** | **Kode Matkul** | **Mata Kuliah** | **Status** |
| :--- | :--- | :--- | :--- | :--- |
| **Senin** | 11.00 - 12.40 | IF1220029 | Interaksi Manusia dan Komputer | 🟢 Active |
| | 13.00 - 14.40 | IF1220028 | Manajemen Proyek | 🟢 Active |
| **Selasa** | 13.00 - 14.40 | IF1220026 | Etika Profesi Teknologi Informasi | 🟢 Active |
| **Kamis** | 11.00 - 12.40 | IF1220042 | Sistem Mikroprosesor | 🟢 Active |
| | 13.00 - 14.40 | IF1220027 | Sistem Terdistribusi | 🟢 Active |
| **Jumat** | 11.00 - 12.40 | UBPIF0008 | Kewirausahaan | 🟢 Active |
| | 13.00 - 14.40 | IF1220019 | Sistem Operasi | 🟢 Active |

## 🛠️ Panduan Instalasi & Konfigurasi

### 1. Fork / Clone Repository

Pastikan repositori ini diset ke mode **Private** untuk menjaga privasi kredensial dan jadwal.

### 2. Atur GitHub Secrets

Buka **Settings** → **Secrets and variables** → **Actions** pada repositori GitHub Anda, lalu tambahkan *secrets* berikut:

| **Name** | **Description** | **Required** |
| :--- | :--- | :--- |
| `UBP_USER` | NIM / Username E-Learning & SIKUROBE UBP | **Wajib** |
| `UBP_PASS` | Password E-Learning UBP | **Wajib** |
| `TELEGRAM_TOKEN` | Token Bot Telegram dari @BotFather | **Opsional** |
| `TELEGRAM_CHAT_ID` | Chat ID Telegram pemilik bot (notifikasi & otorisasi) | **Opsional** |

## 🤖 Perintah Bot Telegram (`bot_tele.py`)

Jika menjalankan bot Telegram pemicu (`bot_tele.py`), gunakan environment variable tambahan `GITHUB_PAT` (Personal Access Token GitHub dengan izin `repo` / `workflow`), lalu kirim perintah berikut ke bot:

- `/absen` — Memicu pengecekan dan presensi E-Learning Moodle (BOC) secara manual.
- `/kurobe <link_presensi>` — Memproses presensi SIKUROBE dengan simulasi lokasi GPS kampus UBP Karawang.

## 💻 Penggunaan Lokal (Pengujian)

Jika ingin menjalankan script di komputer lokal:

```bash
# 1. Clone repository
git clone [https://github.com/yannskuyy091/ubp-auto-attendance.git](https://github.com/yannskuyy091/ubp-auto-attendance.git)
cd ubp-auto-attendance

# 2. Buat & aktifkan virtual environment
python -m venv venv
source venv/bin/activate      # Untuk Linux/macOS
# venv\Scripts\activate       # Untuk Windows

# 3. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 4. Set Environment Variables & Jalankan
export UBP_USER="NIM_ANDA"
export UBP_PASS="PASSWORD_ANDA"

# Uji absensi Moodle (BOC)
python absen_ubp.py

# Uji absensi SIKUROBE
export KUROBE_URL="[https://kurobe.ubpkarawang.ac.id/presensi/scan/TOKEN_SESI](https://kurobe.ubpkarawang.ac.id/presensi/scan/TOKEN_SESI)"
python absen_kurobe.py
