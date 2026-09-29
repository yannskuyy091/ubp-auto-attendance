import os
import sys
import datetime
import time
import requests
import pytz
from playwright.sync_api import sync_playwright

USERNAME = os.getenv("UBP_USER")
PASSWORD = os.getenv("UBP_PASS")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

URL_LOGIN = "https://elearning.ubpkarawang.ac.id/login/index.php"

# Jadwal Matkul berdasarkan Hari (1=Senin, 2=Selasa, dst.)
# Karena batas waktu absen sampai jam 23:00 WIB, pencocokan jadwal hanya berdasarkan HARI
JADWAL_MATKUL_HARI = {
    "1": [
        ("IF1220029 - Interaksi Manusia dan Komputer", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=620"),
        ("IF1220028 - Manajemen Proyek", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=619")
    ],
    "2": [
        ("IF1220026 - Etika Profesi TI", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=990")
    ],
    "4": [
        ("IF1220042 - Sistem Mikroprosesor", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=1295"),
        ("IF1220027 - Sistem Terdistribusi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=1315")
    ],
    "5": [
        ("UBPIF0008 - Kewirausahaan", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=1368"),
        ("IF1220019 - Sistem Operasi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=1330")
    ]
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

def proses_absen_single(nama_matkul, target_url, now):
    """
    Menjalankan proses login & absen untuk 1 matkul.
    Kembalikan True jika sukses / sudah absen, False jika gagal.
    """
    print(f"\n[LOG START] Memproses Absen: {nama_matkul}")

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
                print("[LOG ERROR] Login Gagal! Credentials UBP_USER / UBP_PASS salah.")
                return False
            
            print("[LOG SUCCESS] Login Berhasil.")

            print(f"[LOG STEP] Navigasi ke modul kehadiran: {nama_matkul}")
            page.goto(target_url, timeout=60000)
            page.wait_for_load_state("networkidle")

            # Klik tombol submit jika tersedia
            link_submit = page.locator("a:has-text('Submit attendance'), a:has-text('Update attendance'), a:has-text('Ajukan kehadiran')").first
            if link_submit.is_visible():
                link_submit.click()
                page.wait_for_load_state("networkidle")

            # Pilih radio button Hadir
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
                return True
            else:
                status_msg = f"⚠️ [WARNING] Belum berhasil Hadir/Sesi Belum Diberikan.\nMatkul: {nama_matkul}"
                print(status_msg)
                return False

        except Exception as e:
            error_msg = f"❌ [ERROR] Detail Error pada {nama_matkul}: {str(e)}"
            print(error_msg)
            return False

        finally:
            browser.close()

def main():
    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.datetime.now(tz)
    day_str = str(now.isoweekday())

    list_matkul = JADWAL_MATKUL_HARI.get(day_str)
    
    if not list_matkul:
        msg = f"[LOG INFO] Waktu: {now.strftime('%Y-%m-%d %H:%M:%S')} WIB\nTidak ada jadwal matkul aktif untuk hari ini."
        print(msg)
        sys.exit(0)

    MAX_RETRIES = 10        # Maksimal percobaan per sesi run (misal 10 kali)
    RETRY_DELAY = 180       # Jeda antar percobaan dalam detik (180 detik = 3 menit)

    print(f"🚀 Memulai Sesi Otomatisasi Absen ({now.strftime('%d-%m-%Y %H:%M:%S')} WIB)")

    for attempt in range(1, MAX_RETRIES + 1):
        print(f"\n================ Percobaan ke-{attempt}/{MAX_RETRIES} ================")
        
        semua_sukses = True
        for nama_matkul, target_url in list_matkul:
            sukses = proses_absen_single(nama_matkul, target_url, now)
            if not sukses:
                semua_sukses = False

        if semua_sukses:
            print("\n🎉 Semua matkul hari ini berhasil diabsen!")
            break
        else:
            if attempt < MAX_RETRIES:
                print(f"\n⏳ Ada matkul yang belum berhasil/belum masuk jamnya. Menunggu {RETRY_DELAY // 60} menit sebelum mencoba lagi...")
                time.sleep(RETRY_DELAY)
            else:
                print(f"\n❌ Sesi runner selesai setelah {MAX_RETRIES} kali percobaan.")

if __name__ == "__main__":
    main()
