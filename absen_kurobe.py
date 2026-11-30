import os
import sys
import datetime
import requests
import pytz
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

NIM = os.getenv("UBP_USER")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
KUROBE_URL = os.getenv("KUROBE_URL")

# Koordinat GPS Kampus UBP Karawang (Telukjambe Timur, Karawang)
UBP_LATITUDE = -6.323520
UBP_LONGITUDE = 107.301350


def send_telegram_msg(message, image_path=None):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        if image_path and os.path.exists(image_path):
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
            with open(image_path, "rb") as photo:
                requests.post(
                    url,
                    data={"chat_id": TELEGRAM_CHAT_ID, "caption": message},
                    files={"photo": photo},
                    timeout=15
                )
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            requests.post(
                url,
                data={"chat_id": TELEGRAM_CHAT_ID, "text": message},
                timeout=10
            )
    except Exception as e:
        print(f"[LOG ERROR] Telegram failed: {e}")


def main():
    if not NIM:
        print("[LOG ERROR] Secret UBP_USER (NIM) belum diatur!")
        sys.exit(1)

    if not KUROBE_URL or not KUROBE_URL.startswith("https://kurobe.ubpkarawang.ac.id/presensi/"):
        err_msg = "❌ [KUROBE ERROR] Link presensi tidak valid atau kosong!"
        print(err_msg)
        send_telegram_msg(err_msg)
        sys.exit(1)

    tz = pytz.timezone('Asia/Jakarta')
    screenshot_path = "bukti_kurobe.png"

    with sync_playwright() as p:
        # Gunakan viewport mobile agar tampilan tombol lebih presisi
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 412, "height": 915},
            user_agent="Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
            geolocation={"latitude": UBP_LATITUDE, "longitude": UBP_LONGITUDE, "accuracy": 15},
            permissions=["geolocation"]
        )
        page = context.new_page()

        try:
            print(f"[LOG STEP] Membuka halaman Kurobe: {KUROBE_URL}")
            page.goto(KUROBE_URL, timeout=60000)
            page.wait_for_load_state("networkidle")

            # Ambil judul mata kuliah dari halaman jika tersedia
            try:
                judul_matkul = page.locator("h1, h2, h3").first.inner_text().strip()
            except Exception:
                judul_matkul = "Mata Kuliah SIKUROBE"

            # 1. Isi input NIM
            input_nim = page.wait_for_selector("input[type='text'], input[type='number'], input[placeholder*='244']", timeout=10000)
            input_nim.fill(NIM)

            # 2. Klik tombol 'Periksa & Verifikasi NIM'
            btn_verifikasi = page.wait_for_selector("button:has-text('Periksa & Verifikasi NIM'), button:has-text('Verifikasi')", timeout=10000)
            btn_verifikasi.click()
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)  # Beri jeda agar proses GPS & AJAX selesai

            # 3. Cek jika muncul tombol konfirmasi hadir tahap kedua setelah verifikasi NIM
            try:
                btn_konfirmasi = page.wait_for_selector(
                    "button:has-text('Konfirmasi'), button:has-text('Hadir'), button:has-text('Simpan'), button:has-text('Submit')",
                    timeout=5000
                )
                btn_konfirmasi.click()
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(2000)
            except PlaywrightTimeoutError:
                # Tidak ada tombol kedua (berarti langsung tercatat saat tombol pertama diklik)
                pass

            # 4. Ambil screenshot hasil akhir dan kirim ke Telegram
            waktu_aktual = datetime.datetime.now(tz).strftime('%d-%m-%Y %H:%M:%S')
            page.screenshot(path=screenshot_path, full_page=True)

            msg = (
                f"📍 [SIKUROBE] Proses Presensi Selesai!\n"
                f"Info: {judul_matkul}\n"
                f"NIM: {NIM}\n"
                f"Waktu: {waktu_aktual} WIB\n"
                f"(Cek screenshot di bawah untuk memastikan status berhasil)"
            )
            print(msg)
            send_telegram_msg(msg, screenshot_path)

        except Exception as e:
            page.screenshot(path=screenshot_path)
            err_msg = f"❌ [KUROBE ERROR] Gagal memproses presensi:\n`{str(e)}`"
            print(err_msg)
            send_telegram_msg(err_msg, screenshot_path)
            sys.exit(1)
        finally:
            browser.close()
            if os.path.exists(screenshot_path):
                try:
                    os.remove(screenshot_path)
                except OSError:
                    pass


if __name__ == "__main__":
    main()
