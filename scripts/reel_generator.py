import os
import re
import sys
import glob
import asyncio
import tempfile
import subprocess
from datetime import datetime
import requests
import edge_tts
try:
    from gtts import gTTS
except ImportError:
    gTTS = None

# Ensure scripts directory is importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from fb_publisher import find_browser_executable


def _clean_for_speech(text):
    """Makes titles/text sound natural when spoken by TTS."""
    if not text:
        return ""
    s = re.sub(r'[_|•]+', ' ', str(text))
    s = re.sub(r'\s+', ' ', s).strip()
    s = s.replace("WBPRB", "West Bengal Police Recruitment Board")
    s = s.replace("WBPSC", "West Bengal Public Service Commission")
    s = s.replace("IBPS", "I B P S")
    s = s.replace("RRB", "Railway Recruitment Board")
    s = s.replace("SSC", "S S C")
    s = s.replace("UPSC", "U P S C")
    s = s.replace("MCQ", "M C Q")
    return s


def _render_slide_png(browser_bin, slide, out_png):
    """Renders a 1080x1920 (9:16) informative Reel slide inside Meta safe zones."""
    details_html = ""
    if slide.get("details"):
        rows = "".join(
            f'<div class="detail-row"><span class="d-lbl">{lbl}</span><span class="d-val">{val}</span></div>'
            for lbl, val in slide["details"]
        )
        details_html = f'<div class="details-card">{rows}</div>'

    title_size = "46px" if len(slide["headline"]) > 85 else "56px"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    font-family: 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
    background: {slide['bg']};
    color: #ffffff;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: stretch;
    padding: 230px 75px 380px 75px;
    position: relative;
  }}
  .brand-top {{
    position: absolute;
    top: 165px;
    left: 75px;
    right: 75px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-pill {{
    background: rgba(16, 185, 129, 0.25);
    border: 2px solid #34d399;
    padding: 10px 24px;
    border-radius: 40px;
    font-size: 24px;
    font-weight: 800;
    color: #a7f3d0;
  }}
  .live-pill {{
    background: #dc2626;
    padding: 10px 24px;
    border-radius: 40px;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.8px;
  }}
  .kicker {{
    align-self: flex-start;
    background: {slide['accent']};
    color: #0f172a;
    padding: 12px 28px;
    border-radius: 14px;
    font-size: 26px;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 28px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.3);
  }}
  .headline {{
    font-family: 'Poppins', sans-serif;
    font-size: {title_size};
    font-weight: 800;
    line-height: 1.25;
    color: #ffffff;
    text-shadow: 0 4px 18px rgba(0,0,0,0.55);
    margin-bottom: 30px;
    word-wrap: break-word;
  }}
  .subtext {{
    font-size: 32px;
    font-weight: 600;
    line-height: 1.45;
    color: #e2e8f0;
    margin-bottom: 28px;
  }}
  .details-card {{
    background: rgba(255,255,255,0.1);
    border: 1.5px solid rgba(255,255,255,0.24);
    border-radius: 24px;
    padding: 26px 32px;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .detail-row {{
    display: flex;
    flex-direction: column;
    gap: 4px;
    border-bottom: 1px solid rgba(255,255,255,0.12);
    padding-bottom: 12px;
  }}
  .detail-row:last-child {{
    border-bottom: none;
    padding-bottom: 0;
  }}
  .d-lbl {{
    font-size: 20px;
    font-weight: 700;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .d-val {{
    font-size: 28px;
    font-weight: 800;
    color: #fef08a;
    line-height: 1.3;
    word-wrap: break-word;
  }}
  .footer-cta {{
    position: absolute;
    bottom: 295px;
    left: 75px;
    right: 75px;
    background: linear-gradient(90deg, #10b981 0%, #059669 100%);
    padding: 20px 30px;
    border-radius: 18px;
    font-size: 28px;
    font-weight: 800;
    text-align: center;
    box-shadow: 0 8px 26px rgba(16,185,129,0.45);
  }}
</style>
</head>
<body>
  <div class="brand-top">
    <div class="brand-pill">💼 KarmaSangbad</div>
    <div class="live-pill">{slide.get('badge', 'DAILY UPDATE')}</div>
  </div>
  <div class="kicker">{slide['kicker']}</div>
  <div class="headline">{slide['headline']}</div>
  {f'<div class="subtext">{slide["sub"]}</div>' if slide.get("sub") else ''}
  {details_html}
  <div class="footer-cta">{slide['cta']}</div>
</body>
</html>"""

    fd, html_path = tempfile.mkstemp(suffix=".html", prefix="reel_slide_")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(html)
    try:
        cmd = [
            browser_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--window-size=1080,1920",
            f"--screenshot={out_png}",
            f"file:///{os.path.abspath(html_path).replace(os.sep, '/')}"
        ]
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45, check=True)
    finally:
        if os.path.exists(html_path):
            os.remove(html_path)


async def _tts_segment(text, out_mp3, voice="en-IN-PrabhatNeural"):
    """Tries natural Edge Neural Indian voices first; falls back to gTTS (en-IN) if rate-limited."""
    for v in [voice, "en-IN-NeerjaNeural"]:
        try:
            communicate = edge_tts.Communicate(text=text, voice=v)
            await communicate.save(out_mp3)
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 500:
                return
        except Exception:
            pass
    if gTTS is not None:
        gTTS(text=text, lang="en", tld="co.in", slow=False).save(out_mp3)
        return
    raise RuntimeError("Both edge-tts and gTTS failed to synthesize speech.")


def _get_audio_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return max(2.5, float(res.stdout.strip() or 4.0))


def _load_todays_posts(base_dir, today_str):
    """Reads all markdown job/scheme posts created on `today_str`."""
    pattern = os.path.join(base_dir, "_posts", f"{today_str}-*.md")
    posts = []
    for path in sorted(glob.glob(pattern)):
        try:
            content = open(path, "r", encoding="utf-8").read()
            parts = content.split("---", 2)
            if len(parts) < 3:
                continue
            meta = {}
            for line in parts[1].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"').strip("'")
            if meta.get("title"):
                posts.append(meta)
        except Exception:
            pass
    return posts


def generate_daily_briefing_reel(output_mp4, today_str, job_list):
    """
    Generates an informative, natural-voice 9:16 Reel covering ALL jobs listed on `today_str`.
    """
    browser_bin = find_browser_executable()
    if not browser_bin:
        raise RuntimeError("Edge/Chrome executable not found for rendering 9:16 Reel slides.")

    os.makedirs(os.path.dirname(output_mp4), exist_ok=True)
    display_date = datetime.strptime(today_str, "%Y-%m-%d").strftime("%d %b %Y")
    bgs = [
        "linear-gradient(160deg, #064e3b 0%, #0f172a 100%)",
        "linear-gradient(160deg, #1e1b4b 0%, #0f172a 100%)",
        "linear-gradient(160deg, #134e4a 0%, #0f172a 100%)",
        "linear-gradient(160deg, #312e81 0%, #0f172a 100%)",
    ]

    slides = []
    total_jobs = len(job_list)

    if total_jobs > 0:
        slides.append({
            "badge": f"{display_date}",
            "kicker": "📢 TODAY'S GOVT JOB BRIEFING",
            "headline": f"{total_jobs} Important Job & Exam Updates Today!",
            "sub": "Watch till the end for full eligibility, qualifications, and application deadlines.",
            "details": [
                ("Covered Today", " • ".join(j.get("category", "Govt Job") for j in job_list[:4])),
                ("Official Portal", "karmasangbad.github.io")
            ],
            "cta": "👀 Stay tuned for every update!",
            "bg": "linear-gradient(160deg, #0f172a 0%, #064e3b 65%, #022c22 100%)",
            "accent": "#fbbf24",
            "voice_text": f"Hello aspirants! Welcome to KarmaSangbad. Today, on {display_date}, we have {total_jobs} important government job and exam updates for you. Let's check each one."
        })

        for idx, job in enumerate(job_list[:8], start=1):
            title = job.get("title", "Government Recruitment Update")
            dept = job.get("department", "Government Organization")
            cat = job.get("category", "Govt Jobs")
            state = job.get("state", "All India")
            qual = job.get("qualification", "Check Official Notification")
            vac = job.get("vacancies", "Refer Official Notification")
            last_dt = job.get("last_date", "Refer Official Notification")

            slides.append({
                "badge": f"JOB {idx} OF {min(total_jobs, 8)}",
                "kicker": f"📌 {cat}",
                "headline": title,
                "sub": "",
                "details": [
                    ("🏛️ Organization & Location", f"{dept} ({state})"),
                    ("🎓 Eligibility / Qualification", qual),
                    ("👥 Vacancies", vac),
                    ("🗓️ Last Date / Status", last_dt),
                ],
                "cta": "🔗 Official PDF & Apply Link on karmasangbad.github.io",
                "bg": bgs[idx % len(bgs)],
                "accent": "#34d399",
                "voice_text": (
                    f"Update number {idx}. {_clean_for_speech(dept)} has published {_clean_for_speech(title)}. "
                    f"Job location is {_clean_for_speech(state)}, qualification required is {_clean_for_speech(qual)}, "
                    f"and the deadline or status is {_clean_for_speech(last_dt)}."
                )
            })
    else:
        slides.append({
            "badge": f"{display_date}",
            "kicker": "📢 DAILY JOB & EXAM ALERT",
            "headline": "All India Govt Jobs & 75-MCQ Mock Test Live!",
            "sub": "Check active Central, Railway, Banking, WBPSC & Police vacancies with official PDFs.",
            "details": [
                ("Active Categories", "SSC • UPSC • Railways • Banking • WBPSC • Govt Schemes"),
                ("Daily Mock Test", "Official Pattern 75 & 85 MCQs with Negative Marking")
            ],
            "cta": "🌐 Visit karmasangbad.github.io now!",
            "bg": "linear-gradient(160deg, #0f172a 0%, #064e3b 65%, #022c22 100%)",
            "accent": "#fbbf24",
            "voice_text": f"Hello aspirants! Today on {display_date}, check out all active government job notifications, schemes, and today's seventy-five M C Q official-pattern mock test on KarmaSangbad."
        })

    # Outro slide
    slides.append({
        "badge": "FREE MOCK TEST",
        "kicker": "📝 PRACTICE & COMPETE DAILY",
        "headline": "Attempt Today's 75-MCQ Mock Test!",
        "sub": "WBPSC, SSC CGL, Railway NTPC & WB Police patterns with live countdown timer & negative marking.",
        "details": [
            ("Website", "karmasangbad.github.io"),
            ("Share Your Score", "Compete for Top Scorer & share on Facebook!")
        ],
        "cta": "👍 Follow KarmaSangbad • Share with Friends!",
        "bg": "linear-gradient(160deg, #064e3b 0%, #0f172a 100%)",
        "accent": "#fef08a",
        "voice_text": "You can also practice today's official-pattern seventy-five M C Q mock test with negative marking at karmasangbad dot github dot io. Follow KarmaSangbad and share this reel with your friends!"
    })

    tmp_dir = tempfile.mkdtemp(prefix="ks_reel_")
    segment_videos = []
    try:
        for idx, slide in enumerate(slides):
            png_path = os.path.join(tmp_dir, f"slide_{idx}.png")
            mp3_path = os.path.join(tmp_dir, f"voice_{idx}.mp3")
            seg_mp4 = os.path.join(tmp_dir, f"seg_{idx}.mp4")

            _render_slide_png(browser_bin, slide, png_path)
            asyncio.run(_tts_segment(slide["voice_text"], mp3_path))
            dur = _get_audio_duration(mp3_path) + 0.4

            cmd = [
                "ffmpeg", "-y",
                "-loop", "1", "-i", png_path,
                "-i", mp3_path,
                "-t", f"{dur:.2f}",
                "-vf", "scale=1080:1920,format=yuv420p",
                "-c:v", "libx264", "-preset", "fast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                "-shortest",
                seg_mp4
            ]
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            segment_videos.append(seg_mp4)

        concat_list = os.path.join(tmp_dir, "concat.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for sv in segment_videos:
                f.write(f"file '{sv.replace(os.sep, '/')}'\n")

        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", output_mp4],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )
        print(f"[Reel] Generated natural 9:16 Reel covering {total_jobs} jobs: {output_mp4}")
        return output_mp4
    finally:
        for fname in os.listdir(tmp_dir):
            try:
                os.remove(os.path.join(tmp_dir, fname))
            except Exception:
                pass
        try:
            os.rmdir(tmp_dir)
        except Exception:
            pass


def publish_trending_reel_to_fb(mp4_path, title, description):
    """Uploads a 9:16 Reel MP4 to the Facebook Page via Graph Video API."""
    page_id = os.environ.get("FB_PAGE_ID", "1586846211175136").strip()
    access_token = os.environ.get("FB_PAGE_ACCESS_TOKEN", "").strip()
    if not access_token or not os.path.exists(mp4_path):
        print("[Reel FB] Missing token or MP4 file. Skipping Reel upload.")
        return False

    vid_url = f"https://graph-video.facebook.com/v21.0/{page_id}/videos"
    try:
        with open(mp4_path, "rb") as vf:
            res = requests.post(
                vid_url,
                data={"title": title[:100], "description": description, "access_token": access_token},
                files={"source": vf},
                timeout=120
            )
        data = res.json()
        if res.status_code == 200 and "id" in data:
            print(f"[Reel FB] Successfully published daily 9:16 Reel! Video ID: {data['id']}")
            return True
        print(f"[Reel FB] Upload error ({res.status_code}): {data}")
        return False
    except Exception as e:
        print(f"[Reel FB] Request error: {e}")
        return False


def auto_generate_and_publish_daily_reel(notices, today_str, force=False):
    """
    Generates and publishes 1 daily 9:16 informative Reel covering ALL jobs listed on `today_str`
    with natural Indian male voiceover.
    """
    base_dir = os.path.dirname(CURRENT_DIR)
    out_mp4 = os.path.join(base_dir, "assets", "reels", f"daily_reel_{today_str}.mp4")
    if os.path.exists(out_mp4) and not force:
        print(f"[Reel] Daily Reel for {today_str} already generated ({out_mp4}).")
        return out_mp4

    todays_posts = _load_todays_posts(base_dir, today_str)
    job_list = todays_posts if todays_posts else notices[:5]

    mp4_path = generate_daily_briefing_reel(out_mp4, today_str, job_list)

    job_lines = "\n".join(
        f"📌 {j.get('title', '')[:85]} ({j.get('last_date', 'Check Portal')})"
        for j in job_list[:6]
    ) or "📌 Active Central, Railway, Banking & State Govt Recruitments"

    caption = f"""🚨 TODAY'S ALL GOVT JOB & EXAM UPDATES ({today_str})!

{job_lines}

👉 Full Details, Official PDFs, Apply Links & Daily 75-MCQ Mock Test:
🔗 https://karmasangbad.github.io/

💬 Follow KarmaSangbad & Tag a friend preparing for Govt Exams!

#GovtJobs #SarkariNaukri #JobAlert #SSC #RailwayJobs #BankJobs #WBPSC #DailyQuiz #KarmaSangbad #ReelsIndia"""

    publish_trending_reel_to_fb(mp4_path, f"Today's Govt Job Updates - {today_str}", caption)
    return mp4_path


if __name__ == "__main__":
    today = datetime.now().strftime("%Y-%m-%d")
    auto_generate_and_publish_daily_reel([], today, force=True)
