#!/usr/bin/env python3
"""
Deterministic Pinterest Self-Discovery Script for Asmbly Social Creator.

Pulls unseen editorial/SaaS layout inspiration from your Pinterest board
(`Asmbly Design Inspo`, board_id in seen.json) via Composio Connect
(COMPOSIO_CONSUMER_KEY or ~/.composio_consumer_key), filters out every pin_id
already in seen.json, downloads the next unseen pin image cleanly for visual
inspection, and optionally saves newly found pins back onto your Pinterest
board to train Pinterest's recommendation feed.

Usage:
  python3 scripts/discover_pins.py --list-unseen
  python3 scripts/discover_pins.py --next --out /tmp/next-pin.jpg
  python3 scripts/discover_pins.py --save-image /tmp/ref.jpg --title "Editorial Poster Ref"
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
SEEN_PATH = PROJECT_ROOT / "seen.json"
PUB_CONFIG_PATH = PROJECT_ROOT / "brand" / "publishing.json"

sys.path.insert(0, str(SCRIPT_DIR))
from publish import ComposioClient, get_composio_key, load_config  # noqa: E402


def load_seen() -> dict:
    return json.loads(SEEN_PATH.read_text(encoding="utf-8"))


def extract_pin_image_url(pin: dict) -> str | None:
    media = pin.get("media") or {}
    images = media.get("images") or {}
    for size in ("1200x", "originals", "600x", "400x300", "150x150"):
        url = (images.get(size) or {}).get("url")
        if url:
            return url
    for val in images.values():
        if isinstance(val, dict) and val.get("url"):
            return val["url"]
    return pin.get("image_url")


def list_board_pins(composio: ComposioClient, board_id: str, account_id: str | None = None, page_size: int = 50) -> list[dict]:
    acct_arg = f", account={account_id!r}" if account_id else ""
    code = f"""
import json
res, err = run_composio_tool(
    'PINTEREST_LIST_PINS',
    {{'page_size': {page_size}}}{acct_arg}
)
if err:
    print('JSON_OUT:' + json.dumps({{"ok": False, "error": err}}))
else:
    data = (res or {{}}).get('data') or res or {{}}
    items = data.get('items') or (data.get('data') or {{}}).get('items') or []
    filtered = []
    for p in items:
        if str(p.get('board_id', '')) != {str(board_id)!r}:
            continue
        imgs = ((p.get("media") or {{}}).get("images") or {{}})
        best_url = None
        for sz in ("1200x", "originals", "600x", "400x300", "150x150"):
            u = (imgs.get(sz) or {{}}).get("url")
            if u:
                best_url = u
                break
        filtered.append({{
            "id": p.get("id"),
            "board_id": p.get("board_id"),
            "title": (p.get("title") or "")[:80],
            "description": (p.get("description") or "")[:100],
            "image_url": best_url,
            "media": {{"media_type": (p.get("media") or {{}}).get("media_type")}},
        }})
    print('JSON_OUT:' + json.dumps({{"ok": True, "total_fetched": len(items), "board_count": len(filtered), "items": filtered}}))
"""
    res = composio.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
    stdout = (res.get("data") or {}).get("stdout", "").strip()
    if not stdout:
        raise RuntimeError(f"PINTEREST_LIST_PINS returned empty output: {res}")
    json_lines = [l[len("JSON_OUT:"):] for l in stdout.splitlines() if l.startswith("JSON_OUT:")]
    parsed = json.loads(json_lines[-1] if json_lines else stdout.splitlines()[-1])
    if not parsed.get("ok"):
        raise RuntimeError(f"PINTEREST_LIST_PINS failed: {parsed}")
    return parsed.get("items", [])


def save_pin_to_board(composio: ComposioClient, board_id: str, image_path: Path, title: str, description: str = "", account_id: str | None = None) -> dict:
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    ext = image_path.suffix.lower().lstrip(".")
    content_type = "image/png" if ext == "png" else "image/jpeg"
    acct_arg = f", account={account_id!r}" if account_id else ""
    code = f"""
import json
res, err = run_composio_tool(
    'PINTEREST_CREATE_PIN',
    {{
        'board_id': {str(board_id)!r},
        'title': {title[:100]!r},
        'description': {description[:400]!r},
        'media_source': {{
            'source_type': 'image_base64',
            'content_type': {content_type!r},
            'data': {b64!r}
        }}
    }}{acct_arg}
)
print(json.dumps({{"ok": not err, "error": err, "response": res}}))
"""
    res = composio.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
    stdout = (res.get("data") or {}).get("stdout", "").strip()
    if not stdout:
        return {"ok": False, "raw": res}
    return json.loads(stdout.splitlines()[-1])


def delete_pin_from_board(composio: ComposioClient, pin_id: str, account_id: str | None = None) -> dict:
    acct_arg = f", account={account_id!r}" if account_id else ""
    code = f"""
