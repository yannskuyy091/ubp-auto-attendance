<div align="center">

# 🤖 UBP Auto-Attendance Bot

**Automated E-Learning (BOC Moodle) & SIKUROBE Attendance System for Universitas Buana Perjuangan Karawang**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/python/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automated-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Telegram Bot](https://img.shields.io/badge/Telegram-ChatOps-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge)](LICENSE)

[About](#-about-the-project) • [Architecture](#-architecture--workflow) • [Features](#-key-features) • [Schedule](#-course-schedule-if24c) • [Setup](#-installation--configuration) • [Usage](#-usage-guide)

</div>

---

## 📌 About the Project

**UBP Auto-Attendance** is a unified, serverless automation solution built with Python and Playwright to streamline class attendance tracking at **Universitas Buana Perjuangan (UBP) Karawang** across two core platforms within a single execution engine:

1. **Buana Online Course (BOC / Moodle):** Scheduled weekly attendance automation (`cron`) featuring smart retry loops and DOM submission verification.
2. **SIKUROBE (`kurobe.ubpkarawang.ac.id`):** QR-session link attendance powered by browser geolocation injection (**GPS Spoofing**) pinned directly to the UBP Karawang campus area.

All workflows execute seamlessly in the cloud via **GitHub Actions** and integrate with a **Telegram Bot** for remote triggers and real-time screenshot verification.

---

## ⚙️ Architecture & Workflow

    ┌─────────────────────┐      Cron Schedule (Mon, Tue, Thu, Fri)      ┌──────────────────────────┐
    │   GitHub Actions    │ ───────────────────────────────────────────► │      absen_ubp.py        │
    │   (Cloud Runner)    │                                              │  (Unified Moodle/Kurobe) │
    └──────────▲──────────┘                                              └────────────┬─────────────┘
               │                                                                      │
               │ repository_dispatch                                                  ▼
               │ (/absen or /kurobe <url>)                               ┌──────────────────────────┐
    ┌──────────┴──────────┐      Trigger & Payload URL                   │   Playwright Chromium    │
    │    bot_tele.py      │ ───────────────────────────────────────────► │  (Headless + Mock GPS)   │
    │  (Telegram ChatOps) │                                              └────────────┬─────────────┘
    └──────────▲──────────┘                                                           │
               │                                                                      ▼
               │ Screenshot Proof & Status Logs                          ┌──────────────────────────┐
               └─────────────────────────────────────────────────────────│  Telegram Notification   │
                                                                         └──────────────────────────┘

---

## ✨ Key Features

* **Unified Dual-Platform Engine:** Automatically switches between **BOC Moodle** mode and **SIKUROBE** mode inside a single script (`absen_ubp.py`) based on whether a `KUROBE_URL` payload is provided.
* **Geolocation Spoofing (SIKUROBE):** Injects campus GPS coordinates (`-6.3235, 107.3013`) into the browser context to satisfy on-campus proximity validation.
* **Smart Retry & Session Reuse:** Authenticates once per workflow run for speed and automatically retries if a lecturer has not yet opened the attendance window.
* **Concurrency Protection:** Prevents overlapping workflow runs when GitHub Actions runner queues experience delays.
* **ChatOps & Access Control:** Remote Telegram command triggers protected by `TELEGRAM_CHAT_ID` verification to block unauthorized users.
* **Automated Visual Proof:** Captures full-page confirmation screenshots, delivers them to Telegram, and automatically cleans up temporary files.

---

## 📂 Directory Structure

    ubp-auto-attendance/
    ├── .github/
    │   └── workflows/
    │       └── autobot.yml      # Cron schedule & repository_dispatch workflow configuration
    ├── absen_ubp.py             # Unified automation engine (BOC Moodle & SIKUROBE + Mock GPS)
    ├── bot_tele.py              # Telegram Bot listener for manual triggers (/absen & /kurobe)
    ├── requirements.txt         # Python package dependencies
    ├── LICENSE                  # GNU General Public License v3.0
    └── README.md                # Project documentation

---

## 📅 Course Schedule (IF24C)

Active weekly schedule for automated **BOC Moodle** checks (Timezone: `Asia/Jakarta` / WIB):

| Day | Time (WIB) | Course Code | Course Name | Status |
| :--- | :---: | :---: | :--- | :---: |
| **Monday** | `11:00 - 12:40` | `IF1220029` | Human-Computer Interaction | 🟢 Active |
| **Monday** | `13:00 - 14:40` | `IF1220028` | Project Management | 🟢 Active |
| **Tuesday** | `13:00 - 14:40` | `IF1220026` | IT Professional Ethics | 🟢 Active |
| **Thursday** | `11:00 - 12:40` | `IF1220042` | Microprocessor Systems | 🟢 Active |
| **Thursday** | `13:00 - 14:40` | `IF1220027` | Distributed Systems | 🟢 Active |
| **Friday** | `11:00 - 12:40` | `UBPIF0008` | Entrepreneurship | 🟢 Active |
| **Friday** | `13:00 - 14:40` | `IF1220019` | Operating Systems | 🟢 Active |

---

## 🛠️ Installation & Configuration

### 1. Repository Privacy
Ensure your repository visibility is set to **Private** to protect your student credentials and class schedule.

### 2. Configure GitHub Secrets
Navigate to **Settings → Secrets and variables → Actions** and add the following secrets:

| Secret Name | Description | Required |
| :--- | :--- | :---: |
| `UBP_USER` | Student ID / NIM (used for BOC login & SIKUROBE verification) | **Yes** |
| `UBP_PASS` | E-Learning BOC UBP account password | **Yes** |
| `TELEGRAM_TOKEN` | Telegram Bot API token obtained from [@BotFather](https://t.me/BotFather) | Optional |
| `TELEGRAM_CHAT_ID` | Owner's Telegram Chat ID for notifications & command authorization | Optional |

---

## 🚀 Usage Guide

### A. Via Telegram Bot (`bot_tele.py`)
Run `bot_tele.py` with the `GITHUB_PAT` environment variable (a GitHub Personal Access Token with `repo` and `workflow` scopes), then send any of the following commands:

| Command | Description | Example |
| :--- | :--- | :--- |
| `/absen` | Manually triggers a BOC Moodle attendance check | `/absen` |
| `/kurobe <url>` | Processes a SIKUROBE check-in using simulated campus GPS | `/kurobe [https://kurobe.ubpkarawang.ac.id/presensi/scan/](https://kurobe.ubpkarawang.ac.id/presensi/scan/)...` |

### B. Local Testing & Debugging
To run or debug the unified script directly on your local machine:

    # 1. Clone the repository
    git clone [https://github.com/yannskuyy091/ubp-auto-attendance.git](https://github.com/yannskuyy091/ubp-auto-attendance.git)
    cd ubp-auto-attendance

    # 2. Create and activate a virtual environment
    python -m venv venv
    source venv/bin/activate        # Linux / macOS
    # venv\Scripts\activate         # Windows

    # 3. Install dependencies and Chromium
    pip install -r requirements.txt
    playwright install chromium

    # 4. Set temporary environment variables
    export UBP_USER="YOUR_NIM"
    export UBP_PASS="YOUR_PASSWORD"

    # 5. Run in BOC Moodle mode (default)
    python absen_ubp.py

    # Or run in SIKUROBE mode by passing KUROBE_URL
    export KUROBE_URL="[https://kurobe.ubpkarawang.ac.id/presensi/scan/SESSION_TOKEN](https://kurobe.ubpkarawang.ac.id/presensi/scan/SESSION_TOKEN)"
    python absen_ubp.py

---

## ⚠️ Disclaimer

This project is developed strictly for educational purposes in software automation and personal productivity. Users are solely responsible for ensuring their usage complies with the academic policies of Universitas Buana Perjuangan Karawang.

## 🛡️ License

Distributed under the **GNU General Public License v3.0**. See [LICENSE](LICENSE) for more details.
