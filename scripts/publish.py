#!/usr/bin/env python3
"""
Asmbly Social Creator — Auto-Publisher (Instagram via Composio + LinkedIn Company Page via Buffer).

Routing is configured in brand/publishing.json (zero secrets stored on disk):
  - Instagram: Composio Connect MCP (COMPOSIO_CONSUMER_KEY env var or ~/.composio_consumer_key)
  - LinkedIn Company Page (Asmbly): Buffer GraphQL API (BUFFER_API_KEY env var),
    using Composio's workbench public HTTPS URL for image attachment.

Safety:
  - Runs in dry-run mode unless --publish is explicitly passed.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DEFAULT_CONFIG = PROJECT_ROOT / "brand" / "publishing.json"


def load_config(config_path: Path) -> dict:
    return json.loads(config_path.read_text(encoding="utf-8"))


def get_composio_key(cfg: dict) -> str | None:
    env_var = cfg.get("composio_env_var", "COMPOSIO_CONSUMER_KEY")
    key = os.environ.get(env_var)
    if not key:
        local_key_file = Path.home() / ".composio_consumer_key"
        if local_key_file.exists():
            key = local_key_file.read_text(encoding="utf-8").strip()
    return key


def parse_sse_json(body: str) -> dict:
    for line in body.splitlines():
        if line.startswith("data: "):
            try:
                return json.loads(line[6:])
            except json.JSONDecodeError:
                pass
    return json.loads(body)


class ComposioClient:
    def __init__(self, api_key: str, mcp_url: str = "https://connect.composio.dev/mcp"):
        self.api_key = api_key
        self.mcp_url = mcp_url
        self._req_id = 0
        self.session_id: str | None = None

    def call_tool(self, name: str, arguments: dict) -> dict:
        self._req_id += 1
        args = dict(arguments)
        if self.session_id and "session_id" not in args:
            args["session_id"] = self.session_id
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": args},
        }
        headers = {
            "x-consumer-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "asmbly-social-creator/1.0",
        }
        req = urllib.request.Request(
            self.mcp_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            parsed = parse_sse_json(resp.read().decode("utf-8", "replace"))
        content = parsed.get("result", {}).get("content", [])
        if not content:
            return parsed
        data = json.loads(content[0].get("text", "{}"))
        sid = (data.get("data") or {}).get("session", {}).get("id")
        if sid:
            self.session_id = sid
        return data

    def check_instagram_active(self) -> dict:
        res = self.call_tool(
            "COMPOSIO_SEARCH_TOOLS",
            {"queries": [{"use_case": "publish a photo post with caption to Instagram"}]},
        )
        for item in (res.get("data") or {}).get("toolkit_connection_statuses", []):
            if item.get("toolkit") == "instagram":
                return {
                    "active": bool(item.get("has_active_connection")),
                    "accounts": item.get("accounts", []),
                }
        return {"active": False, "accounts": []}

    def upload_image_to_workbench(self, image_bytes: bytes, filename: str) -> dict:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        code = f"""
import base64, json, os
os.makedirs('/mnt/files/asmbly_social', exist_ok=True)
path = '/mnt/files/asmbly_social/{filename}'
with open(path, 'wb') as f:
    f.write(base64.b64decode({b64!r}))
url, url_err = get_mount_file_url(path)
s3_key, s3_err = get_mount_file_s3_key(path)
print(json.dumps({{"path": path, "url": url, "url_err": url_err, "s3_key": s3_key, "s3_err": s3_err}}))
"""
        res = self.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
        stdout = (res.get("data") or {}).get("stdout", "").strip()
        if not stdout:
            raise RuntimeError(f"Composio workbench upload failed: {res}")
        return json.loads(stdout.splitlines()[-1])

    def publish_instagram(
        self,
        image_path: Path,
        caption: str,
        account_id: str,
        ig_user_id: str,
    ) -> dict:
        img = Image.open(image_path).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95, optimize=True)
        jpg_bytes = buf.getvalue()
        jpg_name = image_path.stem + ".jpg"

        uploaded = self.upload_image_to_workbench(jpg_bytes, jpg_name)
        image_url = uploaded.get("url")
        if not image_url:
            raise RuntimeError(f"Failed to obtain public image URL: {uploaded}")

        code = f"""
