import os
import datetime
import requests
import pytz
from playwright.sync_api import sync_playwright

# Credentials & Secrets (diambil dari GitHub Secrets / Environment Variables)
USERNAME = os.getenv("UBP_USER")
PASSWORD = os.getenv("UBP_PASS")

# Optional: Integrasi Notifikasi Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

URL_LOGIN = "https://elearning.ubpkarawang.ac.id/login/index.php"

# Map Link Kehadiran berdasarkan Hari & Jam Kuliah (Sesuai Jadwal IF24C)[span_2](start_span)[span_2](end_span)
# Format key: (ISO_DAY, JAM_WIB) -> 1=Senin, 2=Selasa, 4=Kamis, 5=Jumat[span_3](start_span)[span_3](end_span)
# Silakan ganti URL '...view.php?id=XXXXX' dengan URL modul kehadiran masing-masing di e-learning
JADWAL_MATKUL = {
    # Hari Senin (1)[span_4](start_span)[span_4](end_span)
    ("1", "11"): ("IF1220029 - Interaksi Manusia dan Komputer", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX1"),[span_5](start_span)[span_5](end_span)
    ("1", "13"): ("IF1220028 - Manajemen Proyek", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX2"),[span_6](start_span)[span_6](end_span)

    # Hari Selasa (2)[span_7](start_span)[span_7](end_span)
    ("2", "13"): ("IF1220026 - Etika Profesi TI", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX3"),[span_8](start_span)[span_8](end_span)

    # Hari Kamis (4)[span_9](start_span)[span_9](end_span)
    ("4", "11"): ("IF1220042 - Sistem Mikroprosesor", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX4"),[span_10](start_span)[span_10](end_span)
    ("4", "13"): ("IF1220027 - Sistem Terdistribusi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX5"),[span_11](start_span)[span_11](end_span)

    # Hari Jumat (5)[span_12](start_span)[span_12](end_span)
    ("5", "11"): ("UBPIF0008 - Kewirausahaan", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX6"),[span_13](start_span)[span_13](end_span)
    ("5", "13"): ("IF1220019 - Sistem Operasi", "https://elearning.ubpkarawang.ac.id/mod/attendance/view.php?id=XXXX7"),[span_14](start_span)[span_14](end_span)
}

def send_telegram_msg(message, image_path=None):
    """Fungsi untuk mengirimkan log status & foto bukti absen ke Telegram"""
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
        print(f"[LOG ERROR] Gagal mengirim notifikasi Telegram: {e}")

def run_absen():
    tz = pytz.timezone('Asia/Jakarta')
    now = datetime.datetime.now(tz)
    day_str = str(now.isoweekday())
    hour_str = str(now.hour)

    jadwal = JADWAL_MATKUL.get((day_str, hour_str))
    
    if not jadwal or "XXXX" in jadwal[1]:
        msg = f"[LOG INFO] Waktu: {now.strftime('%Y-%m-%d %H:%M:%S')} WIB\nTidak ada jadwal matkul aktif / URL belum diset untuk jam ini."
        print(msg)
        return

    nama_matkul, target_url = jadwal
    print(f"[LOG START] Memproses Absen: {nama_matkul}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        try:
            # 1. Login Ke E-Learning
            print("[LOG STEP] Membuka halaman login...")
            page.goto(URL_LOGIN, timeout=60000)
            page.fill("#username", USERNAME)
            page.fill("#password", PASSWORD)
            page.click("#loginbtn")
            page.wait_for_load_state("networkidle")

            # Validasi Login
            if page.locator(".loginerrors").is_visible():
                raise Exception("Login Gagal! Silakan periksa kembali Username atau Password.")
            print("[LOG SUCCESS] Login Berhasil.")

            # 2. Buka Halaman Kehadiran Matkul
            print(f"[LOG STEP] Navigasi ke halaman modul kehadiran: {nama_matkul}")
            page.goto(target_url, timeout=60000)
            page.wait_for_load_state("networkidle")

            # 3. Eksekusi Pengisian Absen
            # Cek jika ada tombol 'Submit attendance' atau 'Update attendance[span_15](start_span)'[span_15](end_span)
            link_submit = page.locator("a:has-text('Submit attendance'), a:has-text('Update attendance')").first[span_16](start_span)[span_16](end_span)
            if link_submit.is_visible():
                print("[LOG STEP] Mengklik tombol Submit/Update attendance...")[span_17](start_span)[span_17](end_span)
                link_submit.click()
                page.wait_for_load_state("networkidle")

            # Pilih Radio Button 'Hadir'
            radio_hadir = page.locator("label:has-text('Hadir'), input[value='Hadir']").first
            if radio_hadir.is_visible():
                print("[LOG STEP] Memilih opsi 'Hadir'...")
                radio_hadir.click()
                
                print("[LOG STEP] Mengklik 'Save changes'...")
                page.click("button:has-text('Save changes'), input[value='Save changes']")[span_18](start_span)[span_18](end_span)
                page.wait_for_load_state("networkidle")

            # 4. Validasi Log Hasil & Simpan Bukti ScreenShot[span_19](start_span)[span_19](end_span)
            page_content = page.content()
            screenshot_path = "bukti_absen.png"
            page.screenshot(path=screenshot_path)

            # Cek kata kunci status sukses[span_20](start_span)[span_20](end_span)
            if "Your attendance has been marked as: Hadir" in page_content or "Hadir" in page_content:[span_21](start_span)[span_21](end_span)
                status_msg = f"✅ [SUCCESS] ABSEN BERHASIL!\nMatkul: {nama_matkul}\nWaktu: {now.strftime('%d-%m-%Y %H:%M:%S')} WIB"
                print(status_msg)
                send_telegram_msg(status_msg, screenshot_path)
            else:
                status_msg = f"⚠️ [WARNING] Status 'Hadir' tidak dapat divalidasi.\nMatkul: {nama_matkul}\nSesi mungkin belum dibuka atau sudah terisi."
                print(status_msg)
                send_telegram_msg(status_msg, screenshot_path)

        except Exception as e:
            error_msg = f"❌ [ERROR] ABSEN GAGAL!\nMatkul: {nama_matkul}\nDetail Error: {str(e)}"
            print(error_msg)
            screenshot_error = "error_absen.png"
            page.screenshot(path=screenshot_error)
            send_telegram_msg(error_msg, screenshot_error)

        finally:
            browser.close()

if __name__ == "__main__":
    run_absen()
  
