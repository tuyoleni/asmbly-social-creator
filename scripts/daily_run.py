#!/usr/bin/env python3
"""
Asmbly Social Creator — 100% Pinterest-Driven Daily Publisher (Zero Reused Templates).

Execution priority on every scheduled weekday run:
  1. Custom queue (`queue/`): Publishes the oldest 1-of-1 Pinterest-inspired
     post created by Antigravity (`queue/<slug>.png` + `.txt`, or
     `queue/<slug>.html` + `.txt`), moving it into `output/` and updating
     `seen.json`.
  2. Autonomous Pinterest self-discovery + Vision generation (when `queue/` is
     empty and `GEMINI_API_KEY` is set):
       - Runs `scripts/discover_pins.py --next` to pull the next unseen pin
         from your Pinterest board (`Asmbly Design Inspo`).
       - Runs `scripts/generate_from_pin.py` to build a brand-new 1-of-1 HTML
         layout copying that pin's exact visual structure in Asmbly's brand,
         passing strict >=28px DOM QA + Vision Visual Self-QA.
       - Publishes live to Instagram (`@simeon.json` via Composio) and LinkedIn
         (`Asmbly` Company Page via Buffer), then logs `pin_id` + URLs in
         `seen.json`.
  3. Never falls back to canned/reused templates: if `queue/` is empty and
     `GEMINI_API_KEY` is not set, exits cleanly with instructions.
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
OUTPUT_DIR = PROJECT_ROOT / "output"
QUEUE_DIR = PROJECT_ROOT / "queue"

sys.path.insert(0, str(SCRIPT_DIR))
from generate_from_pin import generate_from_pin, strip_dashes  # noqa: E402
from publish import BufferClient  # noqa: E402


def find_next_queued_item() -> dict | None:
    if not QUEUE_DIR.exists():
        return None
    txt_files = sorted(p for p in QUEUE_DIR.glob("*.txt") if p.is_file())
    for txt_path in txt_files:
        stem = txt_path.stem
        png_path = QUEUE_DIR / f"{stem}.png"
        html_path = QUEUE_DIR / f"{stem}.html"
        meta_path = QUEUE_DIR / f"{stem}.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        if png_path.exists():
            return {"mode": "queue_png", "slug": stem, "png": png_path, "txt": txt_path, "meta_path": meta_path if meta_path.exists() else None, "meta": meta}
        if html_path.exists():
            return {"mode": "queue_html", "slug": stem, "html": html_path, "txt": txt_path, "meta_path": meta_path if meta_path.exists() else None, "meta": meta}
    return None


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


def discover_next_unseen_pin(tmp_dir: Path) -> dict:
    out_img = tmp_dir / "pin.jpg"
    proc = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "discover_pins.py"), "--next", "--out", str(out_img)],
        capture_output=True,
        text=True,
        check=False,
    )
    parsed = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"raw": proc.stdout, "stderr": proc.stderr}
    if proc.returncode != 0 or not parsed.get("ok"):
        raise RuntimeError(f"discover_pins.py failed: {parsed}")
    return parsed["selected"]


def main() -> int:
    parser = argparse.ArgumentParser(description="100% Pinterest-driven Asmbly social runner (zero reused templates).")
    parser.add_argument("--dry-run", action="store_true", help="Render & run QA without publishing live")
    parser.add_argument("--pin-image", type=Path, default=None, help="Optional local Pinterest pin image to generate from directly")
    args = parser.parse_args()

    seen = json.loads(SEEN_PATH.read_text(encoding="utf-8"))
    today_str = dt.date.today().isoformat()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    queued = None if args.pin_image else find_next_queued_item()
    source_id = ""
    pin_url = None
    slug = ""
    final_png: Path
    final_txt: Path
    queue_cleanup: list[Path] = []

    if queued:
        meta = queued["meta"]
        slug = re.sub(r"[^a-z0-9-]+", "-", queued["slug"].lower()).strip("-")
        source_id = str(meta.get("pin_id") or f"queue-{slug}")
        pin_url = meta.get("pin_url")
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
        if queued["meta_path"]:
            queue_cleanup.append(queued["meta_path"])
    else:
        gemini_key = os.environ.get("GEMINI_API_KEY")
        if not gemini_key:
            print(
                json.dumps(
                    {
                        "ok": True,
                        "skipped": True,
                        "reason": "queue/ is empty and GEMINI_API_KEY is not set. Add bespoke Pinterest posts via Antigravity into queue/, or add GEMINI_API_KEY in GitHub Actions secrets for fully autonomous Pinterest-to-HTML generation.",
                    },
                    indent=2,
                )
            )
            return 0

        with tempfile.TemporaryDirectory() as td:
            if args.pin_image:
                pin_path = args.pin_image
                source_id = f"pin-{pin_path.stem}"
                pin_url = None
            else:
                selected = discover_next_unseen_pin(Path(td))
                pin_path = Path(selected["image_path"])
                source_id = str(selected["pin_id"])
                pin_url = selected.get("pin_url")

            seen_slugs = [str(p.get("slug", "")) for p in seen.get("used_pins", [])]
            gen_info = generate_from_pin(
                pin_image=pin_path,
                out_dir=OUTPUT_DIR,
                date_str=today_str,
                api_key=gemini_key,
                seen_slugs=seen_slugs,
            )
            slug = gen_info["slug"]
            final_png = Path(gen_info["png_path"])
            final_txt = Path(gen_info["caption_path"])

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
    plat_results = (pub_res.get("platforms") or {}).values()
    publish_ok = bool(pub_res.get("ok")) or (bool(plat_results) and all(bool(v.get("ok")) for v in plat_results))
    if pub_proc.returncode != 0 or (not args.dry_run and not publish_ok):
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
        entry = {
            "pin_id": source_id,
            "date": today_str,
            "slug": slug,
            "ratio": "4:5",
            "output_png": f"output/{final_png.name}",
            "output_txt": f"output/{final_txt.name}",
            "instagram_url": ig_url,
            "linkedin_url": li_url,
        }
        if pin_url:
            entry["pin_url"] = pin_url
        seen.setdefault("used_pins", []).append(entry)
        SEEN_PATH.write_text(json.dumps(seen, indent=2) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "source_id": source_id,
                "pin_url": pin_url,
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
