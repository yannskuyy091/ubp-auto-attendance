# ubp-auto-attendance
Automated attendance script for UBP Karawang e-learning using Python, Playwright, and GitHub Actions.
<div align="center">

# 🤖 UBP Auto Attendance Bot

**Otomatisasi Presensi E-Learning UBP Karawang Terjadwal via GitHub Actions & Playwright**

[![Python Version](https://img.shields.io/badge/python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Automation-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automation-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

</div>

---

## 📌 Deskripsi

**UBP Auto Attendance** adalah bot presensi otomatis yang dirancang khusus untuk platform e-learning Universitas Buana Perjuangan (UBP) Karawang berbasis Moodle. 

Proyek ini berjalan di cloud menggunakan **GitHub Actions** sesuai jadwal perkuliahan tanpa memerlukan server aktif atau menyalakan PC/HP secara manual.

---

## ✨ Fitur Utama

- ⏰ **Otomatisasi Terjadwal (Cron):** Berjalan secara otomatis mengikuti slot jam masuk perkuliahan.
- ⚡ **Headless Automation:** Menggunakan Playwright Chromium untuk navigasi browser yang cepat dan andal.
- 🔐 **Keamanan Terjamin:** Kredensial akun disimpan terenkripsi menggunakan **GitHub Repository Secrets**.
- 📸 **Validasi & Bukti Layar:** Mengambil *screenshot* bukti keberhasilan/kegagalan presensi secara otomatis.
- 🔔 **Notifikasi Telegram (Opsional):** Mengirimkan laporan status presensi langsung ke aplikasi Telegram beserta foto bukti layar.

---

## 📅 Pemetaan Jadwal Perkuliahan (Kelas IF24C)

Sistem akan mengecek dan memproses mata kuliah sesuai dengan waktu perkuliahan aktif:

| Hari | Jam (WIB) | Kode Matkul | Mata Kuliah | Status |
| :--- | :---: | :---: | :--- | :---: |
| **Senin** | 11.00 - 12.40 | `IF1220029` | Interaksi Manusia dan Komputer | 🟢 Active |
| | 13.00 - 14.40 | `IF1220028` | Manajemen Proyek | 🟢 Active |
| **Selasa** | 13.00 - 14.40 | `IF1220026` | Etika Profesi Teknologi Informasi | 🟢 Active |
| **Kamis** | 11.00 - 12.40 | `IF1220042` | Sistem Mikroprosesor | 🟢 Active |
| | 13.00 - 14.40 | `IF1220027` | Sistem Terdistribusi | 🟢 Active |
| **Jumat** | 11.00 - 12.40 | `UBPIF0008` | Kewirausahaan | 🟢 Active |
| | 13.00 - 14.40 | `IF1220019` | Sistem Operasi | 🟢 Active |

---

## 🛠️ Panduan Instalasi & Konfigurasi

### 1. Fork / Clone Repository
Pastikan repositori ini diset ke mode **Private** untuk menjaga privasi.

### 2. Atur GitHub Secrets
Buka **Settings** $\rightarrow$ **Secrets and variables** $\rightarrow$ **Actions** pada repositori GitHub Anda, lalu tambahkan *secrets* berikut:

| Name | Description | Required |
| :--- | :--- | :---: |
| `UBP_USER` | Username / NIM E-Learning UBP | **Wajib** |
| `UBP_PASS` | Password E-Learning UBP | **Wajib** |
| `TELEGRAM_TOKEN` | Token Bot Telegram dari `@BotFather` | *Opsional* |
| `TELEGRAM_CHAT_ID` | Chat ID Telegram untuk menerima notifikasi | *Opsional* |

---

## 💻 Penggunaan Lokal (Pengujian)

Jika ingin menjalankan script di komputer lokal:

```bash
# 1. Clone repository
git clone [https://github.com/USERNAME/ubp-auto-attendance.git](https://github.com/USERNAME/ubp-auto-attendance.git)
cd ubp-auto-attendance

# 2. Buat & aktifkan virtual environment
python -m venv venv
source venv/bin/activate  # Untuk Linux/macOS
# venv\Scripts\activate   # Untuk Windows

# 3. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 4. Set Environment Variables & Jalankan
export UBP_USER="NIM_ANDA"
export UBP_PASS="PASSWORD_ANDA"
python absen_ubp.py
---
```
## 🛡️ Lisensi

Proyek ini dilindungi di bawah lisensi [MIT License](LICENSE).

---

<div align="center">
<sub>Dibuat untuk kemudahan otomatisasi presensi perkuliahan e-learning.</sub>
</div>
