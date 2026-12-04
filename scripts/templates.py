#!/usr/bin/env python3
"""
Deterministic Swiss Editorial HTML/CSS/SVG Layout Engine for Asmbly (asmbly.space).

Generates 4:5 (1080x1350, rendered 2x Retina = 2160x2700) graphics strictly
following Asmbly's real design system:
  - Inter Light (300) two-tone display headlines
  - Light architectural band (#f6f9fc) and flat matte dark navy (#0f1a26)
  - 4-column architectural grid hairlines (.guides / .guides-dark)
  - Real unmodified local SVG logo injected via {{ASMBLY_LOGO_SVG}}
  - Signature SVG connector system (hairline stems, open chevrons, #266df0 halos)
  - Phone-feed legible typography (>=24px labels, >=20px footer)
  - Zero external LLM or API dependencies
"""

from __future__ import annotations

import html as html_lib


def _esc(text: str) -> str:
    return html_lib.escape(str(text), quote=True)


def _theme_vars(theme: str) -> dict[str, str]:
    if theme == "dark":
        return {
            "bg": "#0f1a26",
            "card": "#132130",
            "primary": "#ffffff",
            "secondary": "rgba(255, 255, 255, 0.80)",
            "muted": "rgba(255, 255, 255, 0.54)",
            "faint": "rgba(255, 255, 255, 0.34)",
            "guide": "rgba(255, 255, 255, 0.055)",
            "border": "rgba(255, 255, 255, 0.12)",
            "stroke": "rgba(255, 255, 255, 0.30)",
            "muted_bar": "rgba(255, 255, 255, 0.16)",
            "royal": "#266df0",
            "royal_text": "#7fb0ff",
            "royal_soft_bg": "rgba(38, 109, 240, 0.16)",
            "royal_halo": "rgba(38, 109, 240, 0.28)",
        }
    return {
        "bg": "#f6f9fc",
        "card": "#ffffff",
        "primary": "#0f1b26",
        "secondary": "#2f3c49",
        "muted": "#5f6c79",
        "faint": "#8b96a2",
        "guide": "rgba(15, 27, 38, 0.065)",
        "border": "#dce2e8",
        "stroke": "#8b96a2",
        "muted_bar": "#d5dce4",
        "royal": "#266df0",
        "royal_text": "#1d5bd6",
        "royal_soft_bg": "#edf3fe",
        "royal_halo": "rgba(38, 109, 240, 0.18)",
    }


def _wrap_shell(post: dict, body_html: str, extra_css: str = "") -> str:
    t = _theme_vars(post.get("theme", "light"))
    h_lead = _esc(post["headline_lead"])
    h_muted = _esc(post["headline_muted"])
    footer_left = _esc(post.get("footer_left", "Asmbly Planner"))
    footer_right = _esc(post.get("footer_right", "asmbly.space"))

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
    background: {t['bg']};
    color: {t['primary']};
    font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
    position: relative;
  }}

  /* 4-column architectural guide lines matching asmbly.space */
  .guides {{
    position: absolute;
    inset: 0 72px;
    pointer-events: none;
    z-index: 0;
  }}
  .guides span {{
    position: absolute;
    top: 0;
    bottom: 0;
    width: 1px;
    background: {t['guide']};
  }}
  .guides .g0 {{ left: 0%; }}
  .guides .g1 {{ left: 25%; }}
  .guides .g2 {{ left: 50%; }}
  .guides .g3 {{ left: 75%; }}
  .guides .g4 {{ right: 0%; }}

  .frame {{
    position: relative;
    z-index: 2;
    width: 1080px;
    height: 1350px;
    padding: 72px 72px 68px 72px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .topbar {{
    display: flex;
    justify-content: flex-end;
    align-items: center;
    height: 40px;
  }}
  .brand-lockup {{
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
    flex-shrink: 0;
  }}
  .logo-box svg {{
    width: 32px;
    height: 32px;
    display: block;
  }}
  .wordmark {{
    font-size: 26px;
    font-weight: 500;
    letter-spacing: -0.025em;
    color: {t['primary']};
    line-height: 1;
  }}

  .headline-block {{
    margin-top: 36px;
    max-width: 920px;
  }}
  .headline {{
    font-size: 56px;
    font-weight: 300;
    line-height: 1.13;
    letter-spacing: -0.03em;
    color: {t['primary']};
  }}
  .headline .muted {{
    color: {t['muted']};
  }}

  .stage {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    position: relative;
    margin: 28px 0;
  }}

  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 24px;
    border-top: 1px solid {t['border']};
    font-size: 21px;
    font-weight: 400;
    letter-spacing: -0.01em;
    color: {t['muted']};
  }}
  .footer .url {{
    color: {t['primary']};
    font-weight: 500;
  }}

  {extra_css}
