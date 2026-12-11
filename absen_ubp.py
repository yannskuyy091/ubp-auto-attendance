import os
import sys
import datetime
import time
import requests
import pytz
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

USERNAME = os.getenv("UBP_USER")
PASSWORD = os.getenv("UBP_PASS")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

URL_LOGIN = "https://elearning.ubpkarawang.ac.id/login/index.php"

# Jadwal Matkul berdasarkan Hari (1=Senin, 2=Selasa, 4=Kamis, 5=Jumat)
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

def login_elearning(page, max_attempts=3):
    for attempt in range(1, max_attempts + 1):
        try:
            print(f"[LOG STEP] Login ke E-Learning UBP (Percobaan {attempt}/{max_attempts})...")
            page.goto(URL_LOGIN, timeout=60000, wait_until="domcontentloaded")
            page.wait_for_selector("#username", timeout=15000)

            page.fill("#username", USERNAME.strip())
            page.fill("#password", PASSWORD.strip())

            # Tunggu proses submit form dan redirect selesai
            with page.expect_navigation(timeout=30000, wait_until="domcontentloaded"):
                page.click("#loginbtn")

            # Cek apakah muncul pesan error spesifik dari Moodle
            if page.locator(".loginerrors").is_visible():
                pesan_moodle = page.locator(".loginerrors").inner_text().strip()
                page.screenshot(path="debug_login_error.png")
                send_telegram_msg(f"🔍 Debug Login Error:\n{pesan_moodle}", "debug_login_error.png")
                return False, f"Ditolak Moodle: {pesan_moodle}"

            if "login/index.php" in page.url:
                page.screenshot(path="debug_login_stuck.png")
                send_telegram_msg(f"🔍 Debug Stuck di Login URL: {page.url}", "debug_login_stuck.png")
                return False, "Tertahan di halaman login (kemungkinan CAPTCHA/WAF/SSO)."

            return True, "OK"
        except PlaywrightTimeoutError as e:
            print(f"⚠️ [WARN] Timeout saat login (percobaan {attempt}): {e}")
            if attempt < max_attempts:
                time.sleep(15)
        except Exception as e:
            return False, str(e)
    return False, "Server E-Learning UBP tidak merespons (Timeout berulang)."
    
def proses_absen_page(page, nama_matkul, target_url, tz):
    print(f"\n[LOG START] Mengecek Matkul: {nama_matkul}")
    screenshot_path = f"bukti_{nama_matkul.split()[0]}.png"
    try:
        page.goto(target_url, timeout=60000, wait_until="domcontentloaded")

        # 1. Cari tombol Submit attendance
        try:
            link_submit = page.wait_for_selector(
                "a:has-text('Submit attendance'), a:has-text('Ajukan kehadiran')",
                timeout=8000
            )
        except PlaywrightTimeoutError:
            print("[LOG INFO] Tombol submit belum muncul (sesi belum dibuka dosen / sudah absen).")
            return False

        # 2. Klik tombol submit dan pilih Hadir
        link_submit.click()
        page.wait_for_load_state("domcontentloaded", timeout=30000)

        try:
            radio_hadir = page.wait_for_selector(
                "label:has-text('Hadir'), input[value='Hadir'], label:has-text('Present')",
                timeout=8000
            )
            radio_hadir.click()
        except PlaywrightTimeoutError:
            print(f"⚠️ [WARNING] Opsi radio 'Hadir' tidak ditemukan pada {nama_matkul}.")
            return False

        try:
            btn_save = page.wait_for_selector(
                "button:has-text('Save changes'), input[value='Save changes'], button:has-text('Simpan perubahan')",
                timeout=8000
            )
            btn_save.click()
            page.wait_for_load_state("domcontentloaded", timeout=30000)
        except PlaywrightTimeoutError:
            print(f"⚠️ [WARNING] Tombol 'Save changes' tidak ditemukan pada {nama_matkul}.")
            return False

        # 3. Validasi ulang: tombol 'Submit attendance' harus sudah hilang setelah disimpan
        masih_ada_submit = page.locator(
            "a:has-text('Submit attendance'), a:has-text('Ajukan kehadiran')"
        ).count() > 0

        if not masih_ada_submit:
            waktu_aktual = datetime.datetime.now(tz).strftime('%d-%m-%Y %H:%M:%S')
            page.screenshot(path=screenshot_path)
            status_msg = (
                f"✅ [SUCCESS] ABSEN BERHASIL!\n"
                f"Matkul: {nama_matkul}\n"
                f"Waktu: {waktu_aktual} WIB"
            )
            print(status_msg)
            send_telegram_msg(status_msg, screenshot_path)
            return True

        print(f"⚠️ [WARNING] Gagal menyimpan status Hadir pada {nama_matkul}.")
        return False

    except Exception as e:
        print(f"❌ [ERROR] Kendala pada {nama_matkul}: {str(e)}")
        return False
    finally:
        if os.path.exists(screenshot_path):
            try:
                os.remove(screenshot_path)
            except OSError:
                pass

