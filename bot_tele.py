import os
import sys
import requests
import telebot

# Konfigurasi Environment / Variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GITHUB_TOKEN = os.getenv("GITHUB_PAT")
ALLOWED_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
GITHUB_REPO = os.getenv("GITHUB_REPO", "yannskuyy091/ubp-auto-attendance")

if not TELEGRAM_TOKEN or not GITHUB_TOKEN:
    print("[ERROR] TELEGRAM_TOKEN atau GITHUB_PAT belum diatur di environment!")
    sys.exit(1)

bot = telebot.TeleBot(TELEGRAM_TOKEN)


def trigger_github_action():
    url = f"https://api.github.com/repos/{GITHUB_REPO}/dispatches"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}"
    }
    payload = {
        "event_type": "trigger-absensi"
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code == 204:
            return True, "OK"
        return False, f"HTTP {response.status_code}: {response.text}"
    except requests.RequestException as e:
        return False, str(e)


@bot.message_handler(commands=['start', 'help'])
def handle_start(message):
    bot.reply_to(
        message,
        "🤖 *Bot Auto-Attendance UBP*\nGunakan perintah /absen untuk memicu absensi manual sekarang.",
        parse_mode="Markdown"
    )


@bot.message_handler(commands=['absen'])
def handle_absen(message):
    # Validasi agar hanya pemilik akun (TELEGRAM_CHAT_ID) yang bisa memicu workflow
    if ALLOWED_CHAT_ID and str(message.chat.id) != str(ALLOWED_CHAT_ID):
        bot.reply_to(message, "⛔ Akses ditolak. Kamu tidak memiliki izin menggunakan bot ini.")
        return

    bot.reply_to(message, "⏳ Meminta GitHub Actions untuk menjalankan skrip absensi...")
    sukses, info = trigger_github_action()

    if sukses:
        bot.send_message(
            message.chat.id,
            "🚀 *Workflow Berhasil Dipicu!*\nCek notifikasi berikutnya untuk bukti screenshot.",
            parse_mode="Markdown"
        )
    else:
        bot.send_message(
            message.chat.id,
            f"❌ *Gagal memicu Workflow.*\nDetail: `{info}`",
            parse_mode="Markdown"
        )


if __name__ == "__main__":
    print("Bot Telegram pemicu absensi berjalan...")
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
