---
name: asmbly-social-creator
description: Automates creating ready-to-post 2x Retina social media graphics (PNG) and matching captions (TXT) for Asmbly (asmbly.space). Discovers unseen Pinterest editorial/SaaS layout inspiration, strips 100% of original branding, rebuilds the structure in code using real Asmbly brand tokens, local SVG logo mark, SVG connector system, and verified facts, renders via headless Playwright, and runs visual self-QA before finishing.
---
# Asmbly Social Creator (`asmbly-social-creator`)

Automates producing clean, publication-grade social media graphics and captions for **Asmbly** (`asmbly.space`).

## Workspace & Files

Base directory: `/home/antigravity/asmbly-social-creator`.

- `brand/asmbly.svg` — Real, unmodified Asmbly logo mark from `https://asmbly.space/asmbly.svg`.
- `brand/asmbly-icon.svg` — Real, unmodified royal-blue (`#266DF0`) icon badge from `https://asmbly.space/favicon/icon.svg`.
- `brand/tokens.json` — Real `asmbly.space` design tokens (Inter `300` display voice, light band `#f6f9fc` / white `#ffffff` + matte dark navy `#0f1a26`, 4-column architectural `.guides` hairlines, `oklch` 5E pill palette, refined SVG connectors).
- `brand/facts.json` — Verified Asmbly facts, products, stats, 11 native curriculums, copy rules, and banned clichés.
- `brand/fonts/Inter-Variable.woff2` — Real Inter variable font from `asmbly.space` (auto-injected by `render.py`).
- `seen.json` — Tracks `board_rss_url` (optional) and every used Pinterest `pin_id` so no inspiration pin is ever repeated.
- `scripts/render.py` — Single Playwright render script exporting 2x Retina PNGs (`4:5`, `9:16`, `16:9`) + matching `.txt` captions + automated DOM QA.
- `output/<YYYY-MM-DD>-<slug>.png` & `output/<YYYY-MM-DD>-<slug>.txt` — Final deliverables.

---

## Core Design Standard (One Focus, Zero Noise)

Before writing a single line of HTML, ask: **"If I scrolled past this online next to the Pinterest reference, does it have the same quiet visual restraint — and focus on ONE single thing?"**

### Graphic vs. Caption Split (NON-NEGOTIABLE)
- **The graphic = ONE single idea**, scannable in under 2 seconds. Never try to explain the whole company or dump every fact from `facts.json` onto one image.
- **The caption (`.txt`) = all supporting context, extra stats, and the CTA.**
- **Hard graphic word budget:** Aim for **15–45 words total** across the entire graphic (title + diagram labels). If you are writing full paragraphs or listing 5 unrelated facts on the canvas, stop and cut 70% of it.

### Never Build AI-SaaS Landing-Page Noise
- **No fake website chrome:** No navbars, no glowing status pills (`• PLANNER · WORKFLOW`), no `01 /` sci-fi kickers, no giant blue `"Free trial →"` buttons pasted onto the image.
- **No box-in-a-box containers:** If the reference diagram floats directly on an open canvas, draw it directly on the canvas — never trap it inside a rounded container card.
- **No stat-bar dumping:** Never bolt a 3-column KPI strip (`500+`, `4.8/5`, `11`) onto the bottom of a diagram or timeline graphic. If the post is a stat card, pick **one** hero stat.
- **Real Asmbly typography:** Use **Inter Light (`font-weight: 300`)** for display titles with calm two-tone contrast (`#0f1b26` + `#5f6c79` on light; `#ffffff` + `rgba(255,255,255,0.52)` on flat matte `#0f1a26`), matching live `asmbly.space`. Avoid heavy `600`/`700` startup-template headlines and neon background glows.
- **Match the reference's whitespace:** Preserve 60–75% open breathing canvas on minimalist diagrams, timelines, flowcharts, and stat cards.

---

## Mandatory 6-Step Workflow

Execute all six steps in order on every run. Never skip Step 6 (Visual Self-QA).

### Step 1: Pull Unseen Inspiration from Pinterest (Composio)

1. Read `seen.json` first and load `pinterest_board_id` (`704954216612659448`, **Asmbly Design Inspo**) and `used_pins[].pin_id`.
2. Pull inspiration strictly from Pinterest via Composio (never waste time scraping unrelated sites, and never pull memes from `Quick Saves`):
   - **Explicit pin URL** provided by the user (check `seen.json` first).
   - **Your curated Pinterest board (`Asmbly Design Inspo`, ID `704954216612659448`):** Call `PINTEREST_LIST_PINS` via Composio (`COMPOSIO_CONSUMER_KEY` / `~/.composio_consumer_key`), filter to `board_id == "704954216612659448"`, and pick the next pin ID not in `seen.json`.
   - **Train the Pinterest algorithm:** Whenever a new Pinterest reference pin URL is used, save it onto `Asmbly Design Inspo` (`board_id: "704954216612659448"`) via `PINTEREST_CREATE_PIN` (uploading via `image_base64`, omitting `pinterest.com` in `link`) so Pinterest continuously feeds matching editorial SaaS/Swiss layouts.
