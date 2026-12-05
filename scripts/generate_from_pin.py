#!/usr/bin/env python3
"""
1-of-1 Pinterest-to-Asmbly Vision Generator (Zero Recycled Templates).

Given ANY unseen Pinterest pin image:
  1. Sends the Pinterest pin image + brand/facts.json + brand/tokens.json +
     strict Asmbly editorial rules to Gemini Vision (GEMINI_API_KEY).
  2. Receives bespoke 1-of-1 HTML/CSS/SVG + caption copying ONLY the pin's
     visual structure while stripping 100% of original branding.
  3. Renders at 2x Retina (2160x2700) via scripts/render.py --strict (>=28px
     mobile text floor, real Asmbly SVG logo, zero fake carousel cues).
  4. Runs Visual Self-QA comparing the rendered PNG against the Pinterest pin
     and auto-fixes any layout, centering, legibility, or surface flaw.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
BRAND_DIR = PROJECT_ROOT / "brand"
OUTPUT_DIR = PROJECT_ROOT / "output"

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-pro")


def strip_dashes(text: str) -> str:
    text = text.replace("—", ", ").replace("–", ", ")
    text = re.sub(r"\s+-\s+", ", ", text)
    return text


def encode_image(path: Path) -> tuple[str, str]:
    mime, _ = mimetypes.guess_type(str(path))
    if not mime:
        mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return mime, b64


def call_gemini(api_key: str, parts: list[dict], model: str = DEFAULT_MODEL, json_mode: bool = True) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload: dict = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0.65},
    }
    if json_mode:
        payload["generationConfig"]["responseMimeType"] = "application/json"

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "asmbly-social-creator/2.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"Gemini API HTTP {exc.code}: {body[:600]}") from exc

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {json.dumps(data)[:600]}")
    text_parts = [p.get("text", "") for p in candidates[0].get("content", {}).get("parts", []) if "text" in p]
    return "\n".join(text_parts).strip()


def parse_json_response(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def build_generation_prompt(facts: dict, tokens: dict, seen_slugs: list[str], feedback: str = "") -> str:
    extra = f"\n\nPREVIOUS ATTEMPT FAILED QA — FIX EVERY ISSUE BELOW:\n{feedback}\n" if feedback else ""
    return f"""You are an elite Swiss/editorial graphic designer creating ONE bespoke 4:5 (1080x1350px) single-image social media graphic for Asmbly (asmbly.space).

STUDY THE ATTACHED PINTEREST REFERENCE IMAGE CAREFULLY.
Your job is to faithfully copy the REFERENCE IMAGE'S visual architecture, composition, layout rhythm, whitespace ratio, focal object, and visual tension — while stripping 100% of its original branding, copy, logos, and colors — and rebuilding it strictly in Asmbly's real design identity.

