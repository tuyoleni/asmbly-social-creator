---
name: asmbly-social-creator
description: Automates creating scroll-stopping 2x Retina social media graphics (PNG) and matching captions (TXT) for Asmbly (asmbly.space). Deterministically self-discovers unseen Pinterest editorial/SaaS layouts, copies proven visual structures while stripping 100% of original branding, rebuilds cleanly in Asmbly's bright editorial identity with mobile-legible typography (>=28px), optical vertical centering, zero fake carousel cues on single-image posts, and verified facts, then renders via headless Playwright with strict visual & DOM self-QA.
---
# Asmbly Social Creator (`asmbly-social-creator`)

Automates producing scroll-stopping, studio-grade social media graphics and captions for **Asmbly** (`asmbly.space`).

## Core Philosophy: Copy Proven Pinterest Architecture, Never Invent Dry Charts

Great social design adapts proven visual structures that already stop thumbs on Pinterest — never generic SaaS pitch-deck bars, KPI strips, or muddy dark filler templates.

- **Self-Discovery First:** Always discover unseen layouts from Pinterest (`Asmbly Design Inspo`, board ID `704954216612659448`) via `scripts/discover_pins.py` (or explicit Pinterest pin URLs).
- **100% Brand Stripping:** Copy ONLY the visual structure, tension, proportion, and craft of the reference pin — strip 100% of original branding, copy, logos, and colors, and rebuild strictly in Asmbly's real design system.
- **One Scroll-Stopping Focus:** Every graphic communicates **one single human idea** in under 2 seconds (15–35 words max on canvas). All supporting context and the CTA go in the `.txt` caption.

---

## Workspace & Files

Base directory: `/home/antigravity/asmbly-social-creator`.

- `scripts/discover_pins.py` — Deterministic Pinterest self-discovery via Composio (`--list-unseen`, `--next`, `--media-type all|image|video`, `--save-image`) covering BOTH static layouts and Pinterest Reels/motion inspiration.
- `scripts/generate_from_pin.py` — 1-of-1 Pinterest-image-to-bespoke-HTML Vision generator + Visual Self-QA (zero reused templates).
- `scripts/render.py` — Strict 2x Retina (`2160×2700`) Playwright renderer for 4:5 graphics (`>=28px` mobile floor + zero fake carousel cues).
- `scripts/render_quote.py` — Asmbly's official Education Quote System renderer (real high-res Wikimedia/public B&W portrait cutout breaking above a rotating Asmbly color block on warm graph paper + tight inline text-hugging quote bands + quiet centered `Asmbly` signature, zero bottom hairline bar).
- `scripts/render_reel.py` + `scripts/audio.py` — Unified 9:16 (`1080×1920`, 30fps) Reels motion renderer + Instagram Reels safe-zone QA + contact-sheet export + warm editorial background music mixed at **exact `50%` volume (`--music-volume 0.50`)**.
- `scripts/daily_run.py` — Unified Pinterest-driven weekday runner handling BOTH 4:5 graphics and 9:16 Reels (`queue/*.mp4`, `queue/*.reel.html`, `queue/*.png`, `queue/*.html`).
- `scripts/publish.py` — Unified auto-publisher to Instagram (Feed Photos + Reels via Composio) and Asmbly LinkedIn Company Page (Images + Native Video via Buffer).
- `brand/layout_references.json` — Catalog of proven Pinterest pin archetypes.
- `brand/backgrounds/` — Bundled sunlit architectural/foliage/dappled-shadow photography for zero-network offline rendering.
- `brand/facts.json` & `brand/tokens.json` — Verified Asmbly facts, metrics, 11 native curriculums, and real `asmbly.space` design tokens.
- `seen.json` — Tracks every used Pinterest `pin_id` and published post/Reel so no pin is ever repeated.

---

## Non-Negotiable Visual & Audio Quality Gates

Every single graphic or Reel — built 1-of-1 from an unseen Pinterest pin by Antigravity or `scripts/generate_from_pin.py` — MUST pass ALL of these rules:

### 1. Bright, Crisp Editorial Surfaces (NEVER Dark Navy Backgrounds)
- Prefer **warm cream (`#faf9f7`)**, **cool architectural stone (`#e9ebef` / `#f4f6f9`)**, **pure white (`#ffffff`)**, **serene sunlit photography** (`brand/backgrounds/foliage-sky.jpg`, `morning-light.jpg`), and **vibrant Asmbly color cards** (`#266df0` royal blue, real 5E `oklch` mint/gold/blue).
- **NEVER use dark navy (`#0f1a26`) as a full-bleed background** on static posts OR Reels. Use `#0f1a26` / `#11161d` strictly for crisp high-contrast typography or cut-out blocks on light canvases.