import json
create_res, create_err = run_composio_tool(
    'INSTAGRAM_POST_IG_USER_MEDIA',
    {{
        'ig_user_id': {ig_user_id!r},
        'image_url': {image_url!r},
        'caption': {caption!r}
    }},
    account={account_id!r}
)
if create_err:
    print(json.dumps({{"ok": False, "step": "create_media", "error": create_err, "response": create_res}}))
else:
    data = create_res.get('data') or create_res
    creation_id = data.get('id') or (data.get('data') or {{}}).get('id')
    if not creation_id:
        print(json.dumps({{"ok": False, "step": "create_media", "error": "Missing creation_id", "response": create_res}}))
    else:
        pub_res, pub_err = run_composio_tool(
            'INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH',
            {{
                'ig_user_id': {ig_user_id!r},
                'creation_id': str(creation_id),
                'max_wait_seconds': 60
            }},
            account={account_id!r}
        )
        pub_id = ((pub_res or {{}}).get('data') or {{}}).get('id')
        permalink = None
        if pub_id and not pub_err:
            m_res, _ = run_composio_tool(
                'INSTAGRAM_GET_IG_MEDIA',
                {{'ig_media_id': str(pub_id), 'fields': 'id,permalink'}},
                account={account_id!r}
            )
            permalink = ((m_res or {{}}).get('data') or {{}}).get('permalink')
        print(json.dumps({{"ok": not pub_err, "media_id": pub_id, "permalink": permalink, "error": pub_err, "response": pub_res}}))