NON-NEGOTIABLE RULES:
1. Exact viewport: `html, body {{ width: 1080px; height: 1350px; overflow: hidden; margin: 0; padding: 0; }}`
2. Real Asmbly logo: You MUST include `{{{{ASMBLY_LOGO_SVG}}}}` (inherits CSS `color`) or `{{{{ASMBLY_ICON_SVG}}}}` (royal-blue rounded badge) inside a sized container (>= 28px x 28px). NEVER draw or trace a fake logo.
3. Font: Use `'Inter', ui-sans-serif, system-ui, sans-serif` (auto-injected locally by render.py).
4. TRUE MOBILE LEGIBILITY (>= 28px HARD FLOOR): Because 1080px shrinks to ~375px on phones, EVERY visible text element (including eyebrows, footers, badges, sub-labels, and pills) MUST be `>= 28px`. Headlines should be `64px-96px` (or `140px+` for single-word display). `render.py --strict` rejects anything `< 28px`.
5. BRIGHT, CRISP EDITORIAL SURFACES: Prefer warm cream (`#faf9f7`), cool stone (`#eceef1`/`#f4f6f9`), pure white (`#ffffff`), or vibrant Asmbly royal blue (`#266df0`) and 5E `oklch` accents (`oklch(0.8 0.15 80)`, `oklch(0.74 0.14 155)`, `oklch(0.72 0.14 250)`, `oklch(0.72 0.13 295)`, `oklch(0.72 0.13 22)`). Avoid dull/muddy flat dark-navy full-bleed canvases (`#0f1a26` is great as crisp ink or solid cut-out blocks on light canvases, not as a muddy background).
6. OPTICAL VERTICAL CENTERING: Never let content drift awkwardly to the top leaving a dead empty void at the bottom. Center the focal composition cleanly.
7. SINGLE-IMAGE POST — ZERO FAKE CAROUSEL CUES: Even if the reference pin was a carousel cover, NEVER add multi-segment progress bars, pagination dots, "SWIPE" labels, or trailing `→` arrows.
8. ONE SCROLL-STOPPING HUMAN IDEA (12-35 words max on the graphic): Pick a fresh angle from `content_pillars` not already covered in recent slugs ({', '.join(seen_slugs[-10:])}). Do NOT repeatedly hover around the "5E" framework or lesson timers — rotate across offline classrooms, local/global curriculums, self-keeping attendance & progress records, classroom delivery, printable worksheets, teacher life, school support over surveillance (Logbook, Coming soon), early learner help (Desk, Coming soon), and Asmbly's 2020 origin story. Never make boring generic bar charts or KPI strips.
9. VERIFIED FACTS ONLY: Ground 100% of claims in `facts.json` below. Never use em-dashes (`—`), en-dashes (`–`), or spaced dashes (` - `) in the graphic or caption. Always label Desk and Logbook as `Coming soon` if mentioned.
10. Mark any decorative full-bleed backgrounds/overlays with `data-bleed="true"`. Keep all text at least `56px` inside canvas edges.

BRAND FACTS:
{json.dumps(facts, indent=2)}

BRAND TOKENS:
{json.dumps(tokens, indent=2)}
{extra}

Return strictly valid JSON with keys:
{{
  "slug": "short-kebab-case-slug",
  "html": "<!DOCTYPE html>...complete self-contained HTML...",
  "caption": "Plain, human 3-sentence caption grounded in facts.json, zero dashes, ending with: Try Planner free for 30 days at asmbly.space. plus 4-5 relevant hashtags."
}}
"""


def visual_self_qa(api_key: str, ref_path: Path, rendered_path: Path, model: str = DEFAULT_MODEL) -> dict:
    ref_mime, ref_b64 = encode_image(ref_path)
    out_mime, out_b64 = encode_image(rendered_path)
    prompt = """Compare Image 1 (the Pinterest layout inspiration) and Image 2 (the rendered Asmbly graphic).
Be brutally honest and inspect Image 2 against EVERY gate:
1. Reference structure fidelity: Does Image 2 genuinely adapt the cool visual architecture of Image 1 (not a generic corporate chart)?
2. Surface quality: Is the surface crisp, bright, or vibrant (no muddy dark-on-dark navy look)?
3. Optical vertical centering: Is the focal composition well balanced vertically (not crammed to the top with a dead void at the bottom)?
4. Mobile legibility: Is EVERY single piece of text comfortably large and legible at phone scale?
5. Zero fake carousel cues: No progress bars, no dot indicators, no "SWIPE", no trailing swipe arrow?
6. Clean layout: Zero overlapping text, zero clipped edges, crisp Asmbly logo, zero residue from Image 1's original branding?

