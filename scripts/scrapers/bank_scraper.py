import ssl
import urllib3
import requests
import hashlib
from requests.adapters import HTTPAdapter
from bs4 import BeautifulSoup

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class LegacySSLAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ctx.options |= getattr(ssl, "OP_LEGACY_SERVER_CONNECT", 0x4)
        kwargs["ssl_context"] = ctx
        return super().init_poolmanager(*args, **kwargs)


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def _make_session():
    s = requests.Session()
    s.mount("https://", LegacySSLAdapter())
    return s


def _scrape_ibps(session, per_bank_limit=4):
    url = "https://www.ibps.in"
    notices = []
    try:
        r = session.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return notices
        soup = BeautifulSoup(r.text, "html.parser")
        keywords = ["crp", "recruitment", "specialist", "clerk", "po", "probationary", "officer", "customer service"]
        exclude = ["csr", "policies", "rules", "guidelines", "disclaimer", "privacy", "tender", "vendor", "about"]
        for a in soup.find_all("a", href=True):
            title = a.get_text(" ", strip=True)
            href = a["href"].strip()
            if len(title) > 10 and any(k in title.lower() for k in keywords):
                if any(x in title.lower() or x in href.lower() for x in exclude):
                    continue
                full_link = href if href.startswith("http") else f"{url}/{href.lstrip('/')}"
                notices.append({
                    "id": f"ibps_{hashlib.md5(title.encode('utf-8')).hexdigest()[:12]}",
                    "title": title,
                    "department": "Institute of Banking Personnel Selection (IBPS)",
                    "category": "Banking Jobs",
                    "state": "All India",
                    "official_link": url,
                    "apply_link": url,
                    "pdf_link": full_link,
                    "source": "IBPS"
                })
                if len(notices) >= per_bank_limit:
                    break
    except Exception as e:
        print(f"[IBPS] Scraper notice: {e}")
    return notices


def _scrape_sbi(session, per_bank_limit=4):
    url = "https://sbi.co.in/web/careers/current-openings"
    base = "https://sbi.co.in"
    notices = []
    try:
        r = session.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return notices
        soup = BeautifulSoup(r.text, "html.parser")
        keywords = ["recruitment", "engagement", "advt", "crpd", "apprentice", "specialist", "probationary", "manager", "officer"]
        seen_titles = set()
        for a in soup.find_all("a", href=True):
            title = a.get_text(" ", strip=True)
            href = a["href"].strip()
            if not href or href == "#" or len(title) < 18:
                continue
            if title in seen_titles:
                continue
            if any(x in title.lower() for x in ["recruitment results", "archive", "faq", "how to apply"]):
                continue
            if (".pdf" in href.lower() or "/documents/" in href.lower()) and any(k in title.lower() for k in keywords):
                seen_titles.add(title)
                full_link = href if href.startswith("http") else f"{base}/{href.lstrip('/')}"
                notices.append({
                    "id": f"sbi_{hashlib.md5(title.encode('utf-8')).hexdigest()[:12]}",
                    "title": f"SBI Recruitment: {title}",
                    "department": "State Bank of India (SBI)",
                    "category": "Banking Jobs",
                    "state": "All India",
                    "official_link": url,
                    "apply_link": url,
                    "pdf_link": full_link,
                    "source": "SBI"
                })
                if len(notices) >= per_bank_limit:
                    break
    except Exception as e:
        print(f"[SBI] Scraper notice: {e}")
    return notices


def _scrape_nabard(session, per_bank_limit=4):
    url = "https://www.nabard.org/careers-notices1.aspx?cid=693&id=26"
    base = "https://www.nabard.org"
    notices = []
    try:
        r = session.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return notices
        soup = BeautifulSoup(r.text, "html.parser")
        seen_titles = set()
        for a in soup.find_all("a", href=True):
            title = a.get_text(" ", strip=True)
            href = a["href"].strip()
            if len(title) < 15 or title in seen_titles:
                continue
            if "careernotices" in href.lower() and len(href) > 30:
                seen_titles.add(title)
                full_link = href if href.startswith("http") else f"{base}/{href.lstrip('/')}"
                notices.append({
                    "id": f"nabard_{hashlib.md5(title.encode('utf-8')).hexdigest()[:12]}",
                    "title": f"NABARD Recruitment: {title}",
                    "department": "National Bank for Agriculture and Rural Development (NABARD)",
                    "category": "Banking Jobs",
                    "state": "All India",
                    "official_link": url,
                    "apply_link": url,
                    "pdf_link": full_link,
                    "source": "NABARD"
                })
                if len(notices) >= per_bank_limit:
                    break
    except Exception as e:
        print(f"[NABARD] Scraper notice: {e}")
    return notices