"""
        res = self.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
        stdout = (res.get("data") or {}).get("stdout", "").strip()
        if not stdout:
            return {"ok": False, "raw": res}
        return json.loads(stdout.splitlines()[-1])


class BufferClient:
    def __init__(self, api_key: str, api_url: str = "https://api.buffer.com"):
        self.api_key = api_key
        self.api_url = api_url

    def gql(self, query: str, variables: dict | None = None) -> dict:
        body: dict = {"query": query}
        if variables is not None:
            body["variables"] = variables
        req = urllib.request.Request(
            self.api_url,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "asmbly-social-creator/1.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def list_channels(self, org_id: str) -> list[dict]:
        res = self.gql(
            "query($orgId: OrganizationId!) { channels(input: { organizationId: $orgId }) { id name service type displayName } }",
            {"orgId": org_id},
        )
        return ((res.get("data") or {}).get("channels")) or []

    def publish_image_post(
        self,
        channel_id: str,
        text: str,
        image_url: str,
        mode: str = "shareNow",
    ) -> dict:
        mutation = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess {
      post {
        id
        text
        status
        externalLink
        assets {
          id
          mimeType
        }
      }
    }
    ... on MutationError {
      message
    }
  }
}
"""
        variables = {
            "input": {
                "channelId": channel_id,
                "text": text,
                "schedulingType": "automatic",
                "mode": mode,
                "assets": [{"image": {"url": image_url}}],
            }
        }
        res = self.gql(mutation, variables)
        if res.get("errors"):
            return {"ok": False, "errors": res["errors"]}
        cp = (res.get("data") or {}).get("createPost") or {}
        if "post" in cp:
            return {"ok": True, "post": cp["post"]}
        return {"ok": False, "error": cp.get("message") or cp}


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-publish Asmbly graphics to Instagram and Asmbly LinkedIn.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to brand/publishing.json")
    parser.add_argument("--status", action="store_true", help="Verify Instagram (Composio) and LinkedIn (Buffer) connections")
    parser.add_argument("--image", type=Path, help="Path to rendered PNG/JPG graphic")
    parser.add_argument("--caption-file", type=Path, help="Path to matching .txt caption")
    parser.add_argument("--caption", type=str, help="Inline caption text")
    parser.add_argument(
        "--platform",
        choices=["instagram", "linkedin", "both"],
        default="both",
        help="Target social platform(s)",
    )
    parser.add_argument(
        "--buffer-mode",
        choices=["shareNow", "addToQueue", "shareNext"],
        default="shareNow",
        help="Buffer delivery mode for LinkedIn (default: shareNow)",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Actually publish live (omit for safe dry-run)",
    )

    args = parser.parse_args()
    cfg = load_config(args.config)

    composio_key = get_composio_key(cfg)
    buffer_key = os.environ.get(cfg.get("buffer_env_var", "BUFFER_API_KEY"))

    composio = ComposioClient(composio_key, cfg.get("composio_mcp_url", "https://connect.composio.dev/mcp")) if composio_key else None
    buffer = BufferClient(buffer_key, cfg.get("buffer_api_url", "https://api.buffer.com")) if buffer_key else None

    if args.status:
        out: dict = {"instagram": {}, "linkedin": {}}
        if composio:
            out["instagram"] = composio.check_instagram_active()
        else:
            out["instagram"] = {"active": False, "error": "Missing COMPOSIO_CONSUMER_KEY"}
        if buffer:
            li_cfg = cfg.get("linkedin", {})
            channels = buffer.list_channels(li_cfg["buffer_organization_id"])
            out["linkedin"] = {"active": len(channels) > 0, "provider": "buffer", "channels": channels}
        else:
            out["linkedin"] = {"active": False, "provider": "buffer", "error": "Missing BUFFER_API_KEY"}
        print(json.dumps(out, indent=2))
        return 0

    if not args.image or not args.image.exists():
        print(json.dumps({"ok": False, "error": "Provide an existing --image path."}, indent=2))
        return 1

    caption = args.caption
    if args.caption_file:
        caption = args.caption_file.read_text(encoding="utf-8").strip()
    if not caption:
        print(json.dumps({"ok": False, "error": "Provide --caption or --caption-file."}, indent=2))
        return 1

    platforms = ["instagram", "linkedin"] if args.platform == "both" else [args.platform]
    result = {
        "mode": "publish" if args.publish else "dry_run",
        "image": str(args.image),
        "caption_preview": caption[:160],
        "platforms": {},
    }

    for p in platforms:
        if p == "instagram":
            if not composio:
                result["platforms"]["instagram"] = {"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY"}
                continue
            ig_cfg = cfg["instagram"]
            if args.publish:
                result["platforms"]["instagram"] = composio.publish_instagram(
                    args.image, caption, ig_cfg["account_id"], ig_cfg["ig_user_id"]
                )
            else:
                st = composio.check_instagram_active()
                result["platforms"]["instagram"] = {
                    "ready": st["active"],
                    "provider": "composio",
                    "account_id": ig_cfg["account_id"],
                    "username": ig_cfg["username"],
                }

        elif p == "linkedin":
            if not buffer:
                result["platforms"]["linkedin"] = {"ok": False, "error": "Missing BUFFER_API_KEY"}
                continue
            li_cfg = cfg["linkedin"]
            if args.publish:
                if not composio:
                    result["platforms"]["linkedin"] = {"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY for image hosting"}
                    continue
                # Upload crisp PNG (or JPEG) to Composio workbench for a clean HTTPS image URL
                img = Image.open(args.image).convert("RGB")
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=95, optimize=True)
                uploaded = composio.upload_image_to_workbench(buf.getvalue(), args.image.stem + "-li.jpg")
                image_url = uploaded.get("url")
                if not image_url:
                    result["platforms"]["linkedin"] = {"ok": False, "error": f"Image hosting failed: {uploaded}"}
                    continue
                result["platforms"]["linkedin"] = buffer.publish_image_post(
                    channel_id=li_cfg["buffer_channel_id"],
                    text=caption,
                    image_url=image_url,
                    mode=args.buffer_mode,
                )
            else:
                channels = buffer.list_channels(li_cfg["buffer_organization_id"])
                matched = [c for c in channels if c.get("id") == li_cfg["buffer_channel_id"]]
                result["platforms"]["linkedin"] = {
                    "ready": bool(matched),
                    "provider": "buffer",
                    "channel": matched[0] if matched else None,
                    "buffer_mode": args.buffer_mode,
                }

    if args.publish:
        result["ok"] = bool(result["platforms"]) and all(bool(v.get("ok")) for v in result["platforms"].values())
    else:
        result["ok"] = bool(result["platforms"]) and all(bool(v.get("ready")) for v in result["platforms"].values())

    print(json.dumps(result, indent=2))
    return 0 if (result["ok"] or not args.publish) else 1


if __name__ == "__main__":
    sys.exit(main())