3. Download the chosen pin's image to `/tmp/pin-<id>.jpg` and inspect it visually with `view_file`.
4. **Target aspect ratio:** Default to **`4:5` (`1080×1350` → `2160×2700` at 2x Retina)** for Instagram and LinkedIn feed posts unless the user explicitly asks for `9:16` (Stories/Reels) or `16:9` (X/YouTube landscape).

---

### Step 2: Extract Structure Only (Zero Original Branding)

Decompose **only** the reference pin's visual architecture:
- **Composition & density:** How much of the canvas is empty breathing space? Does the diagram sit directly on the canvas or inside grid cells?
- **Geometry & aspect adaptation:** Axis orientation, staggered stem lengths, line weight, dot/node scale, pill proportions, and label placement. When adapting a wide horizontal reference (e.g., a horizontal timeline) to a portrait `4:5` or `9:16` canvas, **rotate the spine 90° to run vertically** rather than shrinking the diagram or abandoning `4:5`.
- **Visual rhythm:** What is the single focal point, and what stays quiet in the margins?

**Strict Stripping Rule:** Remove **100%** of the pin's original branding, colors, fonts, icons, logos, and copy. Rebuild strictly from structure.

---

### Step 3: Apply Real Asmbly Branding

Read `brand/tokens.json` (if a local `asmbly.space` repo is mounted in the workspace, check its CSS variables first and sync any updates into `brand/tokens.json`).

- **Surfaces:**
  - **Light architectural canvas (primary Asmbly identity):** `#ffffff` or `#f6f9fc` with faint 4-column vertical `.guides` (`#0f1b2612`) and `#e6e9ed` hairline dividers.
  - **Dark architectural navy (for high-contrast system/architecture diagrams):** Flat matte `#0f1a26` with faint `.guides-dark` (`#ffffff0f`) — no loud neon gradients.
  - Mark full-bleed background/grid/connector layers with `data-bleed="true"`.
- **Typography & Mobile-Feed Legibility (NON-NEGOTIABLE):**
  - `Inter` (auto-injected locally by `render.py`).
  - Display titles: **weight `300`** (`54px–68px`, `letter-spacing: -0.03em`, `line-height: 1.12`), using Asmbly's signature two-tone sentence split (primary ink + muted ink).
  - **NEVER use tiny unreadable text:** On a `1080px` canvas (viewed at ~`360px` on a phone), **all diagram/stat labels MUST be `>= 24px`** with strong contrast (`>= 0.78` alpha on dark, `#2f3c49`+ on light), and **even quiet footer text MUST be `>= 20px`**. `render.py --strict` enforces `< 20px` as an automatic QA failure.
  - Always apply `font-variant-numeric: tabular-nums` to numbers and percentages.
- **Real 5E Pill Palette (exact `oklch` from `asmbly.space/en/planner`):**
  - `Engage`: `oklch(0.8 0.15 80)` / `#1f2023`
  - `Explore`: `oklch(0.74 0.14 155)` / `#1f2023`
  - `Explain`: `oklch(0.72 0.14 250)` / `#1f2023`
  - `Elaborate`: `oklch(0.72 0.13 295)` / `#1f2023`
  - `Evaluate`: `oklch(0.72 0.13 22)` / `#1f2023`
- **Real Local Asmbly SVG Logo (NON-NEGOTIABLE):**
  - **NEVER** redraw, trace, or approximate the Asmbly logo path.
  - Always use `{{ASMBLY_LOGO_SVG}}` (monochrome mark inheriting `color`) or `{{ASMBLY_ICON_SVG}}` (royal-blue rounded badge) inside a sized wrapper. `render.py` injects the unmodified SVG from `brand/` and verifies path integrity.
  - Keep branding quiet and architectural (small lockup in one corner + subtle `asmbly.space` domain).
