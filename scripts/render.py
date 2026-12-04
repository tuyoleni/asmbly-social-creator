#!/usr/bin/env python3
"""
Asmbly Social Creator — Single Pixel-Exact Render Script.

Renders an HTML/CSS/SVG social graphic at exact aspect ratios (4:5, 9:16, 16:9)
and 2x Retina DPR via headless Playwright, injecting the real local Asmbly SVG
logo mark and local Inter variable font, running an automated DOM QA audit, and
writing:
  - output/<date>-<slug>.png
  - output/<date>-<slug>.txt  (if --caption or --caption-file is provided)
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

RATIO_PRESETS: dict[str, tuple[int, int, int]] = {
    "4:5": (1080, 1350, 56),
    "9:16": (1080, 1920, 64),
    "16:9": (1920, 1080, 56),
}

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent


def load_svg_inline(svg_path: Path, use_current_color: bool = False) -> str:
    if not svg_path.exists():
        raise FileNotFoundError(f"Missing real Asmbly SVG logo: {svg_path}")
    raw = svg_path.read_text(encoding="utf-8").strip()
    raw = re.sub(r"<\?xml[^>]*\?>\s*", "", raw, flags=re.IGNORECASE)
    if use_current_color:
        raw = re.sub(r'fill="#000000"', 'fill="currentColor"', raw, flags=re.IGNORECASE)
    raw = re.sub(
        r"<svg\b",
        '<svg data-asmbly-logo="true" style="display:block;width:100%;height:100%"',
        raw,
        count=1,
    )
    return raw


def build_font_style(brand_dir: Path) -> str:
    font_path = brand_dir / "fonts" / "Inter-Variable.woff2"
    if not font_path.exists():
        return ""
    b64 = base64.b64encode(font_path.read_bytes()).decode("ascii")
    return (
        "<style data-asmbly-injected-font=\"true\">\n"
        "@font-face {\n"
        "  font-family: 'Inter';\n"
        "  font-style: normal;\n"
        "  font-weight: 100 900;\n"
        "  font-display: block;\n"
        f"  src: url('data:font/woff2;base64,{b64}') format('woff2');\n"
        "}\n"
        "</style>\n"
    )


def prepare_html(html: str, brand_dir: Path) -> str:
    logo_svg = load_svg_inline(brand_dir / "asmbly.svg", use_current_color=True)
    icon_svg = load_svg_inline(brand_dir / "asmbly-icon.svg", use_current_color=False)

    rendered = html.replace("{{ASMBLY_LOGO_SVG}}", logo_svg)
    rendered = rendered.replace("{{ASMBLY_ICON_SVG}}", icon_svg)

    font_style = build_font_style(brand_dir)
    if font_style:
        if "</head>" in rendered:
            rendered = rendered.replace("</head>", font_style + "</head>", 1)
        else:
            rendered = font_style + rendered

    return rendered


def find_chrome_executable() -> str | None:
    for candidate in (
        os.environ.get("CHROME_EXECUTABLE"),
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        if candidate and Path(candidate).exists():
            return candidate
    for bin_name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(bin_name)
        if found:
            return found
    return None


DOM_AUDIT_JS = """
({ width, height, safeMargin }) => {
  const issues = [];
  const warnings = [];

  // 1. Document overflow check
  const docEl = document.documentElement;
  if (docEl.scrollWidth > width + 1) {
    issues.push(`Horizontal overflow: scrollWidth=${docEl.scrollWidth} > viewport=${width}`);
  }
  if (docEl.scrollHeight > height + 1) {
    issues.push(`Vertical overflow: scrollHeight=${docEl.scrollHeight} > viewport=${height}`);
  }

  // 2. Real Asmbly SVG logo verification (must be injected, visible, and authentic path)
  const logos = Array.from(document.querySelectorAll('svg[data-asmbly-logo="true"]'));
  if (logos.length === 0) {
    issues.push('Missing real local Asmbly SVG logo (use {{ASMBLY_LOGO_SVG}} or {{ASMBLY_ICON_SVG}}).');
  } else {
    let validLogo = false;
    for (const svg of logos) {
      const rect = svg.getBoundingClientRect();
      const paths = Array.from(svg.querySelectorAll('path'));
      const maxPathLen = paths.reduce((m, p) => Math.max(m, (p.getAttribute('d') || '').length), 0);
      if (rect.width >= 16 && rect.height >= 16 && maxPathLen > 5000) {
        validLogo = true;
      }
    }
    if (!validLogo) {
      issues.push('Asmbly logo SVG found but appears hidden, too small (<16px), or modified/approximated.');
    }
  }

  // 3. Font check
  const loadedFonts = Array.from(document.fonts)
    .filter(f => f.status === 'loaded')
    .map(f => f.family.replace(/['"]/g, ''));
  const hasInter = loadedFonts.some(f => f.toLowerCase().includes('inter'));
  if (!hasInter) {
    warnings.push(`Inter font not detected in loaded fonts: ${JSON.stringify(loadedFonts)}`);
  }

  // 4. Text clipping, out-of-bounds, mobile-feed minimum font-size, and fake-carousel checks
  const clipped = [];
  const outOfBounds = [];
  const tooSmall = [];
  const fakeCarousel = [];
  const minFontPx = width >= 1080 ? 28 : 18;
  for (const el of document.querySelectorAll('*')) {
    if (el.closest('[data-bleed="true"]') || el.dataset.bleed === 'true') continue;
    const tag = el.tagName.toLowerCase();
    if (['html', 'head', 'body', 'style', 'script', 'svg', 'path', 'g', 'defs', 'marker', 'line', 'circle', 'rect', 'polyline', 'polygon'].includes(tag)) {
      continue;
    }
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) continue;

    const rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) continue;

    const hasDirectText = Array.from(el.childNodes).some(
      n => n.nodeType === Node.TEXT_NODE && n.nodeValue.trim().length > 0
    );

    if (hasDirectText) {
      const txt = el.textContent.trim();
      if (/^swipe\b/i.test(txt) || /[→➔➜]$/.test(txt)) {
        fakeCarousel.push(txt.slice(0, 40));
      }
      const fontSize = parseFloat(cs.fontSize || '0');
      if (fontSize > 0 && fontSize < minFontPx) {
        tooSmall.push({ text: txt.slice(0, 40), fontSize: Math.round(fontSize) });
      }
      const overflowHidden = ['hidden', 'clip'].includes(cs.overflowX) || ['hidden', 'clip'].includes(cs.overflowY);
      if (overflowHidden && (el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2)) {
        clipped.push({
          text: txt.slice(0, 50),
          scrollW: el.scrollWidth,
          clientW: el.clientWidth,
          scrollH: el.scrollHeight,
          clientH: el.clientHeight
        });
      }
      if (rect.left < -1 || rect.top < -1 || rect.right > width + 1 || rect.bottom > height + 1) {
        outOfBounds.push({
          text: txt.slice(0, 50),
          rect: { l: Math.round(rect.left), t: Math.round(rect.top), r: Math.round(rect.right), b: Math.round(rect.bottom) }
        });
      } else if (
        rect.left < safeMargin - 16 ||
        rect.top < safeMargin - 16 ||
        rect.right > width - (safeMargin - 16) ||
        rect.bottom > height - (safeMargin - 16)
      ) {
        warnings.push(
          `Text near edge ("${txt.slice(0, 32)}"): l=${Math.round(rect.left)} t=${Math.round(rect.top)} r=${Math.round(rect.right)} b=${Math.round(rect.bottom)}`
        );
      }
    }
  }

  if (tooSmall.length > 0) {
    issues.push(`Text too small for mobile feed (<${minFontPx}px): ${JSON.stringify(tooSmall.slice(0, 6))}`);
  }
  if (fakeCarousel.length > 0) {
    issues.push(`Fake carousel cue detected on single-image post: ${JSON.stringify(fakeCarousel)}`);
  }
  if (clipped.length > 0) {
    issues.push(`Clipped text elements detected: ${JSON.stringify(clipped.slice(0, 5))}`);
  }
  if (outOfBounds.length > 0) {
    issues.push(`Out-of-bounds text detected: ${JSON.stringify(outOfBounds.slice(0, 5))}`);
  }

  return {
    ok: issues.length === 0,
    viewport: { width, height },
    loaded_fonts: [...new Set(loadedFonts)],
    logo_count: logos.length,
    issues,
    warnings: warnings.slice(0, 8)
  };
}
"""


def render_asset(
    html_path: Path,
    ratio: str,
    slug: str,
    date_str: str,
    brand_dir: Path,
    out_dir: Path,
    scale: int = 2,
    caption: str | None = None,
) -> dict:
    if ratio not in RATIO_PRESETS:
        raise ValueError(f"Unsupported ratio '{ratio}'. Choose one of: {', '.join(RATIO_PRESETS)}")

    width, height, safe_margin = RATIO_PRESETS[ratio]
    raw_html = html_path.read_text(encoding="utf-8")
    prepared_html = prepare_html(raw_html, brand_dir)

    out_dir.mkdir(parents=True, exist_ok=True)
    clean_slug = re.sub(r"[^a-z0-9-]+", "-", slug.lower()).strip("-")
    png_path = out_dir / f"{date_str}-{clean_slug}.png"
    txt_path = out_dir / f"{date_str}-{clean_slug}.txt"

    chrome_exec = find_chrome_executable()

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(prepared_html)
        tmp_path = Path(tmp.name)

    try:
        with sync_playwright() as p:
            launch_kwargs: dict = {
                "headless": True,
                "args": ["--no-sandbox", "--disable-gpu", "--font-render-hinting=none"],
            }
            if chrome_exec:
                launch_kwargs["executable_path"] = chrome_exec

            browser = p.chromium.launch(**launch_kwargs)
            context = browser.new_context(
                viewport={"width": width, "height": height},
                device_scale_factor=scale,
            )
            page = context.new_page()
            page.goto(tmp_path.as_uri(), wait_until="load", timeout=30000)
            page.evaluate("() => document.fonts.ready")
            page.wait_for_timeout(200)

            qa = page.evaluate(
                DOM_AUDIT_JS,
                {"width": width, "height": height, "safeMargin": safe_margin},
            )

            page.screenshot(
                path=str(png_path),
                type="png",
                clip={"x": 0, "y": 0, "width": width, "height": height},
            )
            browser.close()
    finally:
        tmp_path.unlink(missing_ok=True)

    result = {
        "png_path": str(png_path),
        "pixel_dimensions": f"{width * scale}x{height * scale}",
        "logical_dimensions": f"{width}x{height}",
        "ratio": ratio,
        "scale": scale,
        "qa": qa,
    }

    if caption is not None:
        txt_path.write_text(caption.strip() + "\n", encoding="utf-8")
        result["caption_path"] = str(txt_path)

    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Render pixel-exact 2x Retina Asmbly social graphics.")
    parser.add_argument("--html", required=True, type=Path, help="Path to source HTML file")
    parser.add_argument("--ratio", default="4:5", choices=list(RATIO_PRESETS.keys()), help="Social aspect ratio")
    parser.add_argument("--slug", required=True, help="Output filename slug (e.g. syllabus-to-lesson-flow)")
    parser.add_argument("--date", default=dt.date.today().isoformat(), help="Date prefix YYYY-MM-DD")
    parser.add_argument("--scale", default=2, type=int, help="Device pixel ratio (default: 2 for 2x Retina)")
    parser.add_argument("--brand-dir", default=PROJECT_ROOT / "brand", type=Path, help="Path to brand/ folder")
    parser.add_argument("--out-dir", default=PROJECT_ROOT / "output", type=Path, help="Output directory")
    parser.add_argument("--caption", default=None, help="Inline caption text to write to output/<date>-<slug>.txt")
    parser.add_argument("--caption-file", default=None, type=Path, help="Path to text file with caption")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 if automated DOM QA finds issues")

    args = parser.parse_args()

    caption_text = args.caption
    if args.caption_file is not None:
        caption_text = args.caption_file.read_text(encoding="utf-8")

    result = render_asset(
        html_path=args.html,
        ratio=args.ratio,
        slug=args.slug,
        date_str=args.date,
        brand_dir=args.brand_dir,
        out_dir=args.out_dir,
        scale=args.scale,
        caption=caption_text,
    )
    print(json.dumps(result, indent=2))
    if args.strict and not result["qa"]["ok"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
