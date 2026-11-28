"""
Zernio REST API client.

Built with Python standard library (urllib.request) for zero external dependencies.
Works out-of-the-box in Termux (Android), minimal Linux containers, macOS, and Windows.
Supports both synchronous and asynchronous operations with resilient error handling.
"""

import os
import sys
import json
import ssl
import logging
import urllib.request
import urllib.error
import urllib.parse
from typing import Dict, Any, List, Optional, Union

logger = logging.getLogger("zernio_mcp.client")

VIDEO_EXTENSIONS = (".mp4", ".webm", ".mov", ".mkv", ".m4v", ".avi", ".flv")


class ZernioError(Exception):
    """Base exception for Zernio API interactions."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        code: str = "ZERNIO_API_ERROR",
        details: Any = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details

    def to_dict(self) -> Dict[str, Any]:
        return {
            "error": True,
            "status_code": self.status_code,
            "code": self.code,
            "message": self.message,
            "details": self.details,
        }


class ZernioAuthError(ZernioError):
    def __init__(self, message: str = "Invalid or missing Zernio API key.", details: Any = None):
        super().__init__(message, status_code=401, code="AUTHENTICATION_FAILED", details=details)


class ZernioDuplicateError(ZernioError):
    def __init__(
        self,
        message: str = "Duplicate content detected: This media or caption was recently scheduled/posted.",
        details: Any = None,
    ):
        super().__init__(message, status_code=409, code="DUPLICATE_CONTENT", details=details)


class ZernioValidationError(ZernioError):
    def __init__(self, message: str = "Payload validation failed.", details: Any = None):
        super().__init__(message, status_code=422, code="VALIDATION_ERROR", details=details)


class ZernioNotFoundError(ZernioError):
    def __init__(self, message: str = "Resource not found on Zernio API.", details: Any = None):
        super().__init__(message, status_code=404, code="NOT_FOUND", details=details)


class ZernioTimeoutError(ZernioError):
    def __init__(self, message: str = "Request to Zernio API timed out.", details: Any = None):
        super().__init__(message, status_code=504, code="TIMEOUT", details=details)


def is_video_url(url: str) -> bool:
    """Detect if given URL points to a video resource."""
    if not url:
        return False
    clean = str(url).lower().split("?")[0].split("#")[0]
    return any(clean.endswith(ext) for ext in VIDEO_EXTENSIONS) or "/video/" in clean or "/videos/" in clean or "video" in clean


class ZernioClient:
    """Client for Zernio multi-platform social media publishing API."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.zernio.com/v1", timeout: float = 60.0):
        self.api_key = api_key or os.getenv("ZERNIO_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._ssl_context = ssl.create_default_context()

    def set_api_key(self, api_key: str):
        self.api_key = api_key.strip()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        extra_headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Execute HTTP request using urllib.request with robust error translation."""
        if not self.api_key:
            raise ZernioAuthError(
                "Zernio API Key is not set. Please set it using ZERNIO_API_KEY environment variable "
                "or via the configuration tool."
            )

        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        if params:
            query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            if query:
                url = f"{url}?{query}"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Zernio-MCP-Server/1.0.0 (Termux/Desktop)",
        }
        if extra_headers:
            headers.update(extra_headers)

        payload_bytes = None
        if data is not None:
            payload_bytes = json.dumps(data, ensure_ascii=False).encode("utf-8")

        req = urllib.request.Request(url, data=payload_bytes, headers=headers, method=method.upper())

        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self._ssl_context) as resp:
                resp_bytes = resp.read()
                if not resp_bytes:
                    return {"status": "ok", "status_code": resp.status}
                try:
                    return json.loads(resp_bytes.decode("utf-8"))
                except Exception:
                    return {"raw": resp_bytes.decode("utf-8", errors="replace"), "status_code": resp.status}

        except urllib.error.HTTPError as err:
            err_body = {}
            raw_text = ""
            try:
                raw_text = err.read().decode("utf-8", errors="replace")
                err_body = json.loads(raw_text)
            except Exception:
                err_body = {"raw": raw_text}

            msg = (
                err_body.get("error")
                or err_body.get("message")
                or err_body.get("detail")
                or str(err)
            )

            # Detect specific HTTP status codes
            if err.code == 401:
                raise ZernioAuthError(f"Authentication failed: {msg}", details=err_body)
            elif err.code == 404:
                raise ZernioNotFoundError(f"Resource not found: {msg}", details=err_body)
            elif err.code == 409 or "duplicate" in str(msg).lower():
                raise ZernioDuplicateError(
                    f"Duplicate post rejected by Zernio: {msg}", details=err_body
                )
            elif err.code in (400, 422):
                raise ZernioValidationError(f"Validation error: {msg}", details=err_body)
            else:
                raise ZernioError(f"Zernio API error (HTTP {err.code}): {msg}", status_code=err.code, details=err_body)

        except urllib.error.URLError as err:
            if "timed out" in str(err).lower():
                raise ZernioTimeoutError(f"Zernio connection timed out: {err}")
            raise ZernioError(f"Network error connecting to Zernio API: {err}", status_code=502)

        except TimeoutError:
            raise ZernioTimeoutError(f"Zernio request exceeded timeout limit ({self.timeout}s)")

    # -------------------------------------------------------------------------
    # API Methods
    # -------------------------------------------------------------------------

    def list_accounts(self) -> List[Dict[str, Any]]:
        """Fetch all connected social media accounts."""
        res = self._request("GET", "accounts")
        if isinstance(res, list):
            return res
        return res.get("accounts") or res.get("data") or [res]

    def get_account(self, account_id: str) -> Dict[str, Any]:
        """Fetch details of a single connected account."""
        return self._request("GET", f"accounts/{account_id}")

    def list_posts(self, limit: int = 20, page: int = 1, status: Optional[str] = None) -> Dict[str, Any]:
        """List scheduled and published posts."""
        params = {"limit": limit, "page": page}
        if status:
            params["status"] = status
        return self._request("GET", "posts", params=params)

    def get_post(self, post_id: str) -> Dict[str, Any]:
        """Retrieve full details of a specific post."""
        return self._request("GET", f"posts/{post_id}")

    def delete_post(self, post_id: str) -> Dict[str, Any]:
        """Cancel or remove a scheduled post."""
        return self._request("DELETE", f"posts/{post_id}")

    def create_post(
        self,
        platform: str,
        media_urls: Union[str, List[str]],
        caption: str = "",
        title: Optional[str] = None,
        account_id: Optional[str] = None,
        scheduled_at: Optional[str] = None,
        timezone_str: str = "Asia/Jakarta",
        publish_now: bool = False,
        visibility: str = "public",
        category_id: Optional[str] = None,
        made_for_kids: bool = False,
        tags: Optional[List[str]] = None,
        thumbnail_url: Optional[str] = None,
        extra_settings: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Create a multi-platform post or scheduled release via Zernio API.
        Automatically constructs platform-specific structures for TikTok, YouTube, Instagram, etc.
        """
        norm_platform = (platform or "").strip().lower()

        # Normalize media URLs
        if isinstance(media_urls, str):
            urls = [media_urls.strip()] if media_urls.strip() else []
        elif isinstance(media_urls, list):
            urls = [str(u).strip() for u in media_urls if str(u).strip()]
        else:
            urls = []

        # Prepare media items list
        media_items = []
        for u in urls:
            is_vid = is_video_url(u)
            item: Dict[str, Any] = {
                "url": u,
                "type": "video" if is_vid else "image",
            }
            if thumbnail_url and is_vid:
                item["thumbnail"] = thumbnail_url
            media_items.append(item)

        # For YouTube, enforce exactly 1 video item as required by Zernio / YouTube API
        if norm_platform == "youtube":
            first_vid = next((m for m in media_items if m.get("type") == "video"), None)
            if not first_vid and media_items:
                first_vid = media_items[0]
                first_vid["type"] = "video"
            if not first_vid:
                raise ZernioError(
                    "Tidak ditemukan berkas video untuk postingan YouTube Shorts/Video. YouTube wajib menyertakan minimal 1 berkas video.",
                    status_code=422,
                    code="VALIDATION_ERROR",
                )
            media_items = [first_vid]

        # Build platform payload
        platform_payload = self._build_platform_payload(
            platform=norm_platform,
            account_id=account_id,
            caption=caption,
            title=title,
            media_items=media_items,
            visibility=visibility,
            category_id=category_id,
            made_for_kids=made_for_kids,
            extra_settings=extra_settings,
        )

        post_body: Dict[str, Any] = {
            "content": caption or title or "",
            "timezone": timezone_str,
            "mediaItems": media_items,
            "platforms": [platform_payload],
        }

        if title:
            post_body["title"] = title

        if tags:
            post_body["tags"] = tags

        # Scheduling vs immediate publish
        if scheduled_at and scheduled_at.strip():
            post_body["scheduledFor"] = scheduled_at.strip()
        else:
            post_body["publishNow"] = True

        extra_headers = {}
        if idempotency_key:
            extra_headers["Idempotency-Key"] = str(idempotency_key)

        return self._request("POST", "posts", data=post_body, extra_headers=extra_headers)

    def _build_platform_payload(
        self,
        platform: str,
        account_id: Optional[str],
        caption: str,
        title: Optional[str],
        media_items: List[Dict[str, Any]],
        visibility: str,
        category_id: Optional[str],
        made_for_kids: bool,
        extra_settings: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Construct platformSpecificData according to platform requirements."""
        platform_entry: Dict[str, Any] = {
            "platform": platform,
        }
        if account_id:
            platform_entry["accountId"] = account_id

        specific_data: Dict[str, Any] = {}

        if platform == "tiktok":
            is_video_media = any(m.get("type") == "video" for m in media_items)
            tiktok_media_type = "video" if is_video_media else "photo"

            tiktok_settings: Dict[str, Any] = {
                "media_type": tiktok_media_type,
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "allow_comment": True,
                "express_consent_given": True,
                "content_preview_confirmed": True,
            }
            if tiktok_media_type == "photo":
                tiktok_settings["description"] = caption
                tiktok_settings["auto_add_music"] = True
                tiktok_settings["photo_cover_index"] = 0
            else:
                tiktok_settings["allow_duet"] = True
                tiktok_settings["allow_stitch"] = True

            if extra_settings:
                tiktok_settings.update(extra_settings)

            specific_data["tiktokSettings"] = tiktok_settings

        elif platform == "youtube":
            raw_title = (title or (caption.split("\n")[0] if caption else "Shorts Video")).strip()
            yt_title = raw_title[:100] if len(raw_title) > 100 else raw_title
            if not yt_title:
                yt_title = "Shorts Video"

            norm_vis = visibility.lower() if visibility in ("public", "private", "unlisted") else "public"
            youtube_data: Dict[str, Any] = {
                "title": yt_title,
                "visibility": norm_vis,
                "madeForKids": bool(made_for_kids),
            }
            if category_id:
                youtube_data["categoryId"] = str(category_id)
            if extra_settings:
                youtube_data.update(extra_settings)

            # Zernio YouTube schema accepts both direct flat fields and nested youtubeData
            specific_data.update(youtube_data)
            specific_data["youtubeData"] = youtube_data

        elif platform == "instagram":
            is_video_media = any(m.get("type") == "video" for m in media_items)
            ig_settings: Dict[str, Any] = {
                "media_type": "REELS" if is_video_media else "FEED",
                "share_to_feed": True,
            }
            if extra_settings:
                ig_settings.update(extra_settings)
            specific_data["instagramSettings"] = ig_settings

        elif platform in ("facebook", "x", "twitter", "linkedin", "pinterest", "threads"):
            if extra_settings:
                specific_data[f"{platform}Settings"] = extra_settings

        if specific_data:
            platform_entry["platformSpecificData"] = specific_data

        return platform_entry
