#!/usr/bin/env python3
"""
Scroll-Stopping Editorial Graphic Engine for Asmbly (asmbly.space).

Generates 4:5 (1080x1350, rendered 2x Retina = 2160x2700) studio-grade social
posters strictly in Asmbly's real design system:
  - Inter variable font (local brand/fonts/Inter-Variable.woff2)
  - Real unmodified SVG logo via {{ASMBLY_LOGO_SVG}} / {{ASMBLY_ICON_SVG}}
  - Bright, crisp editorial surfaces (warm cream #faf9f7, cool stone #eceef1,
    pure white #ffffff, sunlit photography, and vibrant Asmbly royal/5E cards)
  - True mobile-feed legibility: EVERY text element >= 28px on 1080px canvas
    (renders >= ~10px on a 375px phone screen; body/titles 30px-88px)
  - True optical vertical centering on every layout
  - Zero fake carousel cues (no progress bars, no SWIPE pills, no swipe arrows)
  - 5 distinct Pinterest-derived layouts:
      1. stacked_deck      — Dappled shadow backdrop + vibrant stacked card + grain
      2. scattered_cards   — Optically centered display word + overlapping tilted numbered cards
      3. cutout_blocks     — Radical whitespace + tilted solid cut-out word blocks + royal circle
      4. photo_float_card  — Serene sunlit photography + floating matte card (no fake progress bar)
      5. tabbed_folder     — Seamless white tabbed folder silhouette + peeking 5E color tabs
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
        "rule": "rgba(255, 255, 255, 0.50)",
    },
    "explore": {
        "front_bg": "oklch(0.74 0.14 155)",
        "back_bg": "#0b2e21",
        "ink": "#072116",
        "rule": "rgba(7, 33, 22, 0.45)",
    },
    "engage": {
        "front_bg": "oklch(0.8 0.15 80)",
        "back_bg": "#3b2c06",
        "ink": "#1a1404",
        "rule": "rgba(26, 20, 4, 0.42)",
    },
    "explain": {
        "front_bg": "oklch(0.72 0.14 250)",
        "back_bg": "#122645",
        "ink": "#0a1729",
        "rule": "rgba(10, 23, 41, 0.42)",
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
    font_size = int(post.get("headline_size", 84))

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
    background: radial-gradient(circle at 50% 45%, rgba(15, 22, 32, 0.08), rgba(10, 14, 20, 0.34));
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
    width: 820px;
    height: 1060px;
    border-radius: 36px;
    background: {pal['back_bg']};
    transform: rotate(6deg) translate(10px, 6px);
    box-shadow: 0 34px 90px rgba(0, 0, 0, 0.45);
    overflow: hidden;
  }}
  .card-front {{
    position: relative;
    z-index: 3;
    width: 820px;
    height: 1060px;
    border-radius: 36px;
    background: {pal['front_bg']};
    color: {pal['ink']};
    padding: 62px 64px 60px 64px;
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
    gap: 14px;
  }}
  .logo-box {{
    width: 34px;
    height: 34px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .domain {{
    font-size: 29px;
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
  }}
  .card-bottom {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 34px;
  }}
  .dotted-rule {{
    width: 100%;
    height: 4px;
    background-image: radial-gradient(circle, {pal['rule']} 1.8px, transparent 2px);
    background-size: 12px 4px;
    background-repeat: repeat-x;
  }}
  .controls {{
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .circle-badge {{
    width: 64px;
    height: 64px;
    border-radius: 50%;
    border: 2.2px solid {pal['ink']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 36px;
    font-weight: 500;
    line-height: 1;
    color: {pal['ink']};
    flex-shrink: 0;
  }}
  .pill-tag {{
    height: 64px;
    padding: 0 32px;
    border-radius: 999px;
    border: 2.2px solid {pal['ink']};
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    font-weight: 500;
    letter-spacing: 0.03em;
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
    # Always crisp bright editorial paper surfaces (never muddy dark)
    bg = "#f4f6f9" if post.get("surface") == "cool" else "#faf9f7"
    card_bg = "#ffffff" if post.get("surface") == "cool" else "#faf9f7"
    ink = "#11161d"
    muted = "#535d68"
    border = "#1a2028"
    shadow = "0 12px 30px rgba(15, 23, 35, 0.075)"

    kicker_left = _esc(post.get("kicker_left", "HOW ASMBLY WORKS"))
    kicker_right = _esc(post.get("kicker_right", "PLANNER"))
    hero_word = _esc(post["hero_word"])
    hero_size = int(post.get("hero_size", 156))
    footer_left = _esc(post.get("footer_left", "DRAFTED IN 60 SECONDS"))
    footer_right = _esc(post.get("footer_right", "asmbly.space"))
    cards = post["cards"][:5]

    # Optically centered 5-card composition inside a fixed 700px stage (zero dead bottom void)
    coords = [
        {"left": 24,  "top": 22,  "w": 438, "rot": -5.5, "z": 2},
        {"left": 496, "top": 62,  "w": 442, "rot": -6.5, "z": 3},
        {"left": 182, "top": 258, "w": 590, "rot": 4.5,  "z": 4},
        {"left": 18,  "top": 476, "w": 456, "rot": -5.0, "z": 5},
        {"left": 492, "top": 510, "w": 448, "rot": -6.0, "z": 6},
    ]

    cards_html = []
    for idx, (card, pos) in enumerate(zip(cards, coords), start=1):
        badge_bg = FIVE_E_COLORS[(idx - 1) % len(FIVE_E_COLORS)]
        badge_ink = "#ffffff" if badge_bg == "#266df0" else "#11161d"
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
    padding: 64px 60px 62px 60px;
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
    font-size: 28px;
    font-weight: 500;
    letter-spacing: 0.02em;
    text-transform: uppercase;
    color: {ink};
  }}
  .top-right {{
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .logo-box {{
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .center-group {{
    margin: auto 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 44px;
  }}
  .hero-word {{
    font-size: {hero_size}px;
    font-weight: 400;
    line-height: 0.94;
    letter-spacing: -0.055em;
    color: {ink};
    text-align: center;
  }}
  .scatter-stage {{
    position: relative;
    width: 960px;
    height: 700px;
  }}
  .note-card {{
    position: absolute;
    background: {card_bg};
    border: 1.8px solid {border};
    border-radius: 26px;
    padding: 28px 30px 30px 30px;
    box-shadow: {shadow};
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .badge {{
    position: absolute;
    top: -20px;
    right: -16px;
    width: 52px;
    height: 52px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }}
  .card-sub {{
    font-size: 28px;
    font-weight: 400;
    color: {muted};
    letter-spacing: -0.015em;
    line-height: 1.2;
  }}
  .card-title {{
    font-size: 46px;
    font-weight: 500;
    color: {ink};
    letter-spacing: -0.03em;
    line-height: 1.08;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .footer-domain {{
    font-size: 28px;
    font-weight: 600;
    letter-spacing: -0.01em;
    color: {ink};
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="topbar">
      <span class="micro">{kicker_left}</span>
      <div class="top-right">
        <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
        <span class="micro">{kicker_right}</span>
      </div>
    </div>

    <div class="center-group">
      <h1 class="hero-word">{hero_word}</h1>
      <div class="scatter-stage">
        {"".join(cards_html)}
      </div>
    </div>

    <div class="footer">
      <span class="micro">{footer_left}</span>
      <span class="footer-domain">{footer_right}</span>
    </div>
  </div>
</body>
</html>"""


