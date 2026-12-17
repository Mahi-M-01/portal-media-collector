import os
import time
from datetime import datetime, timezone
from gtts import gTTS
from playwright.sync_api import sync_playwright

PORTALS = [
    {"name": "india_gov", "url": "https://www.india.gov.in"},
    {"name": "tn_gov", "url": "https://www.tn.gov.in"},
    {"name": "uidai", "url": "https://uidai.gov.in"},
    {"name": "irctc", "url": "https://www.irctc.co.in"},
    {"name": "rbi", "url": "https://www.rbi.org.in"},
    {"name": "digilocker", "url": "https://www.digilocker.gov.in"},
    {"name": "umang", "url": "https://web.umang.gov.in"},
    {"name": "incometax", "url": "https://www.incometax.gov.in"},
    {"name": "gst", "url": "https://www.gst.gov.in"},
    {"name": "passport_seva", "url": "https://www.passportindia.gov.in"},
    {"name": "epfo", "url": "https://www.epfindia.gov.in"},
    {"name": "mygov", "url": "https://www.mygov.in"},
    {"name": "upsc", "url": "https://www.upsc.gov.in"},
    {"name": "ssc", "url": "https://ssc.nic.in"},
    {"name": "india_post", "url": "https://www.indiapost.gov.in"},
    {"name": "gem", "url": "https://gem.gov.in"},
    {"name": "eprocure", "url": "https://eprocure.gov.in"},
    {"name": "ecourts", "url": "https://ecourts.gov.in"},
    {"name": "rti_online", "url": "https://rtionline.gov.in"},
    {"name": "cpgrams", "url": "https://pgportal.gov.in"},
    {"name": "mca", "url": "https://www.mca.gov.in"},
    {"name": "udyam", "url": "https://udyamregistration.gov.in"},
    {"name": "startup_india", "url": "https://www.startupindia.gov.in"},
    {"name": "census_india", "url": "https://censusindia.gov.in"},
    {"name": "services_india", "url": "https://services.india.gov.in"},
]

BASE_DIR = "media_data"
IMG_DIR = os.path.join(BASE_DIR, "images")
VID_DIR = os.path.join(BASE_DIR, "video")
AUD_DIR = os.path.join(BASE_DIR, "audio")

for d in (IMG_DIR, VID_DIR, AUD_DIR):
    os.makedirs(d, exist_ok=True)


def collect_media():
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for portal in PORTALS:
            name = portal["name"]
            url = portal["url"]
            img_path = os.path.join(IMG_DIR, f"{name}_{ts}.png")
            vid_final_path = os.path.join(VID_DIR, f"{name}_{ts}.webm")
            aud_path = os.path.join(AUD_DIR, f"{name}_{ts}.mp3")

            context = browser.new_context(
                viewport={"width": 1280, "height": 720},
                record_video_dir=VID_DIR,
                record_video_size={"width": 1280, "height": 720},
            )
            page = context.new_page()

            status = "ERROR"
            load_time = 0.0
            start = time.time()

            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
                status = str(response.status) if response else "NO_RESPONSE"
                load_time = round(time.time() - start, 2)

                # Brief scroll so the video captures page movement
                page.wait_for_timeout(2000)
                page.mouse.wheel(0, 500)
                page.wait_for_timeout(1500)

                # 1. Save Image (.png)
                page.screenshot(path=img_path, full_page=False)
            except Exception as e:
                status = f"FAILED ({type(e).__name__})"
                load_time = round(time.time() - start, 2)

            # 2. Save Video (.webm)
            raw_video_path = page.video.path() if page.video else None
            context.close()

            if raw_video_path and os.path.exists(raw_video_path):
                os.replace(raw_video_path, vid_final_path)

            # 3. Save Audio (.mp3)
            spoken_summary = (
                f"Portal {name.replace('_', ' ')} checked. "
                f"Status is {status}. Load time was {load_time} seconds."
            )
            try:
                gTTS(text=spoken_summary, lang="en").save(aud_path)
            except Exception:
                pass

            print(f"Collected media for {name}")

        browser.close()


if __name__ == "__main__":
    collect_media()
