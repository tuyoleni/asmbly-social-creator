#!/usr/bin/env python3
"""
Asmbly Social Creator — Zero-LLM-API Cloud Publisher (GitHub Actions).

Requires ONLY the 2 keys you already have (zero Gemini/OpenAI API keys):
  - COMPOSIO_CONSUMER_KEY (Instagram @simeon.json)
  - BUFFER_API_KEY (Asmbly LinkedIn Company Page)

Execution priority on each scheduled weekday run:
  1. Custom queue (`queue/`): If you dropped any bespoke Pinterest-inspired
     post (`<slug>.png` + `<slug>.txt`, or `<slug>.html` + `<slug>.txt`) into
     `queue/`, publishes the oldest queued post first and moves it to `output/`.
  2. Verified editorial library (`library/posts.json` + `scripts/templates.py`):
     Picks the next unpublished Asmbly post, renders a 2x Retina 4:5 PNG
     (2160x2700) via `scripts/render.py --strict` (real local Inter + unmodified
     `brand/asmbly.svg` + >=20px mobile-legible DOM QA), and publishes live to
     BOTH Instagram and Asmbly LinkedIn Company Page.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SEEN_PATH = PROJECT_ROOT / "seen.json"
BRAND_DIR = PROJECT_ROOT / "brand"
OUTPUT_DIR = PROJECT_ROOT / "output"
QUEUE_DIR = PROJECT_ROOT / "queue"
LIBRARY_PATH = PROJECT_ROOT / "library" / "posts.json"

sys.path.insert(0, str(SCRIPT_DIR))
from publish import BufferClient  # noqa: E402
from templates import render_post_html  # noqa: E402


def strip_dashes(text: str) -> str:
    text = text.replace("—", ", ").replace("–", ", ")
    text = re.sub(r"\s+-\s+", ", ", text)
    return text


def find_next_queued_item() -> dict | None:
    if not QUEUE_DIR.exists():
        return None
    txt_files = sorted(p for p in QUEUE_DIR.glob("*.txt") if p.is_file())
    for txt_path in txt_files:
        stem = txt_path.stem
        png_path = QUEUE_DIR / f"{stem}.png"
        html_path = QUEUE_DIR / f"{stem}.html"
        if png_path.exists():
            return {"mode": "queue_png", "slug": stem, "png": png_path, "txt": txt_path}
        if html_path.exists():
            return {"mode": "queue_html", "slug": stem, "html": html_path, "txt": txt_path}
    return None


def pick_next_library_post(seen: dict, post_id: str | None = None) -> dict:
    library = json.loads(LIBRARY_PATH.read_text(encoding="utf-8"))
    if post_id:
        for post in library:
            if post["id"] == post_id or post["slug"] == post_id:
                return post
        raise SystemExit(f"Library post '{post_id}' not found in {LIBRARY_PATH}")

    used_ids = {str(p.get("pin_id")) for p in seen.get("used_pins", [])}
    for post in library:
        if post["id"] not in used_ids:
            return post

    # All library posts published once: cycle cleanly from the start with a cycle suffix
    cycle_idx = len(seen.get("used_pins", [])) % len(library)
    return library[cycle_idx]


def render_html_strict(html_code: str, caption_text: str, slug: str, date_str: str, out_dir: Path) -> dict:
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
    if proc.returncode != 0:
        raise RuntimeError(f"render.py --strict failed (rc={proc.returncode}): {proc.stdout}\n{proc.stderr}")
    return json.loads(proc.stdout)


def test_all_library(out_dir: Path) -> int:
    library = json.loads(LIBRARY_PATH.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    today_str = dt.date.today().isoformat()
    results = []
    failures = []
    for post in library:
        # Enforce zero em/en dashes in library copy too
        raw_blob = json.dumps(post, ensure_ascii=False)
        if "—" in raw_blob or "–" in raw_blob or " - " in raw_blob:
            failures.append({"id": post["id"], "error": "Contains forbidden dash punctuation"})
            continue
        html_code = render_post_html(post)
        try:
            res = render_html_strict(html_code, post["caption"], post["slug"], today_str, out_dir)
            results.append(
                {
                    "id": post["id"],
                    "layout": post["layout"],
                    "theme": post.get("theme", post.get("palette", "photo")),
                    "png": res["png_path"],
                    "min_font_px": res["qa"].get("min_font_size_px"),
                    "ok": res["qa"].get("ok"),
                }
            )
        except Exception as exc:
            failures.append({"id": post["id"], "error": str(exc)})
    print(json.dumps({"ok": len(failures) == 0, "total": len(library), "passed": len(results), "failures": failures, "results": results}, indent=2))
    return 0 if not failures else 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-LLM-API autonomous Asmbly social runner.")
    parser.add_argument("--dry-run", action="store_true", help="Render & QA without publishing live")
    parser.add_argument("--post-id", default=None, help="Optional specific library post ID or slug")
    parser.add_argument("--test-all-library", type=Path, default=None, help="Render all library posts into a directory and run strict DOM QA")
    args = parser.parse_args()

    if args.test_all_library is not None:
        return test_all_library(args.test_all_library)

    seen = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
    today_str = dt.date.today().isoformat()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    queued = None if args.post_id else find_next_queued_item()
    source_id = ""
    slug = ""
    final_png: Path
    final_txt: Path
    queue_cleanup: list[Path] = []

    if queued:
        slug = re.sub(r"[^a-z0-9-]+", "-", queued["slug"].lower()).strip("-")
        source_id = f"queue-{slug}"
        caption_text = strip_dashes(queued["txt"].read_text(encoding="utf-8")).strip()
        if queued["mode"] == "queue_png":
            final_png = OUTPUT_DIR / f"{today_str}-{slug}.png"
            final_txt = OUTPUT_DIR / f"{today_str}-{slug}.txt"
            shutil.copy2(queued["png"], final_png)
            final_txt.write_text(caption_text + "\n", encoding="utf-8")
            queue_cleanup = [queued["png"], queued["txt"]]
        else:
            html_code = queued["html"].read_text(encoding="utf-8")
            render_info = render_html_strict(html_code, caption_text, slug, today_str, OUTPUT_DIR)
            final_png = Path(render_info["png_path"])
            final_txt = Path(render_info["caption_path"])
            queue_cleanup = [queued["html"], queued["txt"]]
    else:
        post = pick_next_library_post(seen, post_id=args.post_id)
        source_id = post["id"]
        slug = post["slug"]
        html_code = render_post_html(post)
        render_info = render_html_strict(html_code, post["caption"], slug, today_str, OUTPUT_DIR)
        final_png = Path(render_info["png_path"])
        final_txt = Path(render_info["caption_path"])

    pub_cmd = [
        sys.executable,
        str(SCRIPT_DIR / "publish.py"),
        "--image",
        str(final_png),
        "--caption-file",
        str(final_txt),
        "--platform",
        "both",
    ]
    if not args.dry_run:
        pub_cmd.append("--publish")

    pub_proc = subprocess.run(pub_cmd, capture_output=True, text=True, check=False)
    pub_res = json.loads(pub_proc.stdout) if pub_proc.stdout.strip().startswith("{") else {"raw": pub_proc.stdout, "stderr": pub_proc.stderr}
    if pub_proc.returncode != 0 or (not args.dry_run and not pub_res.get("ok")):
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "Publishing failed",
                    "returncode": pub_proc.returncode,
                    "publish_result": pub_res,
                },
                indent=2,
            )
        )
        return 3

    ig_url = ((pub_res.get("platforms") or {}).get("instagram") or {}).get("permalink")
    li_url = None
    li_post_id = (((pub_res.get("platforms") or {}).get("linkedin") or {}).get("post") or {}).get("id")
    if li_post_id and not args.dry_run and os.environ.get("BUFFER_API_KEY"):
        time.sleep(6)
        buf = BufferClient(os.environ["BUFFER_API_KEY"])
        st = buf.gql(
            "query($id: PostId!) { post(input: { id: $id }) { id status externalLink } }",
            {"id": li_post_id},
        )
        li_url = ((st.get("data") or {}).get("post") or {}).get("externalLink")

    if not args.dry_run:
        for p in queue_cleanup:
            p.unlink(missing_ok=True)
        seen.setdefault("used_pins", []).append(
            {
                "pin_id": source_id,
                "date": today_str,
                "slug": slug,
                "ratio": "4:5",
                "output_png": f"output/{final_png.name}",
                "output_txt": f"output/{final_txt.name}",
                "instagram_url": ig_url,
                "linkedin_url": li_url,
            }
        )
        SEEN_PATH.write_text(json.dumps(seen, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "source_id": source_id,
                "png": str(final_png),
                "caption_file": str(final_txt),
                "instagram_url": ig_url,
                "linkedin_url": li_url,
                "publish_result": pub_res,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
