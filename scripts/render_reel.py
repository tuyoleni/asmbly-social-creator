#!/usr/bin/env python3
"""
Unified Asmbly Reel Renderer (Motion Design + Safe-Zone QA + 50% Background Audio + MP4 Export).

Renders a deterministic 9:16 (1080x1920, 30fps) HTML/CSS/SVG motion timeline
(`*.reel.html` defining `window.__setTime(t)` where t is in seconds), injects
local `Inter-Variable.woff2` and unmodified `brand/asmbly.svg` / `brand/asmbly-icon.svg`,
runs Instagram Reels safe-zone & legibility QA across keyframes, saves a 6-frame
QA contact sheet + crisp cover thumbnail, mixes warm background music at 50% volume
via `scripts/audio.py`, and encodes a social-ready H.264/AAC MP4.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

sys.path.insert(0, str(SCRIPT_DIR))
from audio import build_background_audio  # noqa: E402
from render import find_chrome_executable, prepare_html  # noqa: E402

REEL_WIDTH = 1080
REEL_HEIGHT = 1920

# Exact Instagram Reels safe-area audit (1080x1920; Grid 3:4 = y 240..1680):
#   - Top >= 250px clear (status bar + Reels header)
#   - Bottom <= 1500px (420px clear for username/caption/audio pill)
#   - Left >= 80px clear (edge crop on tall phones)
#   - Right <= 900px in lower half (y > 960, clears like/comment/share rail), <= 1000px in upper half
REEL_QA_JS = """
({ width, height }) => {
  const issues = [];
  const warnings = [];
  const minFontPx = 30;

  const logos = Array.from(document.querySelectorAll('svg[data-asmbly-logo="true"]'));
  if (logos.length === 0) {
    issues.push('Missing real local Asmbly SVG logo ({{ASMBLY_LOGO_SVG}} or {{ASMBLY_ICON_SVG}}).');
  }

  for (const el of document.querySelectorAll('*')) {
    if (el.closest('[data-bleed="true"]') || el.dataset.bleed === 'true') continue;
    const tag = el.tagName.toLowerCase();
    if (['html', 'head', 'body', 'style', 'script', 'svg', 'path', 'g', 'defs', 'line', 'circle', 'rect'].includes(tag)) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.08) continue;

    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) continue;

    const hasDirectText = Array.from(el.childNodes).some(
      n => n.nodeType === Node.TEXT_NODE && n.nodeValue.trim().length > 0
    );
    if (!hasDirectText) continue;

    const txt = el.textContent.trim();
    const fontSize = parseFloat(cs.fontSize || '0');
    if (fontSize > 0 && fontSize < minFontPx) {
      issues.push(`Reel text too small (<${minFontPx}px): "${txt.slice(0, 36)}" = ${Math.round(fontSize)}px`);
    }
    const maxRight = rect.bottom > 960 ? 900 : 1000;
    if (rect.left < 76 || rect.right > maxRight || rect.top < 245 || rect.bottom > 1505) {
      issues.push(`Outside Instagram Reels safe area ("${txt.slice(0, 30)}"): l=${Math.round(rect.left)} t=${Math.round(rect.top)} r=${Math.round(rect.right)} b=${Math.round(rect.bottom)} (allowed x:80..${maxRight}, y:250..1500)`);
    }
  }

  return {
    ok: issues.length === 0,
    issues: [...new Set(issues)].slice(0, 8),
    warnings: [...new Set(warnings)].slice(0, 8),
  };
}
"""


def build_contact_sheet(still_paths: list[Path], out_path: Path) -> Path:
    imgs = [Image.open(p).convert("RGB") for p in still_paths]
    cols = 3
    rows = (len(imgs) + cols - 1) // cols
    tw, th = 360, 640
    pad = 16
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (242, 244, 247))
    for idx, im in enumerate(imgs):
        r, c = divmod(idx, cols)
        resized = im.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(resized, (pad + c * (tw + pad), pad + r * (th + pad)))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def render_reel(
    html_path: Path,
    slug: str,
    date_str: str,
    duration_sec: float,
    fps: int,
    music_volume: float,
    audio_style: str,
    audio_track: Path | None,
    brand_dir: Path,
    out_dir: Path,
    caption: str | None = None,
    thumb_time: float = 1.2,
    stills_only: bool = False,
) -> dict:
    raw_html = html_path.read_text(encoding="utf-8")
    prepared_html = prepare_html(raw_html, brand_dir)

    out_dir.mkdir(parents=True, exist_ok=True)
    clean_slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-")
    mp4_path = out_dir / f"{date_str}-{clean_slug}.mp4"
    thumb_path = out_dir / f"{date_str}-{clean_slug}-thumb.jpg"
    sheet_path = out_dir / f"{date_str}-{clean_slug}-sheet.png"
    txt_path = out_dir / f"{date_str}-{clean_slug}.txt"

    chrome_exec = find_chrome_executable()
    total_frames = int(round(duration_sec * fps))
    qa_times = [round(duration_sec * f, 2) for f in (0.08, 0.24, 0.42, 0.60, 0.78, 0.94)]

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        tmp_html = td_path / "reel.html"
        tmp_html.write_text(prepared_html, encoding="utf-8")

        qa_reports = []
        still_paths = []
        all_issues: list[str] = []

        with sync_playwright() as p:
            launch_kwargs: dict = {
                "headless": True,
                "args": ["--no-sandbox", "--disable-gpu", "--font-render-hinting=none"],
            }
            if chrome_exec:
                launch_kwargs["executable_path"] = chrome_exec

            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(
                viewport={"width": REEL_WIDTH, "height": REEL_HEIGHT},
                device_scale_factor=1,
            )
            page = context.new_page()
            page.goto(tmp_html.as_uri(), wait_until="load", timeout=30000)
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(150)

            has_stepper = page.evaluate("() => typeof window.__setTime === 'function'")
            if not has_stepper:
                browser.close()
                raise RuntimeError("Reel HTML must define window.__setTime(seconds) for deterministic 30fps rendering.")

            # 1. Capture 6 QA stills & run Reel safe-zone QA
            for idx, t_sec in enumerate(qa_times):
                page.evaluate("(t) => window.__setTime(t)", t_sec)
                qa = page.evaluate(REEL_QA_JS, {"width": REEL_WIDTH, "height": REEL_HEIGHT})
                qa_reports.append({"t": t_sec, **qa})
                all_issues.extend(qa.get("issues", []))
                still_file = td_path / f"still_{idx}.png"
                page.screenshot(path=str(still_file), type="png")
                still_paths.append(still_file)

            build_contact_sheet(still_paths, sheet_path)

            # 2. Capture crisp cover thumbnail at thumb_time
            page.evaluate("(t) => window.__setTime(t)", min(thumb_time, duration_sec - 0.1))
            thumb_png = td_path / "thumb.png"
            page.screenshot(path=str(thumb_png), type="png")
            Image.open(thumb_png).convert("RGB").save(thumb_path, format="JPEG", quality=92, optimize=True)

            if stills_only:
                browser.close()
                return {
                    "ok": len(all_issues) == 0,
                    "stills_only": True,
                    "contact_sheet": str(sheet_path),
                    "thumb_path": str(thumb_path),
                    "qa": {"ok": len(all_issues) == 0, "issues": list(dict.fromkeys(all_issues)), "frames": qa_reports},
                }

            # 3. Build 50%-volume background audio track (connected directly into pipeline!)
            audio_m4a = td_path / "bg_music.m4a"
            audio_info = build_background_audio(
                duration_sec=duration_sec,
                out_m4a=audio_m4a,
                music_volume=music_volume,
                track_path=audio_track,
                style=audio_style,
                seed_key=clean_slug,
            )

            # 4. Stream deterministic 30fps PNG frames straight into ffmpeg + mux with 50% background music
            ffmpeg_cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "-r",
                str(fps),
                "-i",
                "-",
                "-i",
                str(audio_m4a),
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                "-shortest",
                str(mp4_path),
            ]
            ff = subprocess.Popen(
                ffmpeg_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            assert ff.stdin is not None
            try:
                for frame_idx in range(total_frames):
                    t_sec = frame_idx / fps
                    page.evaluate("(t) => window.__setTime(t)", t_sec)
                    png_bytes = page.screenshot(type="png")
                    ff.stdin.write(png_bytes)
                ff.stdin.close()
                ff_err = ff.stderr.read() if ff.stderr else b""
                ff.wait(timeout=180)
            finally:
                browser.close()

            if ff.returncode != 0:
                raise RuntimeError(f"ffmpeg video encode failed: {ff_err.decode('utf-8', 'replace')[-800:]}")

    # 4b. Derive native 4:5 (1080x1350) LinkedIn feed video centered on the Reels safe area (y:200..1550)
    linkedin_mp4_path = out_dir / f"{date_str}-{clean_slug}-linkedin-4x5.mp4"
    li_cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(mp4_path),
        "-vf",
        "crop=1080:1350:0:200",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(linkedin_mp4_path),
    ]
    li_proc = subprocess.run(li_cmd, capture_output=True, text=True, check=False)
    if li_proc.returncode != 0:
        raise RuntimeError(f"ffmpeg LinkedIn 4:5 export failed: {li_proc.stderr[-600:]}")

    # 5. Verify encoded MP4 with ffprobe
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration,size",
            "-of",
            "json",
            str(mp4_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    probe_data = json.loads(probe.stdout)

    result = {
        "ok": len(all_issues) == 0,
        "mp4_path": str(mp4_path),
        "linkedin_mp4_path": str(linkedin_mp4_path),
        "instagram_dimensions": "1080x1920 (9:16)",
        "linkedin_dimensions": "1080x1350 (4:5)",
        "thumb_path": str(thumb_path),
        "contact_sheet": str(sheet_path),
        "duration_sec": duration_sec,
        "fps": fps,
        "audio": audio_info,
        "ffprobe": probe_data,
        "qa": {"ok": len(all_issues) == 0, "issues": list(dict.fromkeys(all_issues)), "frames": qa_reports},
    }
    if caption is not None:
        txt_path.write_text(caption.strip() + "\n", encoding="utf-8")
        result["caption_path"] = str(txt_path)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 1080x1920 30fps Asmbly Reel with 50% background music + QA.")
    parser.add_argument("--html", required=True, type=Path, help="Path to *.reel.html animation file")
    parser.add_argument("--slug", required=True, help="Output slug")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Date prefix YYYY-MM-DD")
    parser.add_argument("--duration", type=float, default=12.0, help="Reel duration in seconds (default: 12.0)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--music-volume", type=float, default=0.50, help="Background music volume 0.0-1.0 (default: 0.50 = 50%%)")
    parser.add_argument("--audio-style", choices=["calm_rhodes", "bright_studio"], default="calm_rhodes")
    parser.add_argument("--audio-track", type=Path, default=None, help="Optional custom background track path")
    parser.add_argument("--thumb-time", type=float, default=1.2, help="Timestamp in seconds for Reel cover thumbnail")
    parser.add_argument("--brand-dir", type=Path, default=PROJECT_ROOT / "brand")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "output")
    parser.add_argument("--caption-file", type=Path, default=None)
    parser.add_argument("--stills-only", action="store_true", help="Render 6-frame QA contact sheet only (fast visual QA)")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if Reel QA finds issues")
    args = parser.parse_args()

    caption_text = args.caption_file.read_text(encoding="utf-8") if args.caption_file else None
    res = render_reel(
        html_path=args.html,
        slug=args.slug,
        date_str=args.date,
        duration_sec=args.duration,
        fps=args.fps,
        music_volume=args.music_volume,
        audio_style=args.audio_style,
        audio_track=args.audio_track,
        brand_dir=args.brand_dir,
        out_dir=args.out_dir,
        caption=caption_text,
        thumb_time=args.thumb_time,
        stills_only=args.stills_only,
    )
    print(json.dumps(res, indent=2))
    if args.strict and not res["qa"]["ok"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
