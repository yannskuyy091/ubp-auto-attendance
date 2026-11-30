import os
import sys
import re
import requests
import telebot

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GITHUB_TOKEN = os.getenv("GITHUB_PAT")
ALLOWED_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GITHUB_REPO = os.getenv("GITHUB_REPO", "yannskuyy091/ubp-auto-attendance")

if not TELEGRAM_TOKEN or not GITHUB_TOKEN:
    print("[ERROR] TELEGRAM_TOKEN atau GITHUB_PAT belum diatur di environment!")
    sys.exit(1)

bot = telebot.TeleBot(TELEGRAM_TOKEN)


def trigger_github_action(event_type, client_payload=None):
    url = f"https://api.github.com/repos/{GITHUB_REPO}/dispatches"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}"
    }
    payload = {
        "event_type": event_type,
        "client_payload": client_payload or {}
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code == 204:
            return True, "OK"
        return False, f"HTTP {response.status_code}: {response.text}"
    except requests.RequestException as e:
        return False, str(e)


def is_authorized(message):
    if ALLOWED_CHAT_ID and str(message.chat.id) != str(ALLOWED_CHAT_ID):
        bot.reply_to(message, "⛔ Akses ditolak. Kamu tidak memiliki izin menggunakan bot ini.")
        return False
    return True


@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    teks = (
        "🤖 *Bot Auto-Attendance UBP*\n\n"
        "Perintah yang tersedia:\n"
        "• `/absen` — Picu absensi Moodle (BOC) manual\n"
        "• `/kurobe <link>` — Absen SIKUROBE dengan mock GPS kampus"
    )
    bot.reply_to(message, teks, parse_mode="Markdown")


@bot.message_handler(commands=['absen'])
def handle_absen(message):
    if not is_authorized(message):
        return

    bot.reply_to(message, "⏳ Meminta GitHub Actions untuk menjalankan absensi Moodle...")
    sukses, info = trigger_github_action("trigger-absensi")

    if sukses:
        bot.send_message(message.chat.id, "🚀 *Workflow Moodle Dipicu!* Tunggu bukti screenshot masuk.", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, f"❌ *Gagal memicu Workflow.*\nDetail: `{info}`", parse_mode="Markdown")


@bot.message_handler(commands=['kurobe'])
def handle_kurobe(message):
    if not is_authorized(message):
        return

    # Cari URL kurobe di dalam pesan (bisa diketik langsung atau di-forward bersama teks lain)
    match = re.search(r"https://kurobe\.ubpkarawang\.ac\.id/presensi/[^\s]+", message.text)
    if not match:
        bot.reply_to(
            message,
            "⚠️ Link SIKUROBE tidak ditemukan!\nContoh penggunaan:\n`/kurobe https://kurobe.ubpkarawang.ac.id/presensi/scan/xxxx`",
            parse_mode="Markdown"
        )
        return

    target_url = match.group(0)
    bot.reply_to(message, "📍 Memicu GitHub Actions untuk absen SIKUROBE (Mock GPS Kampus)...")
    sukses, info = trigger_github_action("trigger-kurobe", {"kurobe_url": target_url})

    if sukses:
        bot.send_message(message.chat.id, "🚀 *Workflow SIKUROBE Dipicu!* Tunggu bukti screenshot masuk.", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, f"❌ *Gagal memicu Workflow.*\nDetail: `{info}`", parse_mode="Markdown")


if __name__ == "__main__":
    print("Bot Telegram pemicu absensi berjalan...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