Return strictly valid JSON:
{
  "approved": true or false,
  "issues": ["list concrete visual issues to fix, or empty list if approved"]
}"""
    raw = call_gemini(
        api_key,
        [
            {"text": prompt},
            {"inlineData": {"mimeType": ref_mime, "data": ref_b64}},
            {"inlineData": {"mimeType": out_mime, "data": out_b64}},
        ],
        model=model,
        json_mode=True,
    )
    return parse_json_response(raw)


def render_strict(html_code: str, caption_text: str, slug: str, date_str: str, out_dir: Path) -> tuple[int, dict]:
    with tempfile.TemporaryDirectory() as td:
        html_file = Path(td) / f"{slug}.html"
        cap_file = Path(td) / f"{slug}.txt"
        html_file.write_text(html_code, encoding="utf-8")
        cap_file.write_text(strip_dashes(caption_text).strip() + "\n", encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_DIR / "render.py"),
                "--html",
                str(html_file),
                "--ratio",
                "4:5",
                "--slug",
                slug,
                "--date",
                date_str,
                "--out-dir",
                str(out_dir),
                "--caption-file",
                str(cap_file),
                "--strict",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    parsed = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"raw": proc.stdout, "stderr": proc.stderr}
    return proc.returncode, parsed


def generate_from_pin(
    pin_image: Path,
    out_dir: Path,
    date_str: str,
    api_key: str,
    seen_slugs: list[str],
    max_attempts: int = 3,
    model: str = DEFAULT_MODEL,
) -> dict:
    facts = json.loads((BRAND_DIR / "facts.json").read_text(encoding="utf-8"))
    tokens = json.loads((BRAND_DIR / "tokens.json").read_text(encoding="utf-8"))
    ref_mime, ref_b64 = encode_image(pin_image)

    feedback = ""
    last_render: dict = {}
    for attempt in range(1, max_attempts + 1):
        prompt = build_generation_prompt(facts, tokens, seen_slugs, feedback=feedback)
        raw = call_gemini(
            api_key,
            [
                {"text": prompt},
                {"inlineData": {"mimeType": ref_mime, "data": ref_b64}},
            ],
            model=model,
            json_mode=True,
        )
        gen = parse_json_response(raw)
        slug = re.sub(r"[^a-z0-9-]+", "-", str(gen.get("slug", "pinterest-post")).lower()).strip("-") or "pinterest-post"
        html_code = str(gen["html"])
        caption = strip_dashes(str(gen["caption"])).strip()

        rc, render_res = render_strict(html_code, caption, slug, date_str, out_dir)
        last_render = render_res
        if rc != 0 or not (render_res.get("qa") or {}).get("ok"):
            issues = (render_res.get("qa") or {}).get("issues") or [str(render_res)]
            feedback = f"Attempt {attempt} failed DOM QA: {json.dumps(issues)}"
            continue

        qa_verdict = visual_self_qa(api_key, pin_image, Path(render_res["png_path"]), model=model)
        if qa_verdict.get("approved"):
            return {
                "ok": True,
                "attempts": attempt,
                "slug": slug,
                "png_path": render_res["png_path"],
                "caption_path": render_res["caption_path"],
                "dom_qa": render_res["qa"],
                "visual_qa": qa_verdict,
            }
        feedback = f"Attempt {attempt} failed Visual Self-QA: {json.dumps(qa_verdict.get('issues', []))}"

    raise RuntimeError(f"Failed to pass DOM + Visual QA after {max_attempts} attempts. Last feedback: {feedback} | Last render: {last_render}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a 1-of-1 Asmbly social post from an unseen Pinterest pin image.")
    parser.add_argument("--pin-image", required=True, type=Path, help="Path to downloaded Pinterest pin image")
    parser.add_argument("--out-dir", type=Path, default=OUTPUT_DIR, help="Output directory")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Date prefix YYYY-MM-DD")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Gemini Vision model name")
    parser.add_argument("--max-attempts", type=int, default=3, help="Max self-healing QA attempts")
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print(json.dumps({"ok": False, "error": "Missing GEMINI_API_KEY environment variable"}, indent=2))
        return 1

    seen = json.loads((PROJECT_ROOT / "seen.json").read_text(encoding="utf-8"))
    seen_slugs = [str(p.get("slug", "")) for p in seen.get("used_pins", [])]
    res = generate_from_pin(
        pin_image=args.pin_image,
        out_dir=args.out_dir,
        date_str=args.date,
        api_key=api_key,
        seen_slugs=seen_slugs,
        max_attempts=args.max_attempts,
        model=args.model,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
