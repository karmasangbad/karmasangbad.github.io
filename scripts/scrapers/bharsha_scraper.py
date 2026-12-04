import ssl
import urllib3
import requests
import hashlib
from requests.adapters import HTTPAdapter
from bs4 import BeautifulSoup
from datetime import datetime

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class LegacySSLAdapter(HTTPAdapter):
    """Adapter to handle legacy TLS renegotiation common on Indian government servers."""
    def init_poolmanager(self, *args, **kwargs):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0x4)
        kwargs["ssl_context"] = ctx
        return super().init_poolmanager(*args, **kwargs)


def get_bharsha_notices(limit=5):
    """
    Checks https://bharsha.wb.gov.in/ every day for:
    - Live public application submission / registration links
    - New official PDF notifications
    - Changes to the application process announcement
    """
    base_url = "https://bharsha.wb.gov.in"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    session = requests.Session()
    session.mount("https://", LegacySSLAdapter())

    notices = []
    try:
        resp = session.get(base_url, headers=headers, timeout=15)
        if resp.status_code != 200:
            print(f"[BHARSHA] Warning: Received status code {resp.status_code}")
            return notices

        soup = BeautifulSoup(resp.text, "html.parser")
        pdf_links = []
        apply_links = []

        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            text = " ".join(a.get_text().split())
            if not href or href.startswith("#") or href.startswith("tel:") or href.startswith("mailto:"):
                continue
            if "bysadmin" in href.lower() or "admin_login" in href.lower():
                continue

            full_href = href if href.startswith("http") else f"{base_url}/{href.lstrip('/')}"
            if ".pdf" in href.lower():
                pdf_links.append((text or "Official BHARSHA Notification PDF", full_href))
            elif any(k in (text + " " + href).lower() for k in ["apply", "submit", "registration", "applicant", "form", "public"]):
                apply_links.append((text or "Apply Online", full_href))

        full_text = " ".join(soup.get_text().split())
        to_be_announced = "application process will be announced" in full_text.lower()

        primary_pdf = pdf_links[0][1] if pdf_links else base_url
        primary_pdf_title = pdf_links[0][0] if pdf_links else "BHARSHA Official Notification"

        if apply_links:
            apply_url = apply_links[0][1]
            title = "WB BHARSHA Scheme 2026-27: Online Application Submission Now Open! Apply Here"
            btn_text = "Apply Online Now (BHARSHA Portal)"
            apply_status = "Online Application Submission Active"
            last_date = "Open Now (Check Official Portal)"
        elif to_be_announced:
            apply_url = base_url
            title = "WB BHARSHA Scheme 2026-27 (ভরসা) - Official Notification, Eligibility & Monthly Assistance Details"
            btn_text = "Official BHARSHA Portal (Updates)"
            apply_status = "Application Process To Be Announced Soon (Notification Released)"
            last_date = "To Be Announced"
        else:
            apply_url = base_url
            title = "WB BHARSHA Scheme 2026-27 (ভরসা) - Portal Update & Official Notification"
            btn_text = "Check BHARSHA Portal"
            apply_status = "Portal Updated - Check Official Website"
            last_date = "Check Official Portal"

        state_sig = f"{[p[1] for p in pdf_links]}|{[a[1] for a in apply_links]}|{to_be_announced}"
        notice_id = f"bharsha_{hashlib.md5(state_sig.encode('utf-8')).hexdigest()[:12]}"

        notices.append({
            "id": notice_id,
            "title": title,
            "department": "Department of Youth Services & Sports, Govt of West Bengal",
            "category": "Government Schemes",
            "state": "West Bengal",
            "official_link": base_url,
            "pdf_link": primary_pdf,
            "apply_link": apply_url,
            "apply_btn_text": btn_text,
            "apply_status": apply_status,
            "last_date": last_date,
            "source": "BHARSHA",
            "extra_details": {
                "announcement": f"Official Notification: {primary_pdf_title}. Age 21-45 years (as on 1 Jan 2027), Madhyamik / Graduate / Govt ITI unemployed youth of West Bengal.",
                "application_submission_url": apply_url,
                "application_status_url": base_url,
                "helpdesk_phone": "6292248888",
                "helpdesk_email": "bharsha.yss@gmail.com",
                "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
            }
        })

    except Exception as e:
        print(f"[BHARSHA] Error scraping: {e}")

    return notices[:limit]


if __name__ == "__main__":
    for n in get_bharsha_notices():
        print(n)