### 1b. Reels Rules: Calm Focus, Exact Safe Area, and 50% Lo-Fi Audio
- **Calm, uncluttered focus (NEVER busy):** Keep every Reel beat quiet and instantly readable in 0.5 seconds — ONE clear focal message per scene, generous whitespace, never busy scrolling text walls competing behind the message.
- **Exact Video Aspect Ratios & Safe Area (hard QA enforced by `render_reel.py --strict`):**
  - **Instagram Reels:** `9:16` (`1080×1920`); Profile Grid 3:4 crop: `1080×1440` (`y: 240..1680`).
  - **LinkedIn Feed Video:** Native **`4:5` (`1080×1350`)** automatically exported alongside every Reel (`*-linkedin-4x5.mp4`, centered on `y: 200..1550`) so LinkedIn never letterboxes or crops a 9:16 Reel.
  - Keep ALL text and focal UI strictly inside `y: 250..1500` (`top >= 250px`, `bottom <= 1500px` clearing the 420px bottom caption/audio bar) and `x: 80..900` in the lower half (`y > 960`, clearing the 180px right-side like/comment/share rail) / `x: 80..1000` in the upper half.
- **Lo-Fi Music at 50% Volume:** Always mix real Lo-Fi tracks from `brand/audio/` at **`50%` volume (`--music-volume 0.50`)** via `scripts/audio.py` so music sits smoothly beneath the visuals without ever overpowering.
- **Instagram Carousel Music (via Buffer):** Whenever publishing a multi-slide **Instagram carousel** through Buffer, ALWAYS attach a **warm, intentional song that directly matches the post's topic and emotional theme** (never a random or generic track). Search Buffer's Instagram audio catalog (`searchInstagramAudio` / `searchInstagramAudioCatalog`) with theme-relevant queries and attach via `metadata.instagram.audio` (or `metadata.instagram.stickerFields.music` for reminder-based publishing).

### 2. True Mobile-Feed Typography (`>= 28px` Hard Floor on `1080px` Canvas)
An Instagram/LinkedIn `1080×1350` graphic displays at ~`375px` wide on a phone (`0.35x` scale). Anything below `28px` shrinks under `10px` and becomes unreadable:
- **Hard minimum (enforced by `render.py --strict`):** **`>= 28px`** for ALL text, including eyebrows, footers, pills, badges, and card sub-labels (`28px–30px` -> `~10–10.5px` on phone).
- **Card titles / key labels:** **`44px–52px`**.
- **Display headlines:** **`66px–88px`** (and **`150px–176px`** for single-word posters).

### 3. Optical Vertical Centering & Balance
- Never let a focal block or card cluster float up toward the top leaving a dead empty void at the bottom.
- Wrap focal groups inside a balanced centered container (`margin: auto 0;`) so upper and lower breathing space feel intentional and optically centered.

### 4. Never Fake a Carousel on a Single-Image Post
- If the post is a **single image** (not a multi-slide carousel), **NEVER include**:
  - Multi-segment Stories/carousel progress bars or dot indicators
  - `"SWIPE"` pills or `"SWIPE →"` labels
  - Trailing right-pointing swipe arrows (`→`) in the bottom-right footer
- `render.py --strict` automatically fails any single-image post containing `"SWIPE"` or trailing `→` arrows.

