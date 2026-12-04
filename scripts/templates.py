#!/usr/bin/env python3
"""
Scroll-Stopping Editorial Graphic Engine for Asmbly (asmbly.space).

Generates 4:5 (1080x1350, rendered 2x Retina = 2160x2700) studio-grade social
posters strictly in Asmbly's real design system:
  - Inter variable font (local brand/fonts/Inter-Variable.woff2)
  - Real unmodified SVG logo via {{ASMBLY_LOGO_SVG}} / {{ASMBLY_ICON_SVG}}
  - Real Asmbly surfaces (#f6f9fc, #faf9f7, #ffffff, #0f1a26), royal blue
    (#266df0), and live 5E oklch palette
  - 5 genuinely distinct scroll-stopping editorial layouts:
      1. stacked_deck      — Dappled shadow photo backdrop + tilted stacked color cards + grain
      2. scattered_cards   — Oversized display word + overlapping tilted numbered cards
      3. cutout_blocks     — Radical whitespace + tilted solid cut-out word blocks + accent circle
      4. photo_float_card  — Serene atmospheric photo + floating matte Stories card + progress bar
      5. tabbed_folder     — Ultra-minimal white file folder silhouette + peeking 5E color tabs
  - Zero external LLM or network dependencies at runtime
"""

from __future__ import annotations

import base64
import html as html_lib
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
BG_DIR = PROJECT_ROOT / "brand" / "backgrounds"

FIVE_E_COLORS = [
    "oklch(0.8 0.15 80)",   # Engage gold
    "oklch(0.74 0.14 155)", # Explore mint
    "oklch(0.72 0.14 250)", # Explain blue
    "oklch(0.72 0.13 295)", # Elaborate lavender
    "oklch(0.72 0.13 22)",  # Evaluate coral
    "#266df0",              # Asmbly royal
]

DECK_PALETTES = {
    "royal": {
        "front_bg": "#266df0",
        "back_bg": "#112b5e",
        "ink": "#ffffff",
        "ink_soft": "rgba(255, 255, 255, 0.78)",
        "rule": "rgba(255, 255, 255, 0.45)",
    },
    "explore": {
        "front_bg": "oklch(0.74 0.14 155)",
        "back_bg": "#0b2e21",
        "ink": "#072116",
        "ink_soft": "rgba(7, 33, 22, 0.78)",
        "rule": "rgba(7, 33, 22, 0.45)",
    },
    "engage": {
        "front_bg": "oklch(0.8 0.15 80)",
        "back_bg": "#3b2c06",
        "ink": "#1a1404",
        "ink_soft": "rgba(26, 20, 4, 0.78)",
        "rule": "rgba(26, 20, 4, 0.42)",
    },
    "navy": {
        "front_bg": "#0f1a26",
        "back_bg": "#266df0",
        "ink": "#ffffff",
        "ink_soft": "rgba(255, 255, 255, 0.76)",
        "rule": "rgba(255, 255, 255, 0.36)",
    },
}

_BG_CACHE: dict[str, str] = {}


def _esc(text: str) -> str:
    return html_lib.escape(str(text), quote=True)


def _bg_data_uri(filename: str) -> str:
    if filename not in _BG_CACHE:
        path = BG_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing background image: {path}")
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        _BG_CACHE[filename] = f"data:image/jpeg;base64,{b64}"
    return _BG_CACHE[filename]


