#!/usr/bin/env python3
"""
Asmbly Official Education Quote System Renderer (2x Retina 4:5).

Produces Asmbly's locked-in signature Education Quote format:
  - Warm studio off-white (#faf9f7) with subtle 48px graph grid
  - Rotating curated Asmbly backdrop color block (royal, gold, mint, sky, coral)
  - Real high-contrast B&W cutout portrait breaking cleanly above the color block
    (automatically extracts transparent PNG if given a #00FF00 chroma-key image)
  - Tight inline text-hugging ink highlight lines (zero dead box overhang)
  - Airy Inter Light author attribution + understated centered Asmbly signature
"""

from __future__ import annotations

import argparse
import datetime as dt
import html as html_lib
import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from render import render_asset  # noqa: E402

ACCENTS: dict[str, tuple[str, str]] = {
    # name -> (card_bg, quote_glyph_color)
    "royal": ("#266df0", "#266df0"),
    "gold": ("#f3cd56", "#d9a411"),
    "mint": ("oklch(0.84 0.13 155)", "#249964"),
    "sky": ("#9ec2ff", "#266df0"),
    "coral": ("oklch(0.76 0.13 24)", "#d9573b"),
}


def extract_chroma_bw_cutout(src_path: Path, dst_png: Path) -> Path:
    """Convert a #00FF00 chroma-keyed monochrome portrait into a spill-free transparent RGBA PNG."""
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    src = im.tobytes()
    out = bytearray(w * h * 4)

    for i in range(w * h):
        s = i * 3
        d = i * 4
        r, g, b = src[s], src[s + 1], src[s + 2]
        rb_max = r if r > b else b
        g_ex = g - rb_max
        if g_ex <= 10:
            a = 255
        elif g_ex >= 122:
            a = 0
        else:
            a = int(255 * (1.0 - (g_ex - 10) / 112.0))
        luma = int(0.55 * r + 0.45 * b)
        luma = int(max(0, min(255, (luma - 8) * 255 / 240)))
        out[d] = luma
        out[d + 1] = luma
        out[d + 2] = luma
        out[d + 3] = a

    out_im = Image.frombytes("RGBA", (w, h), bytes(out))
    bbox = out_im.getbbox()
    if bbox:
        out_im = out_im.crop((bbox[0], bbox[1], bbox[2], h))
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(dst_png, format="PNG")
    return dst_png


