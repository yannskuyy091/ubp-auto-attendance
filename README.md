<div align="center">

# 🤖 UBP Auto-Attendance Bot

**Sistem Otomatisasi Presensi E-Learning (BOC Moodle) & SIKUROBE Universitas Buana Perjuangan Karawang**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automated-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Telegram Bot](https://img.shields.io/badge/Telegram-ChatOps-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge)](LICENSE)

[Tentang Proyek](#-tentang-proyek) • [Arsitektur](#-arsitektur--alur-kerja) • [Fitur Utama](#-fitur-utama) • [Jadwal Kuliah](#-jadwal-perkuliahan-kelas-if24c) • [Instalasi](#-instalasi--konfigurasi) • [Penggunaan](#-panduan-penggunaan)

</div>

---

## 📌 Tentang Proyek

**UBP Auto-Attendance** adalah solusi otomasi *serverless* berbasis Python dan Playwright untuk menangani pencatatan kehadiran perkuliahan di **Universitas Buana Perjuangan (UBP) Karawang** pada dua platform utama:

1. **Buana Online Course (BOC / Moodle):** Presensi otomatis berbasis jadwal mingguan (*cron*) dengan mekanisme percobaan ulang cerdas (*smart retry*) dan validasi DOM.
2. **SIKUROBE (`kurobe.ubpkarawang.ac.id`):** Presensi berbasis tautan QR sesi perkuliahan dengan injeksi koordinat lokasi (*GPS Geolocation Spoofing*) tepat di area kampus UBP Karawang.

Seluruh proses berjalan di cloud melalui **GitHub Actions** dan terintegrasi penuh dengan **Bot Telegram** untuk kendali jarak jauh serta pelaporan bukti tangkapan layar (*screenshot*) secara *real-time*.

---

## ⚙️ Arsitektur & Alur Kerja

```text
┌─────────────────────┐      Cron Schedule (Sen, Sel, Kam, Jum)      ┌──────────────────────────┐
│   GitHub Actions    │ ───────────────────────────────────────────► │      absen_ubp.py        │
│  (Cloud Runner)     │                                              │  (BOC Moodle Automation) │
└──────────▲──────────┘                                              └────────────┬─────────────┘
           │                                                                      │
           │ repository_dispatch                                                  ▼
           │ (/absen atau /kurobe <url>)                             ┌──────────────────────────┐
┌──────────┴──────────┐      Trigger & Payload URL                   │   Playwright Chromium    │
│    bot_tele.py      │ ───────────────────────────────────────────► │  (Headless + Mock GPS)   │
│  (Telegram ChatOps) │                                              └────────────┬─────────────┘
└──────────▲──────────┘                                                           │
           │                                                                      ▼
           │ Bukti Screenshot & Status Log                           ┌──────────────────────────┐
           └─────────────────────────────────────────────────────────│  Telegram Notification   │
                                                                     └──────────────────────────┘
