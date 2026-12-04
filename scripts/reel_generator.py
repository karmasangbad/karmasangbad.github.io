import os
import sys
import asyncio
import tempfile
import subprocess
import requests
import edge_tts

# Ensure scripts directory is importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from fb_publisher import find_browser_executable


def _render_slide_png(browser_bin, slide, out_png):
    """Renders a single 1080x1920 (9:16) Reel slide respecting Meta safe zones."""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@700;800;900&family=Inter:wght@600;700;800&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 1080px;
    height: 1920px;
    overflow: hidden;
    font-family: 'Poppins', 'Inter', sans-serif;
    background: {slide['bg']};
    color: #ffffff;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 280px 80px 440px 80px;
    position: relative;
  }}
  .brand-top {{
    position: absolute;
    top: 210px;
    left: 80px;
    right: 80px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-pill {{
    background: rgba(16, 185, 129, 0.25);
    border: 2px solid #34d399;
    padding: 10px 26px;
    border-radius: 40px;
    font-size: 26px;
    font-weight: 800;
    color: #a7f3d0;
  }}
  .live-pill {{
    background: #dc2626;
    padding: 10px 26px;
    border-radius: 40px;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 1px;
  }}
  .kicker {{
    background: {slide['accent']};
    color: #0f172a;
    padding: 14px 34px;
    border-radius: 16px;
    font-size: 32px;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 42px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.35);
  }}
  .headline {{
    font-size: 72px;
    font-weight: 900;
    line-height: 1.2;
    color: #ffffff;
    text-shadow: 0 6px 24px rgba(0,0,0,0.6);
    margin-bottom: 44px;
    word-wrap: break-word;
  }}
  .subcard {{
    background: rgba(255,255,255,0.12);
    border: 2px solid rgba(255,255,255,0.28);
    border-radius: 28px;
    padding: 36px 42px;
    width: 100%;
    font-size: 40px;
    font-weight: 700;
    line-height: 1.4;
    color: #fef08a;
  }}
  .footer-cta {{
    position: absolute;
    bottom: 340px;
    left: 80px;
    right: 80px;
    background: linear-gradient(90deg, #10b981 0%, #059669 100%);
    padding: 22px 36px;
    border-radius: 20px;
    font-size: 32px;
    font-weight: 800;
    box-shadow: 0 10px 30px rgba(16,185,129,0.45);
  }}
</style>
</head>
<body>
  <div class="brand-top">
    <div class="brand-pill">💼 KarmaSangbad</div>
    <div class="live-pill">🔥 TRENDING NEWS</div>
  </div>
  <div class="kicker">{slide['kicker']}</div>
  <div class="headline">{slide['headline']}</div>
  <div class="subcard">{slide['sub']}</div>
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
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=True)
    finally:
        if os.path.exists(html_path):
            os.remove(html_path)


async def _tts_segment(text, out_mp3, voice="en-IN-PrabhatNeural", pitch="-12Hz", rate="-6%"):
    communicate = edge_tts.Communicate(text=text, voice=voice, pitch=pitch, rate=rate)
    await communicate.save(out_mp3)


def _get_audio_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return max(2.5, float(res.stdout.strip() or 4.0))


def generate_trending_reel(
    output_mp4="assets/reels/trending_reel_group_d_06_12_2026.mp4",
    date_label="06/12/2026",
    post_name="Group-D Staff Recruitment",
    qualification="Madhyamik / 10th High School Pass"
):
    """
    Generates a 9:16 (1080x1920) Facebook Reel MP4 with an Indian heavy male voice
    (en-IN-PrabhatNeural, -12Hz pitch) and synced animated 9:16 slides.
    """
    browser_bin = find_browser_executable()
    if not browser_bin:
        raise RuntimeError("Edge/Chrome executable not found for rendering 9:16 Reel slides.")

    base_dir = os.path.dirname(CURRENT_DIR)
    if not os.path.isabs(output_mp4):
        output_mp4 = os.path.join(base_dir, output_mp4)
    os.makedirs(os.path.dirname(output_mp4), exist_ok=True)

    slides = [
        {
            "kicker": "🚨 BREAKING GOVT JOB ALERT",
            "headline": f"New Recruitment Coming on {date_label}!",
            "sub": "Get your documents ready now — big upcoming opportunity!",
            "cta": "👀 Watch till the end for full eligibility!",
            "bg": "linear-gradient(160deg, #1e1b4b 0%, #312e81 50%, #0f172a 100%)",
            "accent": "#fbbf24",
            "voice_text": f"Attention job seekers! A big new government recruitment notification is coming on {date_label}."
        },
        {
            "kicker": "📌 POST & QUALIFICATION",
            "headline": f"Post: {post_name}",
            "sub": f"🎓 Minimum Qualification: {qualification}",
            "cta": "🔥 10th Pass Candidates Can Apply!",
            "bg": "linear-gradient(160deg, #064e3b 0%, #065f46 50%, #0f172a 100%)",
            "accent": "#34d399",
            "voice_text": f"The recruitment is for {post_name}, and the minimum qualification required is just {qualification}."
        },
        {
            "kicker": "📝 SAVE THE DATE",
            "headline": f"Mark Your Calendar: {date_label}",
            "sub": "Keep Aadhaar, Marksheet, Photo & Caste Certificate ready!",
            "cta": "📲 Share this Reel with friends!",
            "bg": "linear-gradient(160deg, #4c1d95 0%, #1e293b 60%, #0f172a 100%)",
            "accent": "#f472b6",
            "voice_text": f"Mark your calendar for {date_label}. Keep your Madhyamik marksheet, photo, and identity documents ready."
        },
        {
            "kicker": "🌐 OFFICIAL UPDATES & MOCK TEST",
            "headline": "Visit karmasangbad.github.io",
            "sub": "Daily Govt Job Alerts + Free 50-MCQ Practice Quiz!",
            "cta": "👍 Follow KarmaSangbad & Check Bio Link!",
            "bg": "linear-gradient(160deg, #0f172a 0%, #064e3b 55%, #022c22 100%)",
            "accent": "#fef08a",
            "voice_text": "Follow KarmaSangbad on Facebook and visit karmasangbad dot github dot io for the official apply link and daily fifty MCQ mock tests."
        }
    ]

    tmp_dir = tempfile.mkdtemp(prefix="ks_reel_")
    segment_videos = []

    try:
        for idx, slide in enumerate(slides):
            png_path = os.path.join(tmp_dir, f"slide_{idx}.png")
            mp3_path = os.path.join(tmp_dir, f"voice_{idx}.mp3")
            seg_mp4 = os.path.join(tmp_dir, f"seg_{idx}.mp4")

            _render_slide_png(browser_bin, slide, png_path)
            asyncio.run(_tts_segment(slide["voice_text"], mp3_path))
            dur = _get_audio_duration(mp3_path) + 0.35

            # Render crisp 1080x1920 30fps segment with synced Indian heavy male voiceover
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

        concat_cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", concat_list,
            "-c", "copy",
            output_mp4
        ]
        subprocess.run(concat_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        print(f"[Reel] Successfully generated 9:16 Reel MP4: {output_mp4}")
        return output_mp4

    finally:
        # Clean up temp files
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


def auto_generate_and_publish_daily_reel(notices, today_str):
    """
    Generates and publishes 1 daily 9:16 Trending News Reel (Indian heavy male voice)
    for the top trending recruitment/scheme notice of `today_str`, once per day.
    """
    base_dir = os.path.dirname(CURRENT_DIR)
    out_mp4 = os.path.join(base_dir, "assets", "reels", f"daily_reel_{today_str}.mp4")
    if os.path.exists(out_mp4):
        print(f"[Reel] Daily Reel for {today_str} already generated ({out_mp4}).")
        return out_mp4

    # Pick top trending notice (prefer active recruitment / schemes / SSC / RRB / WBPSC / BHARSHA)
    top_notice = None
    priority_kw = ["recruitment", "bharsha", "yuba", "apprentice", "constable", "group", "cgl", "chsl", "po", "sbi"]
    for n in notices:
        if any(k in n.get("title", "").lower() for k in priority_kw):
            top_notice = n
            break
    if not top_notice and notices:
        top_notice = notices[0]

    if top_notice:
        post_name = top_notice.get("title", "All India Govt Job Recruitment")[:90]
        qual = top_notice.get("qualification") or "Check Official Notification"
        last_date = top_notice.get("last_date") or today_str
        dept = top_notice.get("department", "Government of India")
    else:
        post_name = "Daily Govt Jobs & 50-MCQ Practice Mock Test"
        qual = "10th / 12th / Graduate Aspirants"
        last_date = today_str
        dept = "KarmaSangbad Portal"

    mp4_path = generate_trending_reel(
        output_mp4=out_mp4,
        date_label=last_date,
        post_name=post_name,
        qualification=qual
    )

    caption = f"""🚨 TOP TRENDING GOVT JOB & EXAM ALERT ({today_str})!

📌 {post_name}
🏛️ Organization: {dept}
🎓 Qualification: {qual}
🗓️ Important Date / Status: {last_date}

👉 Full Official PDF, Apply Link & Today's Daily 50-MCQ Mock Test:
🔗 https://karmasangbad.github.io/

💬 Follow KarmaSangbad & Tag a friend preparing for Govt Exams!

#GovtJobs #SarkariNaukri #JobAlert #SSC #RailwayJobs #BankJobs #WBPSC #DailyQuiz #KarmaSangbad #ReelsIndia"""

    publish_trending_reel_to_fb(mp4_path, post_name, caption)
    return mp4_path


if __name__ == "__main__":
    generate_trending_reel()
