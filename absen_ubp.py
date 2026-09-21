import os
import sys
import datetime
import requests
import pytz
from playwright.sync_api import sync_playwright

USERNAME = os.getenv("UBP_USER")
PASSWORD = os.getenv("UBP_PASS")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

URL_LOGIN = "https://elearning.ubpkarawang.ac.id/login/index.php"

# Ganti XXXX dengan ID modul kehadiran asli dari e-learning
JADWAL_MATKUL = {
    ("1", "11"): ("IF1220029 - Interaksi Manusia dan Komputer", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX1"),
    ("1", "13"): ("IF1220028 - Manajemen Proyek", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX2"),
    ("2", "13"): ("IF1220026 - Etika Profesi TI", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX3"),
    ("4", "11"): ("IF1220042 - Sistem Mikroprosesor", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX4"),
    ("4", "13"): ("IF1220027 - Sistem Terdistribusi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX5"),
    ("5", "11"): ("UBPIF0008 - Kewirausahaan", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX6"),
    ("5", "13"): ("IF1220019 - Sistem Operasi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX7")
}

def send_telegram_msg(message, image_path=None):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        if image_path and os.path.exists(image_path):
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
            with open(image_path, "rb") as photo:
                requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "caption": message}, files={"photo": photo})
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            requests.post(url, data={"chat_id": TELEGRAM_CHAT_ID, "text": message})
    except Exception as e:
        print(f"[LOG ERROR] Telegram failed: {e}")

def run_absen():
    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.datetime.now(tz)
    day_str = str(now.isoweekday())
    hour_str = str(now.hour)

    jadwal = JADWAL_MATKUL.get((day_str, hour_str))
    
    if not jadwal or "XXXX" in jadwal[1]:
        msg = f"[LOG INFO] Waktu: {now.strftime('%Y-%m-%d %H:%M:%S')} WIB\nTidak ada jadwal matkul aktif / URL belum diset untuk jam ini."
        print(msg)
        sys.exit(0)

    nama_matkul, target_url = jadwal
    print(f"[LOG START] Memproses Absen: {nama_matkul}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        try:
            print("[LOG STEP] Membuka halaman login...")
            page.goto(URL_LOGIN, timeout=60000)
            page.fill("#username", USERNAME)
            page.fill("#password", PASSWORD)
            page.click("#loginbtn")
            page.wait_for_load_state("networkidle")

            if page.locator(".loginerrors").is_visible():
                print("[LOG ERROR] Login Gagal! Secrets UBP_USER / UBP_PASS salah.")
                sys.exit(1)
            
            print("[LOG SUCCESS] Login Berhasil.")

            print(f"[LOG STEP] Navigasi ke modul kehadiran: {nama_matkul}")
            page.goto(target_url, timeout=60000)
            page.wait_for_load_state("networkidle")

            link_submit = page.locator("a:has-text('Submit attendance'), a:has-text('Update attendance')").first
            if link_submit.is_visible():
                link_submit.click()
                page.wait_for_load_state("networkidle")

            radio_hadir = page.locator("label:has-text('Hadir'), input[value='Hadir']").first
            if radio_hadir.is_visible():
                radio_hadir.click()
                page.click("button:has-text('Save changes'), input[value='Save changes']")
                page.wait_for_load_state("networkidle")

            page_content = page.content()
            screenshot_path = "bukti_absen.png"
            page.screenshot(path=screenshot_path)

            if "Your attendance has been marked as: Hadir" in page_content or "Hadir" in page_content:
                status_msg = f"✅ [SUCCESS] ABSEN BERHASIL!\nMatkul: {nama_matkul}\nWaktu: {now.strftime('%d-%m-%Y %H:%M:%S')} WIB"
                print(status_msg)
                send_telegram_msg(status_msg, screenshot_path)
            else:
                status_msg = f"⚠️ [WARNING] Status 'Hadir' tidak divalidasi.\nMatkul: {nama_matkul}"
                print(status_msg)
                send_telegram_msg(status_msg, screenshot_path)

        except Exception as e:
            error_msg = f"❌ [ERROR] Detail Error: {str(e)}"
            print(error_msg)
            screenshot_error = "error_absen.png"
            page.screenshot(path=screenshot_error)
            send_telegram_msg(error_msg, screenshot_error)
            sys.exit(1)

        finally:
            browser.close()

if __name__ == "__main__":
    run_absen()
