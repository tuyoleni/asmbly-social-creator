# Asmbly Social Creator

Zero-extra-API automated 2x Retina social graphic renderer and cloud publisher for **Asmbly** (`asmbly.space`).

Runs free on **GitHub Actions** every **Monday to Friday at 1:00 PM CAT (`Africa/Windhoek`, `11:00 UTC`)** with **zero external LLM API keys or extra subscriptions**, using only the 2 keys you already have (`COMPOSIO_CONSUMER_KEY` and `BUFFER_API_KEY`).

Publishes automatically to:
- **Instagram**: `@simeon.json` (pinned to Composio account `instagram_atopic-poss`)
- **LinkedIn Company Page**: [Asmbly](https://www.linkedin.com/company/145312735) via Buffer (`channel_id: 6b132ae08541f09ecb49e92d`)

## How Each Weekday Run Works

1. **Custom Queue First (`queue/`)**: If you drop bespoke Pinterest-inspired posts created in Antigravity (`queue/<slug>.png` + `queue/<slug>.txt`, or `queue/<slug>.html` + `queue/<slug>.txt`), GitHub Actions publishes the next queued post first and moves it into `output/`.
2. **Built-in Verified Library (`library/posts.json` + `scripts/templates.py`)**: When `queue/` is empty, it selects the next unpublished verified Asmbly post (15 pre-QA'd weekday posts across 6 distinct Swiss editorial layouts, alternating light `#f6f9fc` and matte dark navy `#0f1a26`).
3. **Strict 2x Retina Render + DOM QA (`scripts/render.py --strict`)**: Renders `1080x1350` at `2x` (`2160x2700`), injects the real unmodified `brand/asmbly.svg` logo and local `Inter` variable font, and enforces `>=20px` mobile-legible typography and zero clipping.
4. **Live Publish (`scripts/publish.py`)**: Posts simultaneously to Instagram (`@simeon.json`) and the Asmbly LinkedIn Company Page, then logs live URLs in `seen.json`.

## Setup (2 Minutes, Zero New Accounts)

### 1. Push to a **private** GitHub repository
```bash
git remote add origin https://github.com/<your-username>/asmbly-social-creator.git
git push -u origin main
```

### 2. Add ONLY Your 2 Existing Keys as Secrets
In GitHub, open **Settings → Secrets and variables → Actions → New repository secret**:

| Secret Name | Value |
| --- | --- |
| `COMPOSIO_CONSUMER_KEY` | Your existing Composio Connect key (`ck_...`) |
| `BUFFER_API_KEY` | Your existing Buffer GraphQL API key |

### 3. Test with a Dry Run
1. Open **Actions → Daily Asmbly Social Post → Run workflow**.
2. Set `dry_run` to `true` and click **Run workflow**.
3. Inspect the uploaded `asmbly-social-output-*` artifact, then let the weekday 1:00 PM CAT schedule run hands-off.