</style>
</head>
<body>
  <div class="guides" data-bleed="true">
    <span class="g0"></span>
    <span class="g1"></span>
    <span class="g2"></span>
    <span class="g3"></span>
    <span class="g4"></span>
  </div>
  <div class="frame">
    <div>
      <div class="topbar">
        <div class="brand-lockup">
          <div class="logo-box">{{{{ASMBLY_LOGO_SVG}}}}</div>
          <div class="wordmark">Asmbly</div>
        </div>
      </div>
      <div class="headline-block">
        <h1 class="headline">{h_lead} <span class="muted">{h_muted}</span></h1>
      </div>
    </div>

    <div class="stage">
      {body_html}
    </div>

    <div class="footer">
      <span>{footer_left}</span>
      <span class="url">{footer_right}</span>
    </div>
  </div>
</body>
</html>"""


def _render_hero_metric(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    metric = _esc(post["metric"])
    unit = _esc(post.get("metric_unit", ""))
    label = _esc(post["metric_label"])
    sub = _esc(post.get("metric_sub", ""))

    unit_html = f'<span class="metric-unit">{unit}</span>' if unit else ""
    sub_html = f'<div class="metric-sub">{sub}</div>' if sub else ""

    extra_css = f"""
    .hero-wrap {{
      display: flex;
      flex-direction: column;
      gap: 36px;
      padding: 20px 0;
    }}
    .metric-row {{
      display: flex;
      align-items: baseline;
      gap: 18px;
    }}
    .metric-num {{
      font-size: 216px;
      font-weight: 300;
      line-height: 0.92;
      letter-spacing: -0.055em;
      font-variant-numeric: tabular-nums;
      color: {t['primary']};
    }}
    .metric-unit {{
      font-size: 54px;
      font-weight: 300;
      letter-spacing: -0.03em;
      color: {t['royal_text']};
    }}
    .connector-row {{
      display: flex;
      align-items: flex-start;
      gap: 28px;
    }}
    .metric-copy {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      max-width: 720px;
    }}
    .metric-label {{
      font-size: 32px;
      font-weight: 400;
      line-height: 1.3;
      letter-spacing: -0.02em;
      color: {t['primary']};
    }}
    .metric-sub {{
      font-size: 25px;
      font-weight: 400;
      line-height: 1.4;
      color: {t['muted']};
    }}
    """

    body = f"""
    <div class="hero-wrap">
      <div class="metric-row">
        <div class="metric-num">{metric}</div>
        {unit_html}
      </div>
      <div class="connector-row">
        <svg width="110" height="44" viewBox="0 0 110 44" fill="none" style="flex-shrink:0; margin-top:6px;">
          <circle cx="14" cy="22" r="11" fill="{t['royal_halo']}" />
          <circle cx="14" cy="22" r="5.5" fill="{t['royal']}" />
          <line x1="25" y1="22" x2="98" y2="22" stroke="{t['royal']}" stroke-width="2" stroke-dasharray="5 5" />
          <path d="M90 14 L100 22 L90 30" stroke="{t['royal']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
        </svg>
        <div class="metric-copy">
          <div class="metric-label">{label}</div>
          {sub_html}
        </div>
      </div>
    </div>
    """
    return _wrap_shell(post, body, extra_css)


def _render_time_bar(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    before_label = _esc(post["before_label"])
    before_value = _esc(post["before_value"])
    after_label = _esc(post["after_label"])
    after_value = _esc(post["after_value"])
    after_pct = max(8, min(40, int(post.get("after_pct", 14))))
    note = _esc(post.get("note", ""))

    extra_css = f"""
    .bars-wrap {{
      display: flex;
      flex-direction: column;
      gap: 56px;
    }}
    .bar-group {{
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .bar-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
    }}
    .bar-label {{
      font-size: 28px;
      font-weight: 400;
      letter-spacing: -0.015em;
      color: {t['muted']};
    }}
    .bar-label.active {{
      color: {t['primary']};
      font-weight: 500;
    }}
    .bar-val {{
      font-size: 32px;
      font-weight: 400;
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.02em;
      color: {t['muted']};
    }}
    .bar-val.active {{
      color: {t['royal_text']};
      font-weight: 500;
    }}
    .track {{
      width: 100%;
      height: 54px;
      border-top: 1px solid {t['border']};
      border-bottom: 1px solid {t['border']};
      display: flex;
      align-items: center;
      position: relative;
    }}
    .fill-before {{
      width: 100%;
      height: 30px;
      background: {t['muted_bar']};
      border-radius: 4px;
    }}
    .fill-after {{
      width: {after_pct}%;
      height: 30px;
      background: {t['royal']};
      border-radius: 4px;
    }}
    .connector-note {{
      display: flex;
      align-items: center;
      gap: 20px;
      margin-top: 8px;
    }}
    .note-text {{
      font-size: 26px;
      font-weight: 400;
      line-height: 1.35;
      color: {t['secondary']};
    }}
    """

    body = f"""
    <div class="bars-wrap">
      <div class="bar-group">
        <div class="bar-head">
          <span class="bar-label">{before_label}</span>
          <span class="bar-val">{before_value}</span>
        </div>
        <div class="track">
          <div class="fill-before"></div>
        </div>
      </div>

      <svg width="936" height="56" viewBox="0 0 936 56" fill="none">
        <line x1="68" y1="2" x2="68" y2="44" stroke="{t['royal']}" stroke-width="2" stroke-dasharray="5 5" />
        <path d="M59 35 L68 46 L77 35" stroke="{t['royal']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
      </svg>

      <div class="bar-group">
        <div class="bar-head">
          <span class="bar-label active">{after_label}</span>
          <span class="bar-val active">{after_value}</span>
        </div>
        <div class="track">
          <div class="fill-after"></div>
        </div>
      </div>

      <div class="connector-note">
        <svg width="28" height="28" viewBox="0 0 28 28" fill="none" style="flex-shrink:0;">
          <circle cx="14" cy="14" r="11" fill="{t['royal_halo']}" />
          <circle cx="14" cy="14" r="5" fill="{t['royal']}" />
        </svg>
        <div class="note-text">{note}</div>
      </div>
    </div>
    """
    return _wrap_shell(post, body, extra_css)


def _render_vertical_flow(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    steps = post["steps"]

    extra_css = f"""
    .flow-wrap {{
      position: relative;
      display: flex;
      flex-direction: column;
      gap: 64px;
      padding: 16px 0;
    }}
    .flow-step {{
      display: flex;
      align-items: flex-start;
      gap: 44px;
      position: relative;
    }}
    .node-col {{
      width: 52px;
      display: flex;
      flex-direction: column;
      align-items: center;
      flex-shrink: 0;
      padding-top: 8px;
    }}
    .step-body {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1;
      padding-bottom: 24px;
      border-bottom: 1px solid {t['border']};
    }}
    .flow-step:last-child .step-body {{
      border-bottom: none;
      padding-bottom: 0;
    }}
    .step-kicker {{
      font-size: 24px;
      font-weight: 500;
      color: {t['royal_text']};
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.01em;
    }}
    .step-title {{
      font-size: 38px;
      font-weight: 400;
      line-height: 1.18;
      letter-spacing: -0.025em;
      color: {t['primary']};
    }}
    .step-desc {{
      font-size: 25px;
      font-weight: 400;
      line-height: 1.4;
      color: {t['muted']};
    }}
    .spine-svg {{
      position: absolute;
      left: 0;
      top: 0;
      width: 52px;
      height: 100%;
      pointer-events: none;
    }}
    """

    rows_html = []
    total = len(steps)
    for idx, step in enumerate(steps, start=1):
        is_last = idx == total
        node_svg = f"""
        <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
          <circle cx="18" cy="18" r="14" fill="{t['royal_halo']}" />
          <circle cx="18" cy="18" r="6.5" fill="{t['royal']}" />
        </svg>
        """
        stem_svg = (
            ""
            if is_last
            else f"""
        <svg width="36" height="92" viewBox="0 0 36 92" fill="none" style="margin-top:8px;">
          <line x1="18" y1="0" x2="18" y2="78" stroke="{t['stroke']}" stroke-width="2" stroke-dasharray="5 5" />
          <path d="M11 70 L18 80 L25 70" stroke="{t['royal']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
        </svg>
        """
        )
        rows_html.append(
            f"""
            <div class="flow-step">
              <div class="node-col">{node_svg}{stem_svg}</div>
              <div class="step-body">
                <div class="step-kicker">{_esc(step['tag'])}</div>
                <div class="step-title">{_esc(step['title'])}</div>
                <div class="step-desc">{_esc(step['desc'])}</div>
              </div>
            </div>
            """
        )

    body = f'<div class="flow-wrap">{"".join(rows_html)}</div>'
    return _wrap_shell(post, body, extra_css)


def _render_split_compare(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    left_label = _esc(post["left_label"])
    left_items = post["left_items"]
    right_label = _esc(post["right_label"])
    right_items = post["right_items"]

    extra_css = f"""
    .split-wrap {{
      display: flex;
      flex-direction: column;
      gap: 34px;
      padding: 16px 0;
    }}
    .split-row {{
      display: grid;
      grid-template-columns: 1fr 72px 1fr;
      align-items: center;
    }}
    .col-head {{
      font-size: 24px;
      font-weight: 500;
      letter-spacing: -0.01em;
      padding-bottom: 18px;
      border-bottom: 1px solid {t['border']};
      color: {t['muted']};
    }}
    .col-head.active {{
      color: {t['royal_text']};
      border-bottom: 2px solid {t['royal']};
    }}
    .item {{
      font-size: 29px;
      font-weight: 400;
      line-height: 1.32;
      letter-spacing: -0.02em;
      color: {t['muted']};
    }}
    .item.active {{
      color: {t['primary']};
    }}
    .mid-arrow {{
      display: flex;
      justify-content: center;
      align-items: center;
    }}
    """

    arrow_svg = f"""
    <svg width="52" height="28" viewBox="0 0 52 28" fill="none">
      <line x1="4" y1="14" x2="40" y2="14" stroke="{t['royal']}" stroke-width="2" stroke-dasharray="4 4" />
      <path d="M33 7 L42 14 L33 21" stroke="{t['royal']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none" />
    </svg>
    """

    pair_rows = []
    for l_item, r_item in zip(left_items, right_items):
        pair_rows.append(
            f"""
            <div class="split-row">
              <div class="item">{_esc(l_item)}</div>
              <div class="mid-arrow">{arrow_svg}</div>
              <div class="item active">{_esc(r_item)}</div>
            </div>
            """
        )

    body = f"""
    <div class="split-wrap">
      <div class="split-row">
        <div class="col-head">{left_label}</div>
        <div></div>
        <div class="col-head active">{right_label}</div>
      </div>
      {"".join(pair_rows)}
    </div>
    """
    return _wrap_shell(post, body, extra_css)


def _render_curriculum_grid(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    items = post["items"]

    extra_css = f"""
    .curr-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      column-gap: 48px;
      row-gap: 0;
    }}
    .curr-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 20px 0;
      border-bottom: 1px solid {t['border']};
    }}
    .curr-left {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}
    .curr-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: {t['royal']};
      flex-shrink: 0;
    }}
    .curr-code {{
      font-size: 27px;
      font-weight: 500;
      letter-spacing: -0.02em;
      color: {t['primary']};
    }}
    .curr-region {{
      font-size: 23px;
      font-weight: 400;
      color: {t['muted']};
    }}
    """

    rows = []
    for item in items:
        rows.append(
            f"""
            <div class="curr-row">
              <div class="curr-left">
                <span class="curr-dot"></span>
                <span class="curr-code">{_esc(item['code'])}</span>
              </div>
              <span class="curr-region">{_esc(item['region'])}</span>
            </div>
            """
        )

    body = f'<div class="curr-grid">{"".join(rows)}</div>'
    return _wrap_shell(post, body, extra_css)


def _render_platform_spine(post: dict) -> str:
    t = _theme_vars(post.get("theme", "light"))
    products = post["products"]

    extra_css = f"""
    .spine-wrap {{
      display: flex;
      flex-direction: column;
      gap: 44px;
      padding: 12px 0;
    }}
    .prod-row {{
      display: flex;
      align-items: flex-start;
      gap: 36px;
    }}
    .prod-dot-col {{
      width: 40px;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding-top: 8px;
      flex-shrink: 0;
    }}
    .prod-content {{
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 10px;
      padding-bottom: 34px;
      border-bottom: 1px solid {t['border']};
    }}
    .prod-row:last-child .prod-content {{
      border-bottom: none;
      padding-bottom: 0;
    }}
    .prod-head {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 16px;
    }}
    .prod-name {{
      font-size: 40px;
      font-weight: 400;
      letter-spacing: -0.025em;
      color: {t['primary']};
    }}
    .prod-status {{
      font-size: 23px;
      font-weight: 500;
      color: {t['muted']};
    }}
    .prod-status.live {{
      color: {t['royal_text']};
    }}
    .prod-desc {{
      font-size: 26px;
      font-weight: 400;
      line-height: 1.38;
      color: {t['muted']};
    }}
    """

    rows = []
    total = len(products)
    for idx, prod in enumerate(products, start=1):
        live = bool(prod.get("live"))
        dot_fill = t["royal"] if live else t["muted"]
        halo_fill = t["royal_halo"] if live else "transparent"
        status_cls = "prod-status live" if live else "prod-status"
        stem = (
            ""
            if idx == total
            else f'<svg width="32" height="84" viewBox="0 0 32 84" fill="none" style="margin-top:8px;"><line x1="16" y1="0" x2="16" y2="84" stroke="{t["stroke"]}" stroke-width="1.8" stroke-dasharray="5 5" /></svg>'
        )
        rows.append(
            f"""
            <div class="prod-row">
              <div class="prod-dot-col">
                <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
                  <circle cx="16" cy="16" r="13" fill="{halo_fill}" />
                  <circle cx="16" cy="16" r="6" fill="{dot_fill}" />
                </svg>
                {stem}
              </div>
              <div class="prod-content">
                <div class="prod-head">
                  <span class="prod-name">{_esc(prod['name'])}</span>
                  <span class="{status_cls}">{_esc(prod['status'])}</span>
                </div>
                <div class="prod-desc">{_esc(prod['desc'])}</div>
              </div>
            </div>
            """
        )

    body = f'<div class="spine-wrap">{"".join(rows)}</div>'
    return _wrap_shell(post, body, extra_css)


RENDERERS = {
    "hero_metric": _render_hero_metric,
    "time_bar": _render_time_bar,
    "vertical_flow": _render_vertical_flow,
    "split_compare": _render_split_compare,
    "curriculum_grid": _render_curriculum_grid,
    "platform_spine": _render_platform_spine,
}


def render_post_html(post: dict) -> str:
    layout = post["layout"]
    if layout not in RENDERERS:
        raise ValueError(f"Unknown layout '{layout}'. Valid layouts: {', '.join(RENDERERS)}")
    return RENDERERS[layout](post)