### 5. Real Unmodified Asmbly Brand Assets, Broad Topic Variety & Clean Human Copy
- **Logo:** Always inject `{{ASMBLY_LOGO_SVG}}` or `{{ASMBLY_ICON_SVG}}` — never redraw or approximate the mark.
- **Broad topic variety (NEVER hover around "5E"):** Do not keep repeating the "5E" model or the same lesson-plan timer angle. Rotate widely across `content_pillars` in `brand/facts.json`: real teacher life, offline-first classrooms, native local/global curriculums (NIED, CAPS, CBC, ZIMSEC, NERDC, NaCCA, Cambridge, IB, etc.), live classroom delivery, printable worksheets & marking guides, records that keep themselves without double entry, catching learner struggles before test day (`Desk`, Coming soon), school support over surveillance (`Logbook`, Coming soon), and Asmbly's origin story.
- **Zero calendar or regional bias:** Never assume every school has 4 terms (many African & international schools have 3 terms or 2 semesters) or a single hemisphere's school calendar. Keep seasonal/school-year milestones universally inclusive (`first day`, `mid-year`, `exam season`, `holiday break`).
- **NO repetitive bottom hairline/pill footers:** NEVER stamp a generic bottom horizontal divider line (`left text | asmbly.space`) or floating white pill bar across the bottom of posts. Integrate the Asmbly mark organically (or omit URLs on-canvas) exactly as the reference Pinterest pin does.
- **Human classroom voice (NO techy / "software" speak on Instagram):** Never use cold tech jargon like "software", "platform", "SaaS", "workflow", or "AI tools" on `@withasmbly` Instagram graphics. Speak warm, human, real-classroom language about teachers, learners, and school life.
- **100% Pinterest-backed (NEVER improvise generic layouts):** Every single post MUST be faithfully adapted from an actual inspected Pinterest reference — never make up generic text-over-photo or template layouts out of thin air.
- **No em-dashes (`—`), en-dashes (`–`), or spaced dashes (` - `)** in graphics or captions.
- **No banned AI clichés** (`revolutionize`, `game-changer`, `supercharge`, `unlock`, `seamless`, etc.).
- **Strict factual grounding:** Only cite verified facts from `brand/facts.json` (`500+` teachers, `4.8/5` rating, `72%` admin burden, `90s` year plan, `60s` weekly lesson, `11` native curriculums, `30`-day free trial; always label `Desk` and `Logbook` as `Coming soon`).

---

## Mandatory 6-Step Deterministic Workflow

### Step 1: Deterministic Pinterest Self-Discovery
Run `scripts/discover_pins.py` to pull the next unseen pin from `Asmbly Design Inspo` (`704954216612659448`):
```bash
python3 /home/antigravity/asmbly-social-creator/scripts/discover_pins.py --next --out /tmp/next-pin.jpg
```
Inspect `/tmp/next-pin.jpg` with `view_file`. Whenever a great new reference pin is discovered outside the board, train the Pinterest feed by saving it onto the board:
```bash
python3 /home/antigravity/asmbly-social-creator/scripts/discover_pins.py --save-image /tmp/next-pin.jpg --title "Editorial Layout Ref"
```

### Step 2: Extract Structure & Strip 100% Original Branding
Decompose ONLY geometry, whitespace ratio, focal object, contrast, and typography hierarchy. Strip 100% of original copy, colors, fonts, logos, and any carousel UI (if rendering a single image).

### Step 3: Rebuild in Asmbly Design System
Use `Inter` (`brand/fonts/Inter-Variable.woff2`), real `{{ASMBLY_LOGO_SVG}}` / `{{ASMBLY_ICON_SVG}}`, bright/vibrant Asmbly surfaces, `>= 28px` mobile-legible text, and optical vertical centering.

### Step 4: Write Community-First Editorial Captions (UNESCO / GPE Standard)
`@withasmbly` builds a community, not a sales feed. Never end Instagram captions with pushy sales CTAs (`Try free`, `Sign up`, `Link in bio`). Follow the 4-part `@unesco` / `@gpforeducation` editorial cadence:
1. **Expansive Opening Hook (1–2 lines before `...more`):** Open with a thoughtful question, real classroom insight, or crisp two-sentence thesis.
2. **Human Context Paragraph:** Expand *why it matters* in real classrooms and communities — concrete, warm, dignified, zero fluff.
3. **Mission Anchor (`At @withasmbly...`):** Connect naturally to Asmbly's purpose (standing beside teachers and learners, zero SaaS/sales pitch). Use clean, scannable emoji/bullet lines only when sharing concrete verified numbers or milestones.
4. **Noble Closing Conviction or Gratitude + 1–3 Movement Hashtags:** Close with a resonant `"Because..."` statement or genuine `"💙 Thank you..."` line, followed by 1–3 restrained tags (`#WithAsmbly`, `#ForTeachers`, `#EducationMatters`). Never use em-dashes (`—`), en-dashes (`–`), or spaced dashes (` - `).

### Step 5: Render 2x Retina + Automated Strict QA
```bash
python3 /home/antigravity/asmbly-social-creator/scripts/render.py \
  --html /tmp/<slug>.html \
  --ratio 4:5 \
  --slug <slug> \
  --date $(date +%F) \
  --caption-file /tmp/<slug>.txt \
  --strict
```
Verify `qa.ok == true` before proceeding.

### Step 6: Visual Self-QA & Queue/Publish
Inspect the rendered PNG with `view_file` against all quality gates (bright clean surface, mobile-legible `>=28px` text, optical centering, zero fake carousel cues, crisp logo, zero clipping). Fix and re-render until spotless. Drop bespoke approved posts into `queue/<slug>.png` + `queue/<slug>.txt` (or publish directly via `scripts/publish.py --publish`) and record the `pin_id` in `seen.json`.