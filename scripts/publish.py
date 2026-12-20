#!/usr/bin/env python3
"""
Asmbly Social Creator — Unified Auto-Publisher (Images + Reels/Video).

Routing is configured in brand/publishing.json (zero secrets stored on disk):
  - Instagram (@simeon.json): Composio Connect MCP (COMPOSIO_CONSUMER_KEY or ~/.composio_consumer_key)
      * --image -> Feed photo post
      * --video -> Instagram Reel (media_type=REELS, share_to_feed=True)
  - LinkedIn Company Page (Asmbly): Buffer GraphQL API (BUFFER_API_KEY)
      * --image -> Native image post
      * --video -> Native video post (with optional cover thumbnail)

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
    key = os.environ.get("COMPOSIO_MCP_KEY") or os.environ.get(env_var)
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

    def call_tool(self, name: str, arguments: dict, timeout: int = 180) -> dict:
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
            "User-Agent": "asmbly-social-creator/2.0",
        }
        req = urllib.request.Request(
            self.mcp_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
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
            {"queries": [{"use_case": "publish a photo post or reel video with caption to Instagram"}]},
        )
        for item in (res.get("data") or {}).get("toolkit_connection_statuses", []):
            if item.get("toolkit") == "instagram":
                return {
                    "active": bool(item.get("has_active_connection")),
                    "accounts": item.get("accounts", []),
                }
        return {"active": False, "accounts": []}

    def upload_file_to_workbench(self, file_bytes: bytes, filename: str, chunk_size: int = 450_000) -> dict:
        """Upload arbitrary image or MP4 bytes to Composio workbench (chunked for videos) and return public HTTPS URL."""
        path_expr = f"/mnt/files/asmbly_social/{filename}"
        chunks = [file_bytes[i : i + chunk_size] for i in range(0, len(file_bytes), chunk_size)] or [b""]

        for idx, chunk in enumerate(chunks):
            mode = "wb" if idx == 0 else "ab"
            b64 = base64.b64encode(chunk).decode("ascii")
            is_last = idx == len(chunks) - 1
            tail = (
                "url, url_err = get_mount_file_url(path)\n"
                "s3_key, s3_err = get_mount_file_s3_key(path)\n"
                "print(json.dumps({'path': path, 'bytes': os.path.getsize(path), 'url': url, 'url_err': url_err, 's3_key': s3_key, 's3_err': s3_err}))\n"
                if is_last
                else "print(json.dumps({'chunk': " + str(idx) + ", 'ok': True}))\n"
            )
            code = (
                "import base64, json, os\n"
                "os.makedirs('/mnt/files/asmbly_social', exist_ok=True)\n"
                f"path = {path_expr!r}\n"
                f"with open(path, {mode!r}) as f:\n"
                f"    f.write(base64.b64decode({b64!r}))\n"
                + tail
            )
            res = self.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code})
            stdout = (res.get("data") or {}).get("stdout", "").strip()
            if not stdout:
                raise RuntimeError(f"Composio workbench upload failed on chunk {idx}: {res}")
            if is_last:
                return json.loads(stdout.splitlines()[-1])
        raise RuntimeError("Unexpected upload termination")

    def upload_image_to_workbench(self, image_bytes: bytes, filename: str) -> dict:
        return self.upload_file_to_workbench(image_bytes, filename)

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

        uploaded = self.upload_file_to_workbench(jpg_bytes, jpg_name)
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

    def publish_instagram_reel(
        self,
        video_url: str,
        caption: str,
        account_id: str,
        ig_user_id: str,
        thumb_offset_ms: int = 1200,
    ) -> dict:
        code = f"""
import json, time
create_res, create_err = run_composio_tool(
    'INSTAGRAM_POST_IG_USER_MEDIA',
    {{
        'ig_user_id': {ig_user_id!r},
        'media_type': 'REELS',
        'video_url': {video_url!r},
        'caption': {caption!r},
        'share_to_feed': True,
        'thumb_offset': {int(thumb_offset_ms)}
    }},
    account={account_id!r}
)
if create_err:
    print(json.dumps({{"ok": False, "step": "create_reel", "error": create_err, "response": create_res}}))