def main():
    if not USERNAME or not PASSWORD:
        print("[LOG ERROR] Secrets UBP_USER atau UBP_PASS belum diatur!")
        sys.exit(1)

    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.datetime.now(tz)
    day_str = str(now.isoweekday())

    list_matkul = JADWAL_MATKUL_HARI.get(day_str)
    if not list_matkul:
        print(f"[LOG INFO] Tidak ada jadwal kuliah hari ini ({now.strftime('%d-%m-%Y')}).")
        sys.exit(0)

    MAX_RETRIES = 4
    RETRY_DELAY = 180

    print(f"🚀 Memulai Sesi Otomatisasi Absen ({now.strftime('%d-%m-%Y %H:%M:%S')} WIB)")
    matkul_pending = list(list_matkul)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        # Blokir resource berat (gambar, media, font) untuk mempercepat load
        context.route(
            "**/*",
            lambda route: route.abort()
            if route.request.resource_type in ["image", "media", "font"]
            else route.continue_()
        )
        page = context.new_page()

        try:
            sukses_login, pesan_login = login_elearning(page)
            if not sukses_login:
                err_msg = f"❌ [ERROR] Login E-Learning UBP Gagal! Detail: {pesan_login}"
                print(err_msg)
                send_telegram_msg(err_msg)
                sys.exit(1)

            print("[LOG SUCCESS] Login Berhasil.")

            for attempt in range(1, MAX_RETRIES + 1):
                print(f"\n================ Percobaan ke-{attempt}/{MAX_RETRIES} ================")
                masih_belum_berhasil = []

                for nama_matkul, target_url in matkul_pending:
                    sukses = proses_absen_page(page, nama_matkul, target_url, tz)
                    if not sukses:
                        masih_belum_berhasil.append((nama_matkul, target_url))

                matkul_pending = masih_belum_berhasil

                if not matkul_pending:
                    print("\n🎉 Semua matkul hari ini sudah beres!")
                    break
                elif attempt < MAX_RETRIES:
                    print(f"\n⏳ Masih menunggu {len(matkul_pending)} matkul. Cek ulang dalam {RETRY_DELAY // 60} menit...")
                    time.sleep(RETRY_DELAY)

            if matkul_pending:
                daftar_gagal = "\n".join([f"- {m[0]}" for m in matkul_pending])
                warn_msg = (
                    f"⚠️ [INFO] Sesi pengecekan selesai, tapi matkul berikut belum berhasil diabsen "
                    f"(kemungkinan sesi belum dibuka dosen atau sudah terabsen sebelumnya):\n{daftar_gagal}"
                )
                print(f"\n{warn_msg}")
                send_telegram_msg(warn_msg)

        finally:
            browser.close()

if __name__ == "__main__":
    main()
