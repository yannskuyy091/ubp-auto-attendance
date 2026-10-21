import os
import requests
import telebot

# Konfigurasi Environment / Variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GITHUB_TOKEN = os.getenv("GITHUB_PAT")  # Personal Access Token dari Step 1
GITHUB_REPO = "USERNAME_GITHUB/NAMA_REPO"  # Contoh: "pratama/absen-ubp"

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
    
    response = requests.post(url, headers=headers, json=payload, timeout=10)
    # GitHub API membalas HTTP status 204 No Content jika sukses
    return response.status_code == 204

@bot.message_handler(commands=['absen'])
def handle_absen(message):
    bot.reply_to(message, "⏳ Meminta GitHub Actions untuk menjalankan skrip absensi...")
    
    if trigger_github_action():
        bot.send_message(message.chat.id, "🚀 *Workflow Berhasil Dipicu!*\nCek notifikasi berikutnya untuk bukti screenshot.", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "❌ *Gagal memicu Workflow.*\nPastikan GITHUB_PAT dan nama REPO sudah benar.", parse_mode="Markdown")

if __name__ == "__main__":
    print("Bot Telegram pemicu absensi berjalan...")
    bot.infinity_polling()
  