def _scrape_canara(session, per_bank_limit=4):
    url = "https://canarabank.com/pages/recruitment"
    base = "https://canarabank.com"
    notices = []
    try:
        r = session.get(url, headers=HEADERS, timeout=12)
        if r.status_code != 200:
            return notices
        soup = BeautifulSoup(r.text, "html.parser")
        keywords = ["apprentice", "probationary", "specialist", "officer", "trustee", "ibps", "engagement", "recruitment"]
        seen_titles = set()
        for a in soup.find_all("a", href=True):
            title = a.get_text(" ", strip=True)
            href = a["href"].strip()
            if len(title) < 18 or title in seen_titles:
                continue
            if any(x in href.lower() for x in ["approved-housing", "loan", "deposit"]):
                continue
            if any(k in title.lower() for k in keywords) and href.startswith("/"):
                seen_titles.add(title)
                full_link = f"{base}{href}"
                notices.append({
                    "id": f"canara_{hashlib.md5(title.encode('utf-8')).hexdigest()[:12]}",
                    "title": f"Canara Bank: {title}",
                    "department": "Canara Bank (Public Sector Bank)",
                    "category": "Banking Jobs",
                    "state": "All India",
                    "official_link": url,
                    "apply_link": full_link,
                    "pdf_link": full_link,
                    "source": "CanaraBank"
                })
                if len(notices) >= per_bank_limit:
                    break
    except Exception as e:
        print(f"[CanaraBank] Scraper notice: {e}")
    return notices


def _get_private_bank_portals():
    """
    Returns verified official career & recruitment portals for India's top Private Sector Banks
    (which use JS-rendered ATS portals for direct online applications).
    """
    private_banks = [
        {
            "id": "privbank_hdfc_2026",
            "title": "HDFC Bank Recruitment 2026 - Official Careers & Online Application Portal",
            "department": "HDFC Bank (Private Sector Bank)",
            "official_link": "https://www.hdfcbank.com/personal/about-us/careers",
            "apply_link": "https://hdfcbank.ripplehire.com/",
        },
        {
            "id": "privbank_icici_2026",
            "title": "ICICI Bank Recruitment 2026 - Probationary Officers, Relationship Manager & Career Portal",
            "department": "ICICI Bank (Private Sector Bank)",
            "official_link": "https://www.icicicareers.com/",
            "apply_link": "https://www.icicicareers.com/website/Jobs/Hot-Jobs.aspx",
        },
        {
            "id": "privbank_axis_2026",
            "title": "Axis Bank Recruitment 2026 - ARISE, Young Bankers & Official Career Portal",
            "department": "Axis Bank (Private Sector Bank)",
            "official_link": "https://www.axisbank.com/careers",
            "apply_link": "https://www.axisbank.com/careers",
        },
        {
            "id": "privbank_kotak_2026",
            "title": "Kotak Mahindra Bank Recruitment 2026 - Official Career Openings & Apply Online",
            "department": "Kotak Mahindra Bank (Private Sector Bank)",
            "official_link": "https://www.kotak.com/en/careers.html",
            "apply_link": "https://www.kotak.com/en/careers.html",
        },
    ]

    notices = []
    for pb in private_banks:
        notices.append({
            "id": pb["id"],
            "title": pb["title"],
            "department": pb["department"],
            "category": "Banking Jobs",
            "state": "All India",
            "official_link": pb["official_link"],
            "apply_link": pb["apply_link"],
            "pdf_link": pb["apply_link"],
            "apply_btn_text": "Apply Online on Official Bank Portal",
            "apply_status": "Direct Private Bank Career Portal (Active)",
            "source": "PrivateBank"
        })
    return notices


def get_bank_notices(limit=20):
    """
    Scrapes the latest notifications from Public Sector Banks (IBPS, SBI, NABARD, Canara Bank)
    and includes verified official career portals for top Private Sector Banks (HDFC, ICICI, Axis, Kotak).
    """
    session = _make_session()
    all_notices = []
    all_notices.extend(_scrape_ibps(session, per_bank_limit=4))
    all_notices.extend(_scrape_sbi(session, per_bank_limit=4))
    all_notices.extend(_scrape_nabard(session, per_bank_limit=3))
    all_notices.extend(_scrape_canara(session, per_bank_limit=4))
    all_notices.extend(_get_private_bank_portals())
    return all_notices[:limit]


if __name__ == "__main__":
    results = get_bank_notices(limit=25)
    print(f"Found {len(results)} Banking notices:")
    for r in results:
        print(f"- [{r['source']}] {r['title']} -> {r['apply_link']}")