def _render_cutout_blocks(post: dict) -> str:
    # Always crisp bright stone/architectural canvas with sharp high-contrast blocks
    bg = "#f4f6f9" if post.get("surface") == "cool" else "#e9ebef"
    ink = "#0f1a26"
    muted = "#36414e"
    block_bg = "#0f1a26"
    block_ink = "#ffffff"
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
    padding: 72px 60px 72px 60px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
  }}
  .top-lockup {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .logo-box {{
    width: 34px;
    height: 34px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .eyebrow {{
    font-size: 30px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: {ink};
  }}
  .cluster {{
    margin: auto 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
  }}
  .cut-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
  }}
  .cut-rect {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: {block_bg};
    color: {block_ink};
    font-size: 78px;
    font-weight: 400;
    letter-spacing: -0.035em;
    line-height: 1;
    padding: 22px 32px 26px 32px;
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
    width: 136px;
    height: 136px;
    border-radius: 50%;
    background: {circle_bg};
    color: {circle_ink};
    font-size: 54px;
    font-weight: 500;
    letter-spacing: -0.03em;
    line-height: 1;
    flex-shrink: 0;
  }}
  .bottom-copy {{
    text-align: center;
    max-width: 860px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .bottom-line1 {{
    font-size: 29px;
    font-weight: 400;
    line-height: 1.38;
    color: {muted};
  }}
  .bottom-line2 {{
    font-size: 28px;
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
    pill = _esc(post.get("pill", "90 seconds"))
    title_lines = post["title_lines"]
    subtitle = _esc(post["subtitle"])
    footer_right = _esc(post.get("footer_right", "asmbly.space"))

    title_html = "<br />".join(_esc(line) for line in title_lines)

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
    width: 780px;
    height: 900px;
    border-radius: 38px;
    background: #fafaf7;
    padding: 58px 60px 54px 60px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: 0 32px 84px rgba(15, 26, 38, 0.16);
  }}
  .card-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand-left {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .icon-box {{
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .brand-name {{
    font-size: 30px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: #0f1b26;
  }}
  .pill {{
    padding: 9px 26px;
    border-radius: 999px;
    border: 1.8px solid #266df0;
    color: #266df0;
    font-size: 28px;
    font-weight: 500;
    letter-spacing: -0.01em;
    font-variant-numeric: tabular-nums;
  }}
  .card-title {{
    margin: auto 0;
    font-size: 68px;
    font-weight: 300;
    line-height: 1.12;
    letter-spacing: -0.035em;
    color: #0f1b26;
  }}
  .card-bottom {{
    display: flex;
    flex-direction: column;
    gap: 24px;
    padding-top: 26px;
    border-top: 1px solid #e3e7ec;
  }}
  .card-sub {{
    font-size: 30px;
    font-weight: 400;
    line-height: 1.38;
    letter-spacing: -0.015em;
    color: #465361;
  }}
  .card-domain {{
    font-size: 28px;
    font-weight: 600;
    color: #266df0;
    letter-spacing: -0.01em;
  }}
</style>
</head>
<body>
  <img class="photo" src="{bg_uri}" data-bleed="true" alt="" />
  <div class="stage">
    <div class="float-card">
      <div class="card-head">
        <div class="brand-left">
          <div class="icon-box">{{{{ASMBLY_ICON_SVG}}}}</div>
          <div class="brand-name">{card_brand}</div>
        </div>
        <div class="pill">{pill}</div>
      </div>

      <h1 class="card-title">{title_html}</h1>

      <div class="card-bottom">
        <div class="card-sub">{subtitle}</div>
        <div class="card-domain">{footer_right}</div>
      </div>
    </div>
  </div>
</body>
</html>"""


def _render_tabbed_folder(post: dict) -> str:
    # Always crisp bright architectural canvas with pure white unified folder silhouette
    bg = "#f4f5f7" if post.get("surface") == "warm" else "#eef1f5"
    folder_bg = "#ffffff"
    ink = "#111820"
    muted = "#53606d"
    drop_shadow = "drop-shadow(0 24px 40px rgba(15, 27, 38, 0.08))"

    title_lines = post["title_lines"]
    footer_left = _esc(post.get("footer_left", "Asmbly"))
    footer_right = _esc(post.get("footer_right", "asmbly.space"))
    tabs = post.get("tabs", [FIVE_E_COLORS[1], FIVE_E_COLORS[3]])

    title_html = "<br />".join(_esc(line) for line in title_lines)
    tabs_html = []
    for idx, color in enumerate(tabs[:3]):
        top_px = 248 + idx * 214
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
    width: 720px;
    height: 920px;
    filter: {drop_shadow};
  }}
  .color-tab {{
    position: absolute;
    right: -48px;
    width: 82px;
    height: 186px;
    border-radius: 0 26px 26px 0;
    z-index: 1;
  }}
  .folder-top-tab {{
    position: absolute;
    top: 0;
    right: -48px;
    width: 74px;
    height: 214px;
    border-radius: 0 28px 28px 0;
    background: {folder_bg};
    z-index: 5;
  }}
  .folder-body {{
    position: relative;
    z-index: 4;
    width: 720px;
    height: 920px;
    border-radius: 30px 0 30px 30px;
    background: {folder_bg};
    padding: 72px 64px 62px 64px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .folder-title {{
    font-size: 68px;
    font-weight: 300;
    line-height: 1.12;
    letter-spacing: -0.035em;
    color: {ink};
    max-width: 580px;
    margin: auto 0;
    padding-bottom: 64px;
  }}
  .folder-foot {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .logo-box {{
    width: 34px;
    height: 34px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: {ink};
  }}
  .brand-text {{
    font-size: 30px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: {ink};
  }}
  .domain {{
    font-size: 28px;
    font-weight: 500;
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
