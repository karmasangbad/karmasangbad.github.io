import xml.etree.ElementTree as ET
import hashlib
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_pib_scheme_notices(limit=4):
    """
    Scrapes official Press Information Bureau (PIB) RSS feed for Government Schemes,
    Scholarships, Rozgar/Employment, Worker Welfare, and Farmer Benefit announcements.
    """
    rss_url = "https://www.pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Reg=3"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    keywords = [
        "yojana", "scheme", "scholarship", "rozgar", "kisan", "eshram", "e-shram",
        "mudra", "apprenticeship", "vishwakarma", "svanidhi", "ayushman", "pension",
        "subsidy", "welfare", "epfo", "skill", "pmkvy", "pmegp"
    ]

    notices = []
    try:
        r = requests.get(rss_url, headers=headers, timeout=10, verify=False)
        if r.status_code != 200:
            return notices

        root = ET.fromstring(r.text)
        for item in root.findall("./channel/item"):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if not title or not link:
                continue
            if any(k in title.lower() for k in keywords):
                notices.append({
                    "id": f"pib_scheme_{hashlib.md5(title.encode('utf-8')).hexdigest()[:12]}",
                    "title": title,
                    "department": "Press Information Bureau (PIB) - Govt of India",
                    "category": "Government Schemes",
                    "state": "All India",
                    "official_link": "https://www.myscheme.gov.in/",
                    "pdf_link": link,
                    "apply_link": link,
                    "apply_btn_text": "Read Official PIB Announcement",
                    "last_date": "Official Govt Announcement",
                    "source": "PIB"
                })
                if len(notices) >= limit:
                    break
    except Exception as e:
        print(f"[PIB Schemes] Scraper notice: {e}")

    return notices


if __name__ == "__main__":
    for n in get_pib_scheme_notices():
        print(n["title"], "->", n["apply_link"])