import json
res, err = run_composio_tool(
    'PINTEREST_DELETE_PIN',
    {{'pin_id': {str(pin_id)!r}}}{acct_arg}
)
print('JSON_OUT:' + json.dumps({{"ok": not err, "pin_id": {str(pin_id)!r}, "error": err, "response": res}}))
"""
    res = composio.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
    stdout = (res.get("data") or {}).get("stdout", "").strip()
    if not stdout:
        return {"ok": False, "pin_id": str(pin_id), "raw": res}
    json_lines = [l[len("JSON_OUT:"):] for l in stdout.splitlines() if l.startswith("JSON_OUT:")]
    return json.loads(json_lines[-1] if json_lines else stdout.splitlines()[-1])


def record_seen_pin_id(pin_id: str) -> None:
    seen = load_seen()
    ids = [str(x) for x in seen.get("pin_ids", [])]
    if str(pin_id) not in ids:
        ids.append(str(pin_id))
        seen["pin_ids"] = ids
        SEEN_PATH.write_text(json.dumps(seen, indent=2) + "\n", encoding="utf-8")


def download_image(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "asmbly-social-creator/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        dest.write_bytes(resp.read())
    return dest


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Pinterest pin self-discovery (images + Reels/video) for Asmbly Social Creator.")
    parser.add_argument("--list-unseen", action="store_true", help="List all unseen pins on the configured Pinterest board")
    parser.add_argument("--next", action="store_true", help="Pick and download the next unseen pin cover/image")
    parser.add_argument("--media-type", choices=["all", "image", "video"], default="all", help="Filter board pins by media type (default: all)")
    parser.add_argument("--out", type=Path, default=None, help="Output image path for --next (default: /tmp/pin-<id>.jpg)")
    parser.add_argument("--save-image", type=Path, default=None, help="Upload a reference image to the Pinterest board to train its feed")
    parser.add_argument("--title", default="Asmbly Editorial Reference", help="Title when saving a pin via --save-image")
    parser.add_argument("--delete-pin", action="append", default=None, help="Remove a used pin ID from the Pinterest board and mark it seen (repeatable)")
    parser.add_argument("--purge-used", action="store_true", help="Remove all pins from the Pinterest board already recorded in seen.json")
    parser.add_argument("--board-id", default=None, help="Override Pinterest board ID from seen.json")
    args = parser.parse_args()

    seen = load_seen()
    cfg = load_config(PUB_CONFIG_PATH)
    pin_cfg = cfg.get("pinterest") or {}
    account_id = pin_cfg.get("account_id")
    board_id = args.board_id or pin_cfg.get("board_id") or seen.get("pinterest_board_id", "704954216612659448")
    used_ids = {str(p.get("pin_id")) for p in seen.get("used_pins", [])}
    used_ids.update(str(p.get("saved_board_pin_id")) for p in seen.get("used_pins", []) if p.get("saved_board_pin_id"))
    used_ids.update(str(pid) for pid in seen.get("pin_ids", []))

    key = get_composio_key(cfg)
    if not key:
        print(json.dumps({"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY env var or ~/.composio_consumer_key"}, indent=2))
        return 1

    composio = ComposioClient(key, cfg.get("composio_mcp_url", "https://connect.composio.dev/mcp"))

    if args.delete_pin:
        results = []
        for pid in args.delete_pin:
            res = delete_pin_from_board(composio, pid, account_id=account_id)
            if res.get("ok"):
                record_seen_pin_id(pid)
            results.append(res)
        print(json.dumps({"ok": all(r.get("ok") for r in results), "deleted": results}, indent=2))
        return 0 if all(r.get("ok") for r in results) else 2

    if args.save_image:
        if not args.save_image.exists():
            print(json.dumps({"ok": False, "error": f"Image not found: {args.save_image}"}, indent=2))
            return 1
        res = save_pin_to_board(composio, board_id, args.save_image, args.title, account_id=account_id)
        print(json.dumps(res, indent=2))
        return 0 if res.get("ok") else 2

    pins = list_board_pins(composio, board_id, account_id=account_id, page_size=100)

    if args.purge_used:
        to_remove = [str(p.get("id")) for p in pins if str(p.get("id")) in used_ids]
        deleted = []
        for pid in to_remove:
            deleted.append(delete_pin_from_board(composio, pid, account_id=account_id))
        print(json.dumps({"ok": all(r.get("ok") for r in deleted), "matched_on_board": len(to_remove), "deleted": deleted}, indent=2))
        return 0 if all(r.get("ok") for r in deleted) else 2

    unseen = []
    for p in pins:
        pid = str(p.get("id", ""))
        if not pid or pid in used_ids:
            continue
        media = p.get("media") or {}
        mtype = "video" if "video" in str(media.get("media_type", "")).lower() or media.get("video_url") else "image"
        if args.media_type != "all" and mtype != args.media_type:
            continue
        img_url = extract_pin_image_url(p)
        if not img_url:
            continue
        unseen.append(
            {
                "pin_id": pid,
                "pin_url": f"https://www.pinterest.com/pin/{pid}/",
                "media_type": mtype,
                "title": p.get("title") or "",
                "description": (p.get("description") or "")[:180],
                "image_url": img_url,
                "video_url": media.get("video_url"),
            }
        )

    if args.list_unseen or not args.next:
        print(
            json.dumps(
                {
                    "ok": True,
                    "board_id": board_id,
                    "total_board_pins": len(pins),
                    "unseen_count": len(unseen),
                    "unseen_pins": unseen[:20],
                },
                indent=2,
            )
        )
        return 0

    if not unseen:
        print(json.dumps({"ok": False, "error": "No unseen pins left on board", "board_id": board_id}, indent=2))
        return 3

    chosen = unseen[0]
    out_path = args.out or Path(f"/tmp/pin-{re.sub(r'[^0-9a-zA-Z_-]+', '', chosen['pin_id'])}.jpg")
    download_image(chosen["image_url"], out_path)
    chosen["image_path"] = str(out_path)
    print(json.dumps({"ok": True, "selected": chosen, "remaining_unseen": len(unseen) - 1}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