def validate_uncropped_shoulders(cutout_path: Path) -> list[str]:
    """Detect flat vertical shoulder/arm cuts on the left or right edge of a portrait cutout.

    Returns a list of QA issue strings; empty list means shoulders are naturally uncropped.
    """
    im = Image.open(cutout_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    if w < 10 or h < 10:
        return ["Portrait cutout is too small."]
    alpha = im.getchannel("A")
    px = alpha.load()

    def max_vertical_run(col_x: int) -> int:
        best = cur = 0
        for y in range(h):
            if px[col_x, y] > 40:
                cur += 1
                if cur > best:
                    best = cur
            else:
                cur = 0
        return best

    issues: list[str] = []
    threshold = max(48, int(h * 0.12))
    left_run = max(max_vertical_run(0), max_vertical_run(1), max_vertical_run(2))
    right_run = max(max_vertical_run(w - 1), max_vertical_run(w - 2), max_vertical_run(w - 3))
    if left_run >= threshold:
        issues.append(
            f"Left shoulder/arm appears flat-cropped ({left_run}px vertical wall / {h}px height). "
            "Outpaint left shoulder with AI before cutting out."
        )
    if right_run >= threshold:
        issues.append(
            f"Right shoulder/arm appears flat-cropped ({right_run}px vertical wall / {h}px height). "
            "Outpaint right shoulder with AI before cutting out."
        )
    return issues


def build_quote_html(
    portrait_uri: str,
    quote_lines: list[str],
    author: str,
    role: str,
    accent: str = "royal",
    font_size_px: int = 51,
    portrait_height_px: int = 604,
) -> str:
    card_bg, glyph_color = ACCENTS.get(accent, ACCENTS["royal"])
    lines_html = "\n        ".join(
        f'<span class="q-line">{html_lib.escape(line.strip())}</span>'
        for line in quote_lines
        if line.strip()
    )
    role_html = f'<div class="author-role">{html_lib.escape(role.strip())}</div>' if role.strip() else ""

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=1080, initial-scale=1" />
  <title>Asmbly Quotes — {html_lib.escape(author)}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 1080px;
      height: 1350px;
      overflow: hidden;
      background: #faf9f7;
      color: #0f1b26;
      font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
      -webkit-font-smoothing: antialiased;
    }}

    .canvas {{
      position: relative;
      width: 1080px;
      height: 1350px;
      background-color: #faf9f7;
      background-image:
        linear-gradient(to right, rgba(15, 27, 38, 0.032) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(15, 27, 38, 0.032) 1px, transparent 1px);
      background-size: 48px 48px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 80px 88px 72px;
    }}

    .main-block {{
      position: relative;
      width: 100%;
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}

    .quote-glyph {{
      position: absolute;
      left: -24px;
      top: 30px;
      z-index: 6;
      pointer-events: none;
    }}

    .portrait-stage {{
      position: relative;
      width: 100%;
      height: 616px;
      margin-bottom: -16px;
    }}

    .color-card {{
      position: absolute;
      left: 30px;
      right: 0;
      bottom: 0;
      height: 486px;
      background: {card_bg};
      border-radius: 26px 26px 0 0;
      z-index: 1;
    }}

    .portrait-img {{
      position: absolute;
      left: 52%;
      bottom: 0;
      transform: translateX(-50%);
      height: {int(portrait_height_px)}px;
      width: auto;
      display: block;
      z-index: 3;
      pointer-events: none;
    }}

    .quote-lines {{
      position: relative;
      z-index: 6;
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 0;
    }}

    .q-line {{
      display: inline-block;
      background: #0f1b26;
      color: #ffffff;
      font-size: {int(font_size_px)}px;
      font-weight: 600;
      line-height: 1.18;
      letter-spacing: -0.028em;
      padding: 11px 28px 13px;
      white-space: nowrap;
    }}

    .q-line:first-child {{ padding-top: 22px; }}
    .q-line:last-child {{ padding-bottom: 22px; }}

    .attribution {{
      margin-top: 28px;
      padding-left: 4px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .author-name {{
      font-size: 46px;
      font-weight: 300;
      line-height: 1.1;
      letter-spacing: -0.03em;
      color: #0f1b26;
    }}

    .author-role {{
      font-size: 28px;
      font-weight: 400;
      line-height: 1.25;
      letter-spacing: -0.01em;
      color: #6b7785;
    }}

    .brand-sig {{
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      padding-top: 18px;
      color: #0f1b26;
    }}

    .brand-icon {{
      width: 32px;
      height: 32px;
      flex: 0 0 32px;
    }}

    .brand-word {{
      font-size: 30px;
      font-weight: 600;
      letter-spacing: -0.03em;
      color: #0f1b26;
    }}
  </style>
</head>
<body>
  <div class="canvas">
    <main class="main-block">
      <svg class="quote-glyph" width="82" height="66" viewBox="0 0 84 68" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <path d="M0 68V35.5C0 15.8 11.4 3.6 32 0L36.2 11.6C24.4 14.8 19.6 22 19.2 33.4H35V68H0ZM47.8 68V35.5C47.8 15.8 59.2 3.6 79.8 0L84 11.6C72.2 14.8 67.4 22 67 33.4H82.8V68H47.8Z" fill="{glyph_color}"/>
      </svg>

      <div class="portrait-stage">
        <div class="color-card" aria-hidden="true"></div>
        <img class="portrait-img" src="{portrait_uri}" alt="{html_lib.escape(author)}" />
      </div>

      <div class="quote-lines">
        {lines_html}
      </div>

      <div class="attribution">
        <div class="author-name">{html_lib.escape(author)}</div>
        {role_html}
      </div>
    </main>

    <footer class="brand-sig">
      <div class="brand-icon">{{{{ASMBLY_LOGO_SVG}}}}</div>
      <span class="brand-word">Asmbly</span>
    </footer>
  </div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render an Asmbly Education Quote post (2x Retina 4:5).")
    parser.add_argument("--portrait", type=Path, help="Path to transparent RGBA B&W portrait PNG")
    parser.add_argument("--portrait-key", type=Path, help="Path to #00FF00 chroma-key B&W portrait JPG/PNG (auto-matted)")
    parser.add_argument("--line", action="append", required=True, help="Quote line (pass multiple --line flags for clean line breaks)")
    parser.add_argument("--author", required=True, help="Person's name")
    parser.add_argument("--role", default="", help="Short subtitle/role")
    parser.add_argument("--accent", choices=list(ACCENTS.keys()), default="royal", help="Curated Asmbly backdrop color")
    parser.add_argument("--font-size", type=int, default=51, help="Quote line font size in px (default: 51)")
    parser.add_argument("--portrait-height", type=int, default=604, help="Portrait height in px (default: 604)")
    parser.add_argument("--slug", required=True, help="Output filename slug")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD date prefix")
    parser.add_argument("--caption-file", type=Path, default=None, help="Optional caption .txt file")
    parser.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "output")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on QA failure")
    args = parser.parse_args()

    if not args.portrait and not args.portrait_key:
        raise SystemExit("Provide either --portrait (transparent PNG) or --portrait-key (#00FF00 chroma-key image).")

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        if args.portrait_key:
            cutout = extract_chroma_bw_cutout(args.portrait_key.resolve(), td_path / "cutout.png")
        else:
            cutout = args.portrait.resolve()

        shoulder_issues = validate_uncropped_shoulders(cutout)

        html_doc = build_quote_html(
            portrait_uri=cutout.as_uri(),
            quote_lines=args.line,
            author=args.author,
            role=args.role,
            accent=args.accent,
            font_size_px=args.font_size,
            portrait_height_px=args.portrait_height,
        )
        tmp_html = td_path / "quote.html"
        tmp_html.write_text(html_doc, encoding="utf-8")
        caption = args.caption_file.read_text(encoding="utf-8") if args.caption_file else None
        res = render_asset(
            html_path=tmp_html,
            ratio="4:5",
            slug=args.slug,
            date_str=args.date,
            brand_dir=PROJECT_ROOT / "brand",
            out_dir=args.out_dir,
            scale=2,
            caption=caption,
        )
        if shoulder_issues:
            res["qa"]["issues"].extend(shoulder_issues)
            res["qa"]["ok"] = False

    print(json.dumps(res, indent=2))
    if args.strict and not res["qa"]["ok"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
