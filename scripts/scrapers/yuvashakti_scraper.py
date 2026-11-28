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


def get_yuvashakti_notices(limit=5):
    """
    Scrapes live status, form submission links, announcements, and help desk info
    from the official West Bengal Banglar Yuba Shakti / Yuba Sathi portal (yubasathi.wb.gov.in).
    """
    base_url = "https://yubasathi.wb.gov.in"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    session = requests.Session()
    session.mount("https://", LegacySSLAdapter())

    notices = []
    try:
        response = session.get(base_url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"[YuvaShakti] Warning: Received status code {response.status_code}")
            return notices

        soup = BeautifulSoup(response.text, "html.parser")

        apply_href = ""
        status_href = ""
        notice_href = ""

        for a in soup.find_all("a", href=True):
            text = " ".join(a.get_text().split()).lower()
            href = a["href"].strip()
            full_href = href if href.startswith("http") else f"{base_url}/{href.lstrip('/')}"

            if "application submission" in text:
                apply_href = full_href
            elif "application status" in text:
                status_href = full_href
            elif "public notices" in text:
                notice_href = full_href

        marquee = soup.find("marquee")
        announcement_text = " ".join(marquee.get_text().split()) if marquee else ""

        is_closed = "closed" in apply_href.lower() or "ended" in announcement_text.lower()
        closing_detail = ""
        if is_closed and apply_href:
            try:
                closed_resp = session.get(apply_href, headers=headers, timeout=12)
                if closed_resp.status_code == 200:
                    csoup = BeautifulSoup(closed_resp.text, "html.parser")
                    for div in csoup.find_all("div"):
                        txt = " ".join(div.get_text().split())
                        if "Closing Time" in txt and len(txt) < 120:
                            closing_detail = txt
                            break
            except Exception:
                pass

        if is_closed:
            title = "Banglar Yuba Shakti / Yuba Sathi Scheme 2026 - Official Portal, Form Status & Details"
            btn_text = "Official Yuba Shakti Portal (Check Status / Updates)"
            apply_status = f"Online Form Submission Closed ({closing_detail})" if closing_detail else "Online Form Submission Currently Closed"
            form_link = status_href or base_url
        else:
            title = "Banglar Yuba Shakti / Yuba Sathi Scheme - Online Form Fill-Up Active"
            btn_text = "Apply Online Now (Official Form)"
            apply_status = "Online Form Submission Active"
            form_link = apply_href or base_url

        # Deterministic ID based on live state so any reopening or announcement change triggers a fresh post
        state_signature = f"{apply_href}|{status_href}|{announcement_text}|{closing_detail}"
        notice_id = f"yuvashakti_{hashlib.md5(state_signature.encode('utf-8')).hexdigest()[:12]}"

        notices.append({
            "id": notice_id,
            "title": title,
            "department": "Department of Youth Services & Sports, Govt of West Bengal",
            "category": "State Govt Jobs (West Bengal)",
            "state": "West Bengal",
            "official_link": base_url,
            "pdf_link": notice_href or apply_href or base_url,
            "apply_link": form_link,
            "apply_btn_text": btn_text,
            "apply_status": apply_status,
            "extra_details": {
                "announcement": announcement_text,
                "closing_detail": closing_detail,
                "application_submission_url": apply_href or base_url,
                "application_status_url": status_href or base_url,
                "helpdesk_phone": "6292248888",
                "helpdesk_email": "yubasathi2026@gmail.com",
                "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
            }
        })

    except Exception as e:
        print(f"[YuvaShakti] Error scraping: {e}")

    return notices[:limit]


if __name__ == "__main__":
    results = get_yuvashakti_notices()
    for n in results:
        print(n)
