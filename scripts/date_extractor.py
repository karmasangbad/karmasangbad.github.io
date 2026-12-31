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
    rf"(?:closing\s*(?:date|time)|last\s*date(?:\s*(?:for|of)\s*(?:submission\s*(?:of\s*(?:online\s*)?applications?)?|online\s*applications?|receipt|applying|fee\s*payment|registration))?|application\s*end\s*date|end\s*date|due\s*date|extended\s*(?:up\s*to|upto|till)|valid\s*(?:up\s*to|upto|till)|apply\s*(?:on\s*or\s*before|till|upto|up\s*to)|submission\s*(?:up\s*to|upto|till)|on\s*or\s*before|last\s*day)\s*[:\-–]?\s*(?:is\s*)?({DATE_TOKEN})",
    rf"(?:from\s+{DATE_TOKEN}\s+(?:to|till|up\s*to|upto|-|–)\s+)({DATE_TOKEN})",
    rf"(?:submission\s+of\s+online\s+applications?\s*[:\-–]?\s*(?:{DATE_TOKEN}\s*(?:to|-|–)\s*))({DATE_TOKEN})",
    rf"(?:scheduled\s+(?:on|from)|interview\s+date|exam(?:ination)?\s+date|document\s+verification\s+(?:on|from))\s*[:\-–]?\s*({DATE_TOKEN})",
]

GENERIC_VALUES = {
    "",
    "closing soon",
    "refer official notification",
    "refer official notice",
    "check official notification",
    "check notification",
    "refer notice",
    "as per rules",
}


def _is_generic(val):
    return (val or "").strip().lower() in GENERIC_VALUES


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


def _fetch_url_text(url, timeout=14):
    """Fetches text from an HTML page or PDF URL (first 5 pages)."""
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

        # Read up to 4 MB max to stay fast
        chunks = []
        total = 0
        for chunk in resp.iter_content(chunk_size=65536):
            if chunk:
                chunks.append(chunk)
                total += len(chunk)
                if total >= 4 * 1024 * 1024:
                    break
        raw = b"".join(chunks)

        if is_pdf or raw[:4] == b"%PDF":
            if not HAS_PYPDF:
                return ""
            try:
                reader = PdfReader(io.BytesIO(raw))
                pages_text = []
                for page in reader.pages[:5]:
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


def fetch_notification_text(notice):
    """
    Fetches and caches notification text from pdf_link / apply_link / official_link.
    Avoids duplicate network requests for the same notice.
    """
    if "_fetched_text" in notice:
        return notice["_fetched_text"]

    candidates = []
    for key in ("pdf_link", "apply_link", "official_link"):
        u = (notice.get(key) or "").strip()
        if u and u.startswith("http") and u not in candidates:
            # Skip bare root homepages if we already have a deeper link
            if key == "official_link" and candidates:
                continue
            candidates.append(u)

    combined_parts = []
    for url in candidates:
        txt = _fetch_url_text(url)
        if txt:
            combined_parts.append(txt)
            # If we got substantial text from the primary PDF/notice link, stop early
            if len(txt) > 300:
                break

    fetched = "\n".join(combined_parts)
    notice["_fetched_text"] = fetched
    return fetched


def extract_vacancies_from_text(text):
    """Extracts total vacancy count from notification text."""
    if not text:
        return ""
    clean = " ".join(text.split())

    patterns = [
        r"(?:total\s*(?:number\s*of\s*|no\.?\s*of\s*)?(?:tentative\s*)?(?:vacancies|posts?)|number\s*of\s*vacancies|no\.?\s*of\s*vacancies|tentative\s*vacancies)\s*[:\-–=]?\s*(?:are\s*|is\s*)?([0-9][0-9,]{0,6}\+?)",
        r"(?:for\s*(?:recruitment\s*(?:to|of)\s*)?(?:filling\s*up\s*)?)([0-9][0-9,]{0,6}\+?)\s+(?:vacancies|posts?)\b",
        r"\b([0-9][0-9,]{0,6}\+?)\s+(?:total\s+)?(?:vacancies|posts?)\b",
    ]
    for pat in patterns:
        for m in re.finditer(pat, clean, re.IGNORECASE):
            val = m.group(1).strip()
            digits = val.replace(",", "").replace("+", "")
            if not digits.isdigit():
                continue
            num = int(digits)
            # Filter out obvious years (2020-2035) unless explicitly labeled 'total vacancies'
            if 2020 <= num <= 2035 and "total" not in m.group(0).lower():
                continue
            if num >= 1:
                return f"{val} Posts"
    return ""