- **Refined SVG Connector System:**
  - **Hairline solid lines:** `1.25px` (`#9aa6b4` light / `rgba(255,255,255,0.24)` dark; `#266df0` when highlighting an active path).
  - **Fine dashed stems:** `1.25px`, `stroke-dasharray="3 3"` (`#8b96a2` light / `rgba(255,255,255,0.28)` dark).
  - **Directional arrows:** crisp minimal open-chevron (`stroke-width="1.4"`, `stroke-linecap="round"`).
  - **Royal-blue anchor nodes:** refined `r="4.5"` `#266df0` dot with subtle `r="8.5"` `rgba(38,109,240,0.16)` halo (or crisp solid `#0f1b26` / `#266df0` dots matching the pin's delicacy).

---

### Step 4: Ground in Real Facts & Clean Human Copy

Read `brand/facts.json` before writing any copy.

- **Copywriting standard (NON-NEGOTIABLE):**
  - Write clean, plain, human sentences that anyone understands in one read.
  - **NEVER use em-dashes (`—`), en-dashes (`–`), or spaced dash breaks (` - `)** in graphics or captions. Use periods, commas, or line breaks instead.
  - Zero banned clichés (`revolutionize`, `game-changer`, `supercharge`, `unlock`, `seamless`, etc.).
- **On the graphic:** Minimal, high-signal labels focused on **one single idea** (15–45 words total). Never fabricate stats, quotes, or product availability (`Desk` and `Logbook` are always labeled `coming soon` if shown).
- **In the matching caption (`output/<date>-<slug>.txt`):**
  - Clear, natural opening sentence about the single topic in the graphic.
  - 2 to 3 short, easy-to-read sentences grounded strictly in `brand/facts.json`.
  - Clean CTA: `Try Planner free for 30 days at asmbly.space.`

---

### Step 5: Render Pixel-Exact Assets via Code

1. Write a self-contained HTML/CSS/SVG file (`/tmp/<slug>.html`) at exact logical viewport dimensions:
   - `4:5`: `1080×1350` → `2160×2700` PNG (2x Retina)
   - `9:16`: `1080×1920` → `2160×3840` PNG (2x Retina)
   - `16:9`: `1920×1080` → `3840×2160` PNG (2x Retina)
2. Run the single render script:
   ```bash
   python3 /home/antigravity/asmbly-social-creator/scripts/render.py \
     --html /tmp/<slug>.html \
     --ratio <4:5|9:16|16:9> \
     --slug <slug> \
     --date $(date +%F) \
     --caption-file /tmp/<slug>.txt \
     --strict
   ```
3. Verify `qa.ok == true` in the JSON output before proceeding.

---

### Step 6: Visual Self-QA & State Update (Mandatory)

1. Visually inspect `output/<date>-<slug>.png` side-by-side in mind against the downloaded Pinterest reference using `view_file`. Check all seven gates:
   - [ ] **Reference fidelity (restraint & composition):** Does the density, whitespace, and visual calm genuinely match the reference pin — with zero bolted-on landing-page clutter, CTA buttons, or stat-bar bloat?
   - [ ] **No clipping or stem collisions:** Zero text overlapping connector lines, zero awkward wraps, zero cut-off text.
   - [ ] **Asmbly authenticity:** Real `Inter 300` editorial voice, authentic surfaces (`#f6f9fc`/`#ffffff` or matte `#0f1a26`), real `oklch` 5E pills, subtle architectural guides.
   - [ ] **Alignment & precision:** Connectors terminate cleanly on nodes; grid proportions feel intentional.
   - [ ] **Contrast & legibility:** Every label reads effortlessly when viewed at feed scale.
   - [ ] **Logo accuracy:** Real unmodified local Asmbly SVG mark, crisp and proportional.
   - [ ] **Factual accuracy:** 100% grounded in `brand/facts.json`, zero original pin branding residue.
2. **Fix and re-render automatically** if ANY gate fails.
3. Once visual QA passes, append the pin to `seen.json` (`pin_id`, `pin_url`, `date`, `slug`, `ratio`, `output_png`, `output_txt`) and delete temporary `/tmp/` files.

---

### Optional Step 7: Auto-Publish (Instagram via Composio + Asmbly LinkedIn via Buffer)

When the user asks to auto-post (or on a daily schedule), use `scripts/publish.py`. Account routing lives in `brand/publishing.json` (zero secrets on disk):
- **Instagram (`@simeon.json`, alias `asmbly`):** via Composio Connect (`COMPOSIO_CONSUMER_KEY` or `~/.composio_consumer_key`).
- **Asmbly LinkedIn Company Page (`asmblyeducation`, `145312735`):** via Buffer GraphQL API (`BUFFER_API_KEY`, channel `6b132ae08541f09ecb49e92d`), attaching the rendered graphic via a clean HTTPS image URL.

- **Check active connections:**
  ```bash
  python3 /home/antigravity/asmbly-social-creator/scripts/publish.py --status
  ```
- **Safe dry-run (default):**
  ```bash
  python3 /home/antigravity/asmbly-social-creator/scripts/publish.py \
    --image output/<YYYY-MM-DD>-<slug>.png \
    --caption-file output/<YYYY-MM-DD>-<slug>.txt \
    --platform both
  ```
- **Publish live to both Instagram & Asmbly LinkedIn Company Page:**
  ```bash
  python3 /home/antigravity/asmbly-social-creator/scripts/publish.py \
    --image output/<YYYY-MM-DD>-<slug>.png \
    --caption-file output/<YYYY-MM-DD>-<slug>.txt \
    --platform both \
    --publish
  ```