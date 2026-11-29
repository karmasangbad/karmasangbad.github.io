import io
import re
import ssl
import urllib3
import requests
from requests.adapters import HTTPAdapter
from bs4 import BeautifulSoup

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class _LegacySSLAdapter(HTTPAdapter):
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

MONTHS = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
)

# Matches 26 February 2026 | 26.02.2026 | 26/02/2026 | 26-02-2026 | Feb 26, 2026
DATE_TOKEN = (
    rf"(?:\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTHS},?\s+20\d{{2}}"
    rf"|{MONTHS}\s+\d{{1,2}},?\s+20\d{{2}}"
    rf"|\d{{1,2}}[./-]\d{{1,2}}[./-]20\d{{2}})"
)

CLOSING_PATTERNS = [
    rf"(?:closing\s*(?:date|time)|last\s*date(?:\s*(?:for|of)\s*(?:submission|online\s*application|receipt|applying|fee\s*payment))?|extended\s*(?:up\s*to|upto|till)|valid\s*(?:up\s*to|upto|till)|apply\s*(?:on\s*or\s*before|till|upto|up\s*to)|on\s*or\s*before|last\s*day)\s*[:\-–]?\s*(?:is\s*)?({DATE_TOKEN})",
    rf"(?:from\s+{DATE_TOKEN}\s+(?:to|till|up\s*to|upto|-|–)\s+)({DATE_TOKEN})",
    rf"(?:submission\s+of\s+online\s+applications?\s*[:\-–]?\s*(?:{DATE_TOKEN}\s*(?:to|-|–)\s*))({DATE_TOKEN})",
    rf"(?:scheduled\s+(?:on|from)|interview\s+date|exam(?:ination)?\s+date|document\s+verification\s+(?:on|from))\s*[:\-–]?\s*({DATE_TOKEN})",
]


def extract_date_from_text(text):
    """Extracts a closing/last/schedule date string from plain text."""
    if not text:
        return ""
    clean = " ".join(text.split())
    for pat in CLOSING_PATTERNS:
        m = re.search(pat, clean, re.IGNORECASE)
        if m:
            return m.group(1).strip().rstrip(".,;")
    return ""


def _fetch_url_text(url, timeout=12):
    """Fetches text from an HTML page or PDF URL (first 2 pages)."""
    if not url or not url.startswith("http"):
        return ""
    session = requests.Session()
    session.mount("https://", _LegacySSLAdapter())
    try:
        resp = session.get(url, headers=HEADERS, timeout=timeout, stream=True)
        if resp.status_code != 200:
            return ""
        ctype = (resp.headers.get("Content-Type") or "").lower()
        is_pdf = "pdf" in ctype or url.lower().split("?")[0].endswith(".pdf")

        # Read up to 2 MB max to stay fast
        chunks = []
        total = 0
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                chunks.append(chunk)
                total += len(chunk)
                if total >= 2 * 1024 * 1024:
                    break
        raw = b"".join(chunks)

        if is_pdf or raw[:4] == b"%PDF":
            if not HAS_PYPDF:
                return ""
            try:
                reader = PdfReader(io.BytesIO(raw))
                pages_text = []
                for page in reader.pages[:2]:
                    pages_text.append(page.extract_text() or "")
                return "\n".join(pages_text)
            except Exception:
                return ""
        else:
            soup = BeautifulSoup(raw.decode("utf-8", errors="ignore"), "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            return soup.get_text(" ", strip=True)
    except Exception:
        return ""


def resolve_last_date(notice):
    """
    Deeply resolves the last_date / closing date for a notice:
    1. Use explicit notice['last_date'] if already non-generic.
    2. Scan notice title + extra_details.
    3. Fetch pdf_link or apply_link (PDF or HTML) and extract closing/schedule date.
    4. Provide accurate fallback based on notice type (Result/Admit Card/Ongoing).
    """
    existing = (notice.get("last_date") or "").strip()
    if existing and existing.lower() not in {"closing soon", "refer official notification", ""}:
        return existing

    title = notice.get("title", "")
    extra = notice.get("extra_details") or {}
    combined_local = f"{title} {extra.get('closing_detail', '')} {extra.get('announcement', '')}"

    found = extract_date_from_text(combined_local)
    if found:
        return found

    # Check linked PDF or apply page
    candidates = []
    for key in ("pdf_link", "apply_link"):
        u = (notice.get(key) or "").strip()
        if u and u not in candidates and u != notice.get("official_link"):
            candidates.append(u)

    for url in candidates:
        page_text = _fetch_url_text(url)
        found = extract_date_from_text(page_text)
        if found:
            return found

    # Smart fallback by notice type so we don't blindly say "Closing Soon" for results/ongoing portals
    t_low = title.lower()
    if any(k in t_low for k in ["result", "merit list", "cut-off", "cutoff", "marks", "scores", "provisionally selected"]):
        return "Result / Merit List Published"
    if any(k in t_low for k in ["admit card", "call letter", "hall ticket"]):
        return "Admit Card / Call Letter Active"
    if any(k in t_low for k in ["document verification", "dv schedule", "interview schedule"]):
        return "Schedule Released (Check PDF)"
    if notice.get("source") == "PrivateBank":
        return "Open / Rolling Recruitment"
    if "closed" in (notice.get("apply_status") or "").lower():
        return "Application Closed"

    return "Refer Official Notification"