def extract_qualification_from_text(text, title=""):
    """Extracts educational qualification / eligibility from notification text and title."""
    combined = f"{title}\n{text or ''}"
    clean = " ".join(combined.split())

    # 1. Try explicit qualification clause first
    clause_match = re.search(
        r"(?:essential\s*qualifications?|educational\s*qualifications?|minimum\s*qualification|eligibility\s*criteria)\s*[:\-–]?\s*([^\n]{10,140})",
        text or "",
        re.IGNORECASE,
    )
    snippet = clause_match.group(1).strip() if clause_match else ""

    # 2. Detect canonical Indian qualification levels in priority order
    checks = [
        (r"\b(?:ph\.?\s*d|doctorate)\b", "Ph.D / Doctorate"),
        (r"\b(?:post\s*graduate|master'?s\s*degree|m\.?\s*tech|m\.?\s*sc|m\.?\s*a\.?|mba|mca|m\.?\s*com)\b", "Post Graduate / Master's Degree"),
        (r"\b(?:b\.?\s*e\.?|b\.?\s*tech|mbbs|ll\.?\s*b|b\.?\s*ed|bachelor'?s\s*degree|graduation|graduate|degree\s+from\s+a\s+recognized\s+university)\b", "Bachelor's Degree (Graduation)"),
        (r"\b(?:diploma|polytechnic|iti|i\.?\s*t\.?\s*i\.?|national\s*trade\s*certificate)\b", "ITI / Diploma"),
        (r"\b(?:12th|10\+2|higher\s*secondary|intermediate|hs\s*pass)\b", "12th Pass (Higher Secondary)"),
        (r"\b(?:10th|madhyamik|matric(?:ulation)?|secondary\s*(?:examination|school)|sslc)\b", "10th Pass (Madhyamik / Matric)"),
        (r"\b(?:8th\s*pass|class\s*viii)\b", "8th Pass"),
    ]

    # Prefer explicit snippet if it names a qualification level
    if snippet:
        snippet_levels = []
        for pat, label in checks:
            if re.search(pat, snippet, re.IGNORECASE) and label not in snippet_levels:
                snippet_levels.append(label)
        if snippet_levels:
            return " / ".join(snippet_levels[:2])

    levels = []
    for pat, label in checks:
        if re.search(pat, clean, re.IGNORECASE) and label not in levels:
            levels.append(label)

    if levels:
        return " / ".join(levels[:2])

    if snippet:
        # Clean up noisy trailing words
        cleaned_snip = re.sub(r"\s+", " ", snippet).strip(" .,:;-")
        if len(cleaned_snip) > 15:
            return cleaned_snip[:85] + ("..." if len(cleaned_snip) > 85 else "")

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
    if not _is_generic(existing):
        return existing

    title = notice.get("title", "")
    extra = notice.get("extra_details") or {}
    combined_local = f"{title} {extra.get('closing_detail', '')} {extra.get('announcement', '')}"

    found = extract_date_from_text(combined_local)
    if found:
        return found

    page_text = fetch_notification_text(notice)
    found = extract_date_from_text(page_text)
    if found:
        return found

    # Smart fallback by notice type so we don't blindly say "Closing Soon" for results/ongoing portals
    t_low = title.lower()
    if any(k in t_low for k in ["result", "merit list", "cut-off", "cutoff", "marks", "scores", "provisionally selected", "provisional allotment", "reserve list", "recommended for appointment"]):
        return "Result / Selection List Published"
    if any(k in t_low for k in ["admit card", "call letter", "hall ticket"]):
        return "Admit Card / Call Letter Active"
    if any(k in t_low for k in ["document verification", "dv schedule", "interview schedule", "identity verification"]):
        return "Schedule Released (Check PDF)"
    if notice.get("source") == "PrivateBank":
        return "Open / Rolling Recruitment"
    if "closed" in (notice.get("apply_status") or "").lower():
        return "Application Closed"

    return "Refer Official Notification"


def enrich_notice_details(notice):
    """
    Pulls vacancies, eligibility/qualification, and last_date from the official
    notification (title, extra_details, and linked PDF/HTML page) and updates
    `notice` in-place so markdown posts, FB banners/captions, and Reels all
    reflect the real notification data.
    """
    title = notice.get("title", "")
    extra = notice.get("extra_details") or {}
    local_text = f"{title} {extra.get('announcement', '')} {extra.get('closing_detail', '')}"
    fetched_text = fetch_notification_text(notice)
    combined_text = f"{local_text}\n{fetched_text}"

    # 1. Last Date / Status
    last_date = resolve_last_date(notice)
    notice["last_date"] = last_date

    # 2. Total Vacancies
    vacancies = (notice.get("vacancies") or "").strip()
    if _is_generic(vacancies):
        extracted_vac = extract_vacancies_from_text(combined_text)
        if extracted_vac:
            vacancies = extracted_vac
        elif any(k in title.lower() for k in ["result", "merit list", "provisional allotment", "recommended", "admit card", "call letter", "identity verification"]):
            vacancies = "As per Selection / Merit List"
        else:
            vacancies = "Refer Official Notification"
    notice["vacancies"] = vacancies

    # 3. Eligibility / Qualification
    qualification = (notice.get("qualification") or "").strip()
    if _is_generic(qualification):
        extracted_qual = extract_qualification_from_text(combined_text, title=title)
        qualification = extracted_qual if extracted_qual else "Check Official Notification"
    notice["qualification"] = qualification

    return vacancies, qualification, last_date, fetched_text