else:
    data = create_res.get('data') or create_res
    creation_id = data.get('id') or (data.get('data') or {{}}).get('id')
    if not creation_id:
        print(json.dumps({{"ok": False, "step": "create_reel", "error": "Missing creation_id", "response": create_res}}))
    else:
        pub_res, pub_err = None, None
        for attempt in range(3):
            pub_res, pub_err = run_composio_tool(
                'INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH',
                {{
                    'ig_user_id': {ig_user_id!r},
                    'creation_id': str(creation_id),
                    'max_wait_seconds': 240
                }},
                account={account_id!r}
            )
            if not pub_err:
                break
            time.sleep(20)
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
        res = self.call_tool("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code}, timeout=320)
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
                "User-Agent": "asmbly-social-creator/2.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def list_channels(self, org_id: str) -> list[dict]:
        res = self.gql(
            "query($orgId: OrganizationId!) { channels(input: { organizationId: $orgId }) { id name service type displayName } }",
            {"orgId": org_id},
        )
        return ((res.get("data") or {}).get("channels")) or []

    def _create_post(
        self,
        channel_id: str,
        text: str,
        assets: list[dict],
        mode: str = "shareNow",
        metadata: dict | None = None,
        due_at: str | None = None,
    ) -> dict:
        mutation = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess {
      post {
        id
        text
        status
        dueAt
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
        effective_mode = "customScheduled" if (due_at and mode == "shareNow") else mode
        post_input: dict = {
            "channelId": channel_id,
            "text": text,
            "schedulingType": "automatic",
            "mode": effective_mode,
            "assets": assets,
        }
        if due_at:
            post_input["dueAt"] = due_at
        if metadata:
            post_input["metadata"] = metadata
        variables = {"input": post_input}
        res = self.gql(mutation, variables)
        if res.get("errors"):
            return {"ok": False, "errors": res["errors"]}
        cp = (res.get("data") or {}).get("createPost") or {}
        if "post" in cp:
            return {"ok": True, "post": cp["post"]}
        return {"ok": False, "error": cp.get("message") or cp}

    def _image_asset(self, url: str, user_tags: list[str] | None = None, alt_text: str = "") -> dict:
        img_obj: dict = {"url": url}
        if user_tags:
            # Spread tags neatly along the lower third so they never stack
            tags_payload = []
            n = len(user_tags)
            for idx, handle in enumerate(user_tags):
                clean = handle.lstrip("@").strip()
                if not clean:
                    continue
                x = round(0.25 + (0.5 * idx / max(1, n - 1)) if n > 1 else 0.5, 2)
                tags_payload.append({"handle": clean, "x": x, "y": 0.85})
            if tags_payload:
                img_obj["metadata"] = {
                    "altText": alt_text or "Asmbly editorial visual",
                    "userTags": tags_payload,
                }
        return {"image": img_obj}

    def publish_image_post(
        self,
        channel_id: str,
        text: str,
        image_url: str,
        mode: str = "shareNow",
        metadata: dict | None = None,
        due_at: str | None = None,
        user_tags: list[str] | None = None,
        alt_text: str = "",
    ) -> dict:
        return self._create_post(
            channel_id,
            text,
            [self._image_asset(image_url, user_tags=user_tags, alt_text=alt_text)],
            mode=mode,
            metadata=metadata,
            due_at=due_at,
        )

    def publish_carousel_post(
        self,
        channel_id: str,
        text: str,
        image_urls: list[str],
        mode: str = "shareNow",
        metadata: dict | None = None,
        due_at: str | None = None,
        user_tags: list[str] | None = None,
        alt_text: str = "",
    ) -> dict:
        assets = [
            self._image_asset(u, user_tags=(user_tags if i == 0 else None), alt_text=alt_text)
            for i, u in enumerate(image_urls)
        ]
        return self._create_post(
            channel_id,
            text,
            assets,
            mode=mode,
            metadata=metadata,
            due_at=due_at,
        )

    def publish_video_post(
        self,
        channel_id: str,
        text: str,
        video_url: str,
        thumbnail_url: str | None = None,
        mode: str = "shareNow",
        metadata: dict | None = None,
        due_at: str | None = None,
    ) -> dict:
        # Buffer rejects custom thumbnailUrl on social network video assets
        return self._create_post(
            channel_id,
            text,
            [{"video": {"url": video_url}}],
            mode=mode,
            metadata=metadata,
            due_at=due_at,
        )


ORG_MENTIONS_PATH = PROJECT_ROOT / "brand" / "org_mentions.json"


def load_org_mentions() -> dict:
    if ORG_MENTIONS_PATH.exists():
        return json.loads(ORG_MENTIONS_PATH.read_text(encoding="utf-8"))
    return {"default_instagram_tags": ["withasmbly"], "organizations": {}}


def format_linkedin_caption_and_annotations(caption: str, mention_orgs: list[str], registry: dict) -> tuple[str, list[dict]]:
    """Replace @ig handles with clean org names for LinkedIn and build native Buffer AnnotationInputLinkedIn entries."""
    orgs = registry.get("organizations") or {}
    text = caption
    for org in orgs.values():
        ig_h = org.get("instagram_handle")
        name = org.get("name")
        if ig_h and name:
            text = text.replace(f"@{ig_h}", name).replace(f"@{ig_h.capitalize()}", name)
    text = text.replace("@withasmbly", "Asmbly").replace("@WithAsmbly", "Asmbly")

    annotations: list[dict] = []
    keys = list(dict.fromkeys(["asmbly"] + list(mention_orgs or [])))
    for key in keys:
        org = orgs.get(key) or {}
        li = org.get("linkedin") or {}
        if not (li.get("id") and li.get("entity") and li.get("localizedName") and li.get("vanityName") and li.get("link")):
            continue
        needle = li["localizedName"]
        pos = text.find(needle)
        if pos >= 0:
            annotations.append(
                {
                    "id": str(li["id"]),
                    "entity": str(li["entity"]),
                    "start": pos,
                    "length": len(needle),
                    "localizedName": str(li["localizedName"]),
                    "vanityName": str(li["vanityName"]),
                    "link": str(li["link"]),
                }
            )
    return text, annotations


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-publish Asmbly graphics, carousels, or Reels to Instagram and LinkedIn.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Path to brand/publishing.json")
    parser.add_argument("--status", action="store_true", help="Verify Instagram (Composio) and LinkedIn (Buffer) connections")
    parser.add_argument("--image", type=Path, help="Path to rendered PNG/JPG graphic")
    parser.add_argument("--image-url", action="append", default=None, help="Hosted public HTTPS image URL (pass multiple times for a carousel)")
    parser.add_argument("--video", type=Path, help="Path to rendered 9:16 MP4 Instagram Reel")
    parser.add_argument("--linkedin-video", type=Path, help="Optional native 4:5 (1080x1350) MP4 video for LinkedIn feed")
    parser.add_argument("--thumb", type=Path, help="Optional JPEG cover thumbnail for video posts")
    parser.add_argument("--thumb-offset", type=int, default=1200, help="Instagram Reel cover offset in ms (default: 1200)")
    parser.add_argument("--caption-file", type=Path, help="Path to matching .txt caption")
    parser.add_argument("--caption", type=str, help="Inline caption text")
    parser.add_argument("--platform", choices=["instagram", "linkedin", "both"], default="both")
    parser.add_argument("--buffer-mode", choices=["shareNow", "addToQueue", "shareNext", "customScheduled"], default="shareNow")
    parser.add_argument("--due-at", type=str, default=None, help="ISO-8601 UTC timestamp for customScheduled posts (e.g. 2026-12-21T11:00:00Z)")
    parser.add_argument("--tag-user", action="append", default=None, help="Instagram photo user tag handle without @ (repeatable; always includes withasmbly)")
    parser.add_argument("--mention-org", action="append", default=None, help="Org key from brand/org_mentions.json to tag on IG and annotate on LinkedIn (repeatable)")
    parser.add_argument("--alt-text", type=str, default="", help="Accessible alt text for image assets")
    parser.add_argument("--publish", action="store_true", help="Actually publish live (omit for safe dry-run)")

    args = parser.parse_args()
    cfg = load_config(args.config)

    composio_key = get_composio_key(cfg)
    buffer_key = os.environ.get(cfg.get("buffer_env_var", "BUFFER_API_KEY"))

    composio = ComposioClient(composio_key, cfg.get("composio_mcp_url", "https://connect.composio.dev/mcp")) if composio_key else None
    buffer = BufferClient(buffer_key, cfg.get("buffer_api_url", "https://api.buffer.com")) if buffer_key else None

    if args.status:
        out: dict = {"instagram": {}, "linkedin": {}}
        ig_cfg = cfg.get("instagram", {})
        if ig_cfg.get("provider") == "buffer":
            if buffer:
                channels = buffer.list_channels(ig_cfg["buffer_organization_id"])
                matched = [c for c in channels if c.get("id") == ig_cfg["buffer_channel_id"]]
                out["instagram"] = {"active": bool(matched), "provider": "buffer", "channel": matched[0] if matched else None}
            else:
                out["instagram"] = {"active": False, "provider": "buffer", "error": "Missing BUFFER_API_KEY"}
        else:
            out["instagram"] = composio.check_instagram_active() if composio else {"active": False, "error": "Missing COMPOSIO_CONSUMER_KEY"}
        if buffer:
            li_cfg = cfg.get("linkedin", {})
            channels = buffer.list_channels(li_cfg["buffer_organization_id"])
            matched = [c for c in channels if c.get("id") == li_cfg["buffer_channel_id"]]
            out["linkedin"] = {"active": bool(matched), "provider": "buffer", "channel": matched[0] if matched else None, "channels": channels}
        else:
            out["linkedin"] = {"active": False, "provider": "buffer", "error": "Missing BUFFER_API_KEY"}
        print(json.dumps(out, indent=2))
        return 0

    is_video = bool(args.video)
    media_path = args.video if is_video else args.image
    if not args.image_url and (not media_path or not media_path.exists()):
        print(json.dumps({"ok": False, "error": "Provide an existing --image, --image-url, or --video path."}, indent=2))
        return 1

    caption = args.caption
    if args.caption_file:
        caption = args.caption_file.read_text(encoding="utf-8").strip()
    if not caption:
        print(json.dumps({"ok": False, "error": "Provide --caption or --caption-file."}, indent=2))
        return 1

    platforms = ["instagram", "linkedin"] if args.platform == "both" else [args.platform]
    result: dict = {
        "mode": "publish" if args.publish else "dry_run",
        "media_type": "reel_video" if is_video else "image",
        "media_path": str(media_path) if media_path else args.image_url,
        "linkedin_video_path": str(args.linkedin_video) if (is_video and args.linkedin_video) else None,
        "caption_preview": caption[:160],
        "platforms": {},
    }

    # Upload media once when publishing live
    hosted_video_url: str | None = None
    hosted_li_video_url: str | None = None
    hosted_image_urls: list[str] = list(args.image_url or [])
    is_carousel = (not is_video) and len(hosted_image_urls) > 1
    if is_carousel:
        result["media_type"] = "carousel"
        result["media_path"] = hosted_image_urls
    if is_video and args.publish:
        if not composio:
            print(json.dumps({"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY for video hosting"}, indent=2))
            return 1
        assert media_path is not None
        vid_up = composio.upload_file_to_workbench(media_path.read_bytes(), media_path.name)
        hosted_video_url = vid_up.get("url")
        if not hosted_video_url:
            print(json.dumps({"ok": False, "error": f"Failed to host MP4 video: {vid_up}"}, indent=2))
            return 1
        if args.linkedin_video and args.linkedin_video.exists():
            li_up = composio.upload_file_to_workbench(args.linkedin_video.read_bytes(), args.linkedin_video.name)
            hosted_li_video_url = li_up.get("url") or hosted_video_url
        else:
            hosted_li_video_url = hosted_video_url
    elif not is_video and args.publish and not hosted_image_urls:
        if not composio:
            print(json.dumps({"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY for image hosting (or pass --image-url)"}, indent=2))
            return 1
        assert media_path is not None
        img = Image.open(media_path).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95, optimize=True)
        uploaded = composio.upload_file_to_workbench(buf.getvalue(), media_path.stem + ".jpg")
        url_up = uploaded.get("url")
        if not url_up:
            print(json.dumps({"ok": False, "error": f"Image hosting failed: {uploaded}"}, indent=2))
            return 1
        hosted_image_urls = [url_up]

    org_registry = load_org_mentions()
    orgs_map = org_registry.get("organizations") or {}
    ig_user_tags: list[str] = list(org_registry.get("default_instagram_tags") or ["withasmbly"])
    for key in (args.mention_org or []):
        h = (orgs_map.get(key) or {}).get("instagram_handle")
        if h and h not in ig_user_tags:
            ig_user_tags.append(h)
    for h in (args.tag_user or []):
        clean = h.lstrip("@").strip()
        if clean and clean not in ig_user_tags:
            ig_user_tags.append(clean)

    for p in platforms:
        if p == "instagram":
            ig_cfg = cfg["instagram"]
            if ig_cfg.get("provider") == "buffer":
                if not buffer:
                    result["platforms"]["instagram"] = {"ok": False, "error": "Missing BUFFER_API_KEY"}
                    continue
                if args.publish:
                    ig_post_type = "reel" if is_video else ("carousel" if is_carousel else "post")
                    ig_meta = {"instagram": {"type": ig_post_type, "shouldShareToFeed": True}}
                    if is_video:
                        assert hosted_video_url is not None
                        result["platforms"]["instagram"] = buffer.publish_video_post(
                            channel_id=ig_cfg["buffer_channel_id"],
                            text=caption,
                            video_url=hosted_video_url,
                            mode=args.buffer_mode,
                            metadata=ig_meta,
                            due_at=args.due_at,
                        )
                    elif is_carousel:
                        result["platforms"]["instagram"] = buffer.publish_carousel_post(
                            channel_id=ig_cfg["buffer_channel_id"],
                            text=caption,
                            image_urls=hosted_image_urls,
                            mode=args.buffer_mode,
                            metadata=ig_meta,
                            due_at=args.due_at,
                            user_tags=ig_user_tags,
                            alt_text=args.alt_text,
                        )
                    else:
                        result["platforms"]["instagram"] = buffer.publish_image_post(
                            channel_id=ig_cfg["buffer_channel_id"],
                            text=caption,
                            image_url=hosted_image_urls[0],
                            mode=args.buffer_mode,
                            metadata=ig_meta,
                            due_at=args.due_at,
                            user_tags=ig_user_tags,
                            alt_text=args.alt_text,
                        )
                else:
                    channels = buffer.list_channels(ig_cfg["buffer_organization_id"])
                    matched = [c for c in channels if c.get("id") == ig_cfg["buffer_channel_id"]]
                    result["platforms"]["instagram"] = {
                        "ready": bool(matched),
                        "provider": "buffer",
                        "media_type": "REELS" if is_video else ("CAROUSEL" if is_carousel else "IMAGE"),
                        "user_tags": ig_user_tags,
                        "channel": matched[0] if matched else None,
                        "buffer_mode": args.buffer_mode,
                        "due_at": args.due_at,
                    }
            else:
                if not composio:
                    result["platforms"]["instagram"] = {"ok": False, "error": "Missing COMPOSIO_CONSUMER_KEY"}
                    continue
                if args.publish:
                    if is_video:
                        assert hosted_video_url is not None
                        result["platforms"]["instagram"] = composio.publish_instagram_reel(
                            hosted_video_url,
                            caption,
                            ig_cfg["account_id"],
                            ig_cfg["ig_user_id"],
                            thumb_offset_ms=args.thumb_offset,
                        )
                    else:
                        assert media_path is not None
                        result["platforms"]["instagram"] = composio.publish_instagram(
                            media_path, caption, ig_cfg["account_id"], ig_cfg["ig_user_id"]
                        )
                else:
                    st = composio.check_instagram_active()
                    result["platforms"]["instagram"] = {
                        "ready": st["active"],
                        "provider": "composio",
                        "media_type": "REELS" if is_video else "IMAGE",
                        "account_id": ig_cfg["account_id"],
                        "username": ig_cfg["username"],
                    }

        elif p == "linkedin":
            if not buffer:
                result["platforms"]["linkedin"] = {"ok": False, "error": "Missing BUFFER_API_KEY"}
                continue
            li_cfg = cfg["linkedin"]
            li_caption, li_annotations = format_linkedin_caption_and_annotations(
                caption, args.mention_org or [], org_registry
            )
            li_meta = {"linkedin": {"annotations": li_annotations}} if li_annotations else None
            if args.publish:
                if is_video:
                    assert hosted_li_video_url is not None
                    result["platforms"]["linkedin"] = buffer.publish_video_post(
                        channel_id=li_cfg["buffer_channel_id"],
                        text=li_caption,
                        video_url=hosted_li_video_url,
                        mode=args.buffer_mode,
                        metadata=li_meta,
                        due_at=args.due_at,
                    )
                elif is_carousel:
                    result["platforms"]["linkedin"] = buffer.publish_carousel_post(
                        channel_id=li_cfg["buffer_channel_id"],
                        text=li_caption,
                        image_urls=hosted_image_urls,
                        mode=args.buffer_mode,
                        metadata=li_meta,
                        due_at=args.due_at,
                    )
                else:
                    result["platforms"]["linkedin"] = buffer.publish_image_post(
                        channel_id=li_cfg["buffer_channel_id"],
                        text=li_caption,
                        image_url=hosted_image_urls[0],
                        mode=args.buffer_mode,
                        metadata=li_meta,
                        due_at=args.due_at,
                    )
            else:
                channels = buffer.list_channels(li_cfg["buffer_organization_id"])
                matched = [c for c in channels if c.get("id") == li_cfg["buffer_channel_id"]]
                result["platforms"]["linkedin"] = {
                    "ready": bool(matched),
                    "provider": "buffer",
                    "media_type": "VIDEO" if is_video else ("CAROUSEL" if is_carousel else "IMAGE"),
                    "annotations": li_annotations,
                    "channel": matched[0] if matched else None,
                    "buffer_mode": args.buffer_mode,
                    "due_at": args.due_at,
                }

    if args.publish:
        result["ok"] = bool(result["platforms"]) and all(bool(v.get("ok")) for v in result["platforms"].values())
    else:
        result["ok"] = bool(result["platforms"]) and all(bool(v.get("ready")) for v in result["platforms"].values())

    print(json.dumps(result, indent=2))
    return 0 if (result["ok"] or not args.publish) else 1


if __name__ == "__main__":
    sys.exit(main())