def _grain_svg_data_uri() -> str:
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>"
        "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.82' "
        "numOctaves='3' stitchTiles='stitch'/></filter>"
        "<rect width='220' height='220' filter='url(#n)' opacity='0.55'/></svg>"
    )
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def _render_stacked_deck(post: dict) -> str:
    palette_key = post.get("palette", "royal")
    pal = DECK_PALETTES.get(palette_key, DECK_PALETTES["royal"])
    bg_uri = _bg_data_uri(post.get("background", "dappled-dark.jpg"))
    grain_uri = _grain_svg_data_uri()

    top_label = _esc(post.get("top_label", "asmbly.space"))
    headline_lines = post["headline_lines"]
    pill_label = _esc(post.get("pill_label", "ASMBLY PLANNER"))
    badge_symbol = _esc(post.get("badge_symbol", "*"))
    font_size = int(post.get("headline_size", 76))

    lines_html = "<br />".join(_esc(line) for line in headline_lines)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: #141210;
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    position: relative;
  }}
  .backdrop {{
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1350px;
    object-fit: cover;
    filter: brightness(0.92) contrast(1.08);
  }}
  .backdrop-scrim {{
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at 50% 45%, rgba(15, 22, 32, 0.08), rgba(10, 14, 20, 0.36));
  }}
  .stage {{
    position: relative;
    z-index: 2;
    width: 1080px;
    height: 1350px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .card-back {{
    position: absolute;
    width: 790px;
    height: 1030px;
    border-radius: 34px;
    background: {pal['back_bg']};
    transform: rotate(6.5deg) translate(12px, 6px);
    box-shadow: 0 34px 90px rgba(0, 0, 0, 0.45);
    overflow: hidden;
  }}
  .card-front {{
    position: relative;
    z-index: 3;
    width: 790px;
    height: 1030px;
    border-radius: 34px;
    background: {pal['front_bg']};
    color: {pal['ink']};
    padding: 60px 62px 58px 62px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 28px 80px rgba(0, 0, 0, 0.34);
    overflow: hidden;
  }}
  .grain {{
    position: absolute;
    inset: 0;
    background-image: url('{grain_uri}');
    background-size: 220px 220px;
    opacity: 0.14;
    mix-blend-mode: overlay;
    pointer-events: none;
  }}
  .card-top {{
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .logo-box {{
    width: 28px;
    height: 28px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .domain {{
    font-size: 23px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: {pal['ink']};
  }}
  .headline {{
    position: relative;
    z-index: 2;
    font-size: {font_size}px;
    font-weight: 400;
    line-height: 1.05;
    letter-spacing: -0.042em;
    color: {pal['ink']};
    margin: auto 0;
    padding-right: 12px;
  }}
  .card-bottom {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 32px;
  }}
  .dotted-rule {{
    width: 100%;
    height: 4px;
    background-image: radial-gradient(circle, {pal['rule']} 1.6px, transparent 1.8px);
    background-size: 11px 4px;
    background-repeat: repeat-x;
  }}
  .controls {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .circle-badge {{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    border: 2px solid {pal['ink']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    font-weight: 500;
    line-height: 1;
    color: {pal['ink']};
  }}
  .pill-tag {{
    height: 56px;
    padding: 0 28px;
    border-radius: 999px;
    border: 2px solid {pal['ink']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    font-weight: 500;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: {pal['ink']};
  }}
</style>
</head>
<body>
  <img class="backdrop" src="{bg_uri}" data-bleed="true" alt="" />
  <div class="backdrop-scrim" data-bleed="true"></div>
  <div class="stage">
    <div class="card-back" data-bleed="true">
      <div class="grain" data-bleed="true"></div>
    </div>
    <div class="card-front">
      <div class="grain" data-bleed="true"></div>
      <div class="card-top">
        <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
        <div class="domain">{top_label}</div>
      </div>
      <h1 class="headline">{lines_html}</h1>
      <div class="card-bottom">
        <div class="dotted-rule" data-bleed="true"></div>
        <div class="controls">
          <div class="circle-badge">{badge_symbol}</div>
          <div class="pill-tag">{pill_label}</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""


def _render_scattered_cards(post: dict) -> str:
    dark = post.get("theme") == "dark"
    bg = "#0f1a26" if dark else "#faf9f7"
    card_bg = "#132232" if dark else "#faf9f7"
    ink = "#ffffff" if dark else "#12151a"
    muted = "rgba(255, 255, 255, 0.62)" if dark else "#5f6873"
    border = "rgba(255, 255, 255, 0.28)" if dark else "#1d2229"
    shadow = "0 14px 36px rgba(0, 0, 0, 0.35)" if dark else "0 10px 26px rgba(15, 23, 35, 0.07)"

    kicker_left = _esc(post.get("kicker_left", "HOW ASMBLY WORKS"))
    kicker_right = _esc(post.get("kicker_right", "2026"))
    hero_word = _esc(post["hero_word"])
    hero_size = int(post.get("hero_size", 162))
    footer_left = _esc(post.get("footer_left", "STEP BY STEP"))
    footer_right = _esc(post.get("footer_right", "asmbly.space"))
    cards = post["cards"]

    # Carefully balanced 5-card and 6-card playful editorial placements (zero text overlap)
    layouts_5 = [
        {"left": 74,  "top": 36,  "w": 395, "rot": -7.0, "z": 2},
        {"left": 512, "top": 78,  "w": 420, "rot": -8.5, "z": 3},
        {"left": 215, "top": 244, "w": 555, "rot": 6.0,  "z": 4},
        {"left": 64,  "top": 438, "w": 435, "rot": -6.5, "z": 5},
        {"left": 514, "top": 484, "w": 425, "rot": -7.5, "z": 6},
    ]
    layouts_6 = [
        {"left": 78,  "top": 12,  "w": 370, "rot": -8.5, "z": 2},
        {"left": 524, "top": 58,  "w": 390, "rot": -9.0, "z": 3},
        {"left": 225, "top": 218, "w": 545, "rot": 7.5,  "z": 4},
        {"left": 58,  "top": 396, "w": 420, "rot": -7.5, "z": 5},
        {"left": 522, "top": 388, "w": 395, "rot": -8.0, "z": 6},
        {"left": 304, "top": 548, "w": 370, "rot": 8.0,  "z": 7},
    ]
    coords = layouts_6 if len(cards) >= 6 else layouts_5

    cards_html = []
    for idx, (card, pos) in enumerate(zip(cards, coords), start=1):
        badge_bg = FIVE_E_COLORS[(idx - 1) % len(FIVE_E_COLORS)]
        badge_ink = "#ffffff" if badge_bg == "#266df0" else "#12151a"
        cards_html.append(
            f"""
            <div class="note-card" style="left:{pos['left']}px; top:{pos['top']}px; width:{pos['w']}px; transform:rotate({pos['rot']}deg); z-index:{pos['z']};">
              <div class="badge" style="background:{badge_bg}; color:{badge_ink};">{idx}</div>
              <div class="card-sub">{_esc(card['sub'])}</div>
              <div class="card-title">{_esc(card['title'])}</div>
            </div>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: {bg};
    color: {ink};
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .frame {{
    width: 1080px;
    height: 1350px;
    padding: 68px 66px 64px 66px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .topbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .micro {{
    font-size: 20px;
    font-weight: 500;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: {ink};
  }}
  .top-right {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .logo-box {{
    width: 26px;
    height: 26px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .hero-word {{
    margin-top: 26px;
    font-size: {hero_size}px;
    font-weight: 400;
    line-height: 0.94;
    letter-spacing: -0.055em;
    color: {ink};
    text-align: center;
  }}
  .scatter-stage {{
    position: relative;
    flex: 1;
    width: 948px;
    margin: 26px auto 12px auto;
  }}
  .note-card {{
    position: absolute;
    background: {card_bg};
    border: 1.5px solid {border};
    border-radius: 24px;
    padding: 26px 28px 28px 28px;
    box-shadow: {shadow};
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .badge {{
    position: absolute;
    top: -17px;
    right: -14px;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }}
  .card-sub {{
    font-size: 20px;
    font-weight: 400;
    color: {muted};
    letter-spacing: -0.01em;
    line-height: 1.2;
  }}
  .card-title {{
    font-size: 38px;
    font-weight: 400;
    color: {ink};
    letter-spacing: -0.03em;
    line-height: 1.1;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .footer-right {{
    display: flex;
    align-items: center;
    gap: 14px;
    font-size: 21px;
    font-weight: 500;
    color: {ink};
  }}
</style>
</head>
<body>
  <div class="frame">
    <div>
      <div class="topbar">
        <span class="micro">{kicker_left}</span>
        <div class="top-right">
          <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
          <span class="micro">{kicker_right}</span>
        </div>
      </div>
      <h1 class="hero-word">{hero_word}</h1>
    </div>

    <div class="scatter-stage">
      {"".join(cards_html)}
    </div>

    <div class="footer">
      <span class="micro">{footer_left}</span>
      <div class="footer-right">
        <span>{footer_right}</span>
        <svg width="28" height="20" viewBox="0 0 28 20" fill="none">
          <line x1="2" y1="10" x2="24" y2="10" stroke="{ink}" stroke-width="2" stroke-linecap="round" />
          <path d="M17 3 L25 10 L17 17" stroke="{ink}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
        </svg>
      </div>
    </div>
  </div>
</body>
</html>"""


def _render_cutout_blocks(post: dict) -> str:
    dark = post.get("theme") == "dark"
    bg = "#0f1a26" if dark else "#eaecf0"
    ink = "#ffffff" if dark else "#11161d"
    muted = "rgba(255, 255, 255, 0.72)" if dark else "#2e3742"
    block_bg = "#ffffff" if dark else "#0f1a26"
    block_ink = "#0f1a26" if dark else "#ffffff"
    circle_bg = "#266df0"
    circle_ink = "#ffffff"

    eyebrow = _esc(post.get("eyebrow", "Asmbly Planner"))
    rows = post["rows"]
    footer_line1 = _esc(post["footer_line1"])
    footer_line2 = _esc(post.get("footer_line2", "ASMBLY.SPACE"))

    rows_html = []
    for row in rows:
        chips = []
        for item in row:
            text = _esc(item["text"])
            rot = float(item.get("rot", 0))
            kind = item.get("kind", "rect")
            if kind == "circle":
                chips.append(
                    f'<span class="cut-circle" style="transform:rotate({rot}deg);">{text}</span>'
                )
            elif kind == "accent":
                chips.append(
                    f'<span class="cut-rect accent" style="transform:rotate({rot}deg);">{text}</span>'
                )
            else:
                chips.append(
                    f'<span class="cut-rect" style="transform:rotate({rot}deg);">{text}</span>'
                )
        rows_html.append(f'<div class="cut-row">{"".join(chips)}</div>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: {bg};
    color: {ink};
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .frame {{
    width: 1080px;
    height: 1350px;
    padding: 74px 66px 76px 66px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
  }}
  .top-lockup {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .logo-box {{
    width: 26px;
    height: 26px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .eyebrow {{
    font-size: 24px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: {ink};
  }}
  .cluster {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }}
  .cut-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }}
  .cut-rect {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: {block_bg};
    color: {block_ink};
    font-size: 76px;
    font-weight: 400;
    letter-spacing: -0.035em;
    line-height: 1;
    padding: 20px 30px 24px 30px;
    white-space: nowrap;
  }}
  .cut-rect.accent {{
    background: {circle_bg};
    color: {circle_ink};
  }}
  .cut-circle {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 128px;
    height: 128px;
    border-radius: 50%;
    background: {circle_bg};
    color: {circle_ink};
    font-size: 52px;
    font-weight: 500;
    letter-spacing: -0.03em;
    line-height: 1;
    flex-shrink: 0;
  }}
  .bottom-copy {{
    text-align: center;
    max-width: 780px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .bottom-line1 {{
    font-size: 23px;
    font-weight: 400;
    line-height: 1.4;
    color: {muted};
  }}
  .bottom-line2 {{
    font-size: 23px;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: {ink};
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="top-lockup">
      <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
      <div class="eyebrow">{eyebrow}</div>
    </div>

    <div class="cluster">
      {"".join(rows_html)}
    </div>

    <div class="bottom-copy">
      <div class="bottom-line1">{footer_line1}</div>
      <div class="bottom-line2">{footer_line2}</div>
    </div>
  </div>
</body>
</html>"""


def _render_photo_float_card(post: dict) -> str:
    bg_uri = _bg_data_uri(post.get("background", "foliage-sky.jpg"))
    card_brand = _esc(post.get("card_brand", "Asmbly"))
    pill = _esc(post.get("pill", "2026"))
    title_lines = post["title_lines"]
    subtitle = _esc(post["subtitle"])
    segments = int(post.get("segments", 5))
    active_seg = int(post.get("active_segment", 1))

    title_html = "<br />".join(_esc(line) for line in title_lines)
    seg_bars = []
    for i in range(1, segments + 1):
        cls = "seg active" if i == active_seg else "seg"
        seg_bars.append(f'<span class="{cls}"></span>')

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: #dbe3e8;
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    position: relative;
  }}
  .photo {{
    position: absolute;
    inset: 0;
    width: 1080px;
    height: 1350px;
    object-fit: cover;
  }}
  .stage {{
    position: relative;
    z-index: 2;
    width: 1080px;
    height: 1350px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .float-card {{
    width: 660px;
    height: 850px;
    border-radius: 36px;
    background: #fafaf7;
    padding: 50px 52px 44px 52px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 30px 80px rgba(15, 26, 38, 0.16);
  }}
  .card-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-left {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .icon-box {{
    width: 34px;
    height: 34px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .brand-name {{
    font-size: 25px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: #0f1b26;
  }}
  .pill {{
    padding: 7px 22px;
    border-radius: 999px;
    border: 1.5px solid #266df0;
    color: #266df0;
    font-size: 20px;
    font-weight: 500;
    letter-spacing: -0.01em;
    font-variant-numeric: tabular-nums;
  }}
  .card-title {{
    margin-top: 64px;
    font-size: 56px;
    font-weight: 300;
    line-height: 1.13;
    letter-spacing: -0.035em;
    color: #0f1b26;
  }}
  .card-bottom {{
    display: flex;
    flex-direction: column;
    gap: 28px;
  }}
  .card-sub {{
    font-size: 24px;
    font-weight: 400;
    line-height: 1.4;
    letter-spacing: -0.01em;
    color: #465361;
  }}
  .progress {{
    display: flex;
    gap: 8px;
    width: 100%;
  }}
  .seg {{
    flex: 1;
    height: 6px;
    border-radius: 99px;
    background: rgba(38, 109, 240, 0.18);
  }}
  .seg.active {{
    background: #266df0;
  }}
</style>
</head>
<body>
  <img class="photo" src="{bg_uri}" data-bleed="true" alt="" />
  <div class="stage">
    <div class="float-card">
      <div>
        <div class="card-head">
          <div class="brand-left">
            <div class="icon-box">{{{{ASMBLY_ICON_SVG}}}}</div>
            <div class="brand-name">{card_brand}</div>
          </div>
          <div class="pill">{pill}</div>
        </div>
        <h1 class="card-title">{title_html}</h1>
      </div>

      <div class="card-bottom">
        <div class="card-sub">{subtitle}</div>
        <div class="progress" data-bleed="true">
          {"".join(seg_bars)}
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""


def _render_tabbed_folder(post: dict) -> str:
    dark = post.get("theme") == "dark"
    bg = "#0f1a26" if dark else "#eff1f5"
    folder_bg = "#172638" if dark else "#ffffff"
    ink = "#ffffff" if dark else "#111820"
    muted = "rgba(255, 255, 255, 0.56)" if dark else "#5f6c79"
    drop_shadow = "drop-shadow(0 30px 44px rgba(0, 0, 0, 0.42))" if dark else "drop-shadow(0 22px 36px rgba(15, 27, 38, 0.075))"

    title_lines = post["title_lines"]
    footer_left = _esc(post.get("footer_left", "Asmbly"))
    footer_right = _esc(post.get("footer_right", "asmbly.space"))
    tabs = post.get("tabs", [FIVE_E_COLORS[1], FIVE_E_COLORS[3]])

    title_html = "<br />".join(_esc(line) for line in title_lines)
    tabs_html = []
    for idx, color in enumerate(tabs[:3]):
        top_px = 236 + idx * 204
        tabs_html.append(
            f'<div class="color-tab" data-bleed="true" style="top:{top_px}px; background:{color};"></div>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: {bg};
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{
    width: 1080px;
    height: 1350px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding-right: 26px;
  }}
  .folder-wrap {{
    position: relative;
    width: 650px;
    height: 870px;
    filter: {drop_shadow};
  }}
  .color-tab {{
    position: absolute;
    right: -46px;
    width: 78px;
    height: 178px;
    border-radius: 0 24px 24px 0;
    z-index: 1;
  }}
  .folder-top-tab {{
    position: absolute;
    top: 0;
    right: -46px;
    width: 70px;
    height: 204px;
    border-radius: 0 26px 26px 0;
    background: {folder_bg};
    z-index: 5;
  }}
  .folder-body {{
    position: relative;
    z-index: 4;
    width: 650px;
    height: 870px;
    border-radius: 28px 0 28px 28px;
    background: {folder_bg};
    padding: 66px 60px 56px 60px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .folder-title {{
    font-size: 58px;
    font-weight: 300;
    line-height: 1.13;
    letter-spacing: -0.035em;
    color: {ink};
    max-width: 510px;
  }}
  .folder-foot {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .logo-box {{
    width: 26px;
    height: 26px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: {ink};
  }}
  .brand-text {{
    font-size: 23px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: {ink};
  }}
  .domain {{
    font-size: 20px;
    font-weight: 400;
    color: {muted};
  }}
</style>
</head>
<body>
  <div class="stage">
    <div class="folder-wrap">
      {"".join(tabs_html)}
      <div class="folder-top-tab" data-bleed="true"></div>
      <div class="folder-body">
        <h1 class="folder-title">{title_html}</h1>
        <div class="folder-foot">
          <div class="brand">
            <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
            <span class="brand-text">{footer_left}</span>
          </div>
          <span class="domain">{footer_right}</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>"""


RENDERERS = {
    "stacked_deck": _render_stacked_deck,
    "scattered_cards": _render_scattered_cards,
    "cutout_blocks": _render_cutout_blocks,
    "photo_float_card": _render_photo_float_card,
    "tabbed_folder": _render_tabbed_folder,
}


def render_post_html(post: dict) -> str:
    layout = post["layout"]
    if layout not in RENDERERS:
        raise ValueError(f"Unknown layout '{layout}'. Valid layouts: {', '.join(RENDERERS)}")
    return RENDERERS[layout](post)
