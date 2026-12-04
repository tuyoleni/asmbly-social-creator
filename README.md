# Asmbly Social Creator

100% Pinterest-driven, zero-reused-templates 2x Retina social graphic creator and publisher for **Asmbly** (`asmbly.space`).

Every single post is a **1-of-1 build** faithfully adapted from whatever unseen inspiration pin is discovered on Pinterest — never recycled templates or generic charts — stripped of 100% original branding and rebuilt cleanly in Asmbly's bright editorial identity (`>=28px` mobile-legible text, optical centering, zero fake carousel cues, real `brand/asmbly.svg`, and verified facts).

Publishes automatically Mon–Fri at **1:00 PM CAT (`Africa/Windhoek`, `11:00 UTC`)** to:
- **Instagram**: `@simeon.json` (Composio Connect `instagram_atopic-poss`)
- **LinkedIn Company Page**: [Asmbly](https://www.linkedin.com/company/145312735) via Buffer (`6b132ae08541f09ecb49e92d`)

## How It Works (Zero Reused Templates)

1. **Antigravity Queue First (`queue/`):** Whenever you use Antigravity with the `asmbly-social-creator` skill to pull unseen Pinterest pins and craft 1-of-1 bespoke designs, drop `<slug>.png` (or `.html`) + `<slug>.txt` (and optional `<slug>.json` with `pin_id`/`pin_url`) into `queue/` and push to `main`. GitHub Actions publishes 1 queued post per weekday and moves it to `output/`.
2. **Autonomous Pinterest Self-Discovery (`scripts/discover_pins.py` + `scripts/generate_from_pin.py`):** When `queue/` is empty and `GEMINI_API_KEY` is configured in GitHub Actions secrets, GitHub Actions itself:
   - Pulls the next unseen pin from your `Asmbly Design Inspo` Pinterest board (`704954216612659448`)
   - Sends the actual pin image to Gemini Vision to code a brand-new 1-of-1 HTML/CSS layout copying that exact pin in Asmbly's brand
   - Renders `2160×2700` (2x Retina `4:5`) via `scripts/render.py --strict` (`>=28px` mobile floor + zero fake carousel cues)
   - Runs Vision Visual Self-QA comparing the rendered PNG against the reference pin (auto-fixing until spotless)
   - Publishes live to Instagram + LinkedIn and records `pin_id` in `seen.json`

## GitHub Actions Secrets

| Secret Name | Required | Purpose |
| --- | --- | --- |
| `COMPOSIO_CONSUMER_KEY` | Yes | Pinterest self-discovery (`Asmbly Design Inspo`) + Instagram publishing |
| `BUFFER_API_KEY` | Yes | Asmbly LinkedIn Company Page publishing |
| `GEMINI_API_KEY` | Optional (for autonomous mode when `queue/` is empty) | Vision AI to build 1-of-1 HTML layouts directly from unseen Pinterest pins on GitHub Actions |
