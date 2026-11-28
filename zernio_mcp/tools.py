"""
Tool definitions and execution handlers for Zernio MCP Server.

Implements standard MCP tool schemas and execution wrappers for multi-platform
posting, account inspection, queue management, and local configuration.
"""

import json
import logging
from typing import Dict, Any, List, Optional
from .client import ZernioClient, ZernioError
from .config import ConfigManager

logger = logging.getLogger("zernio_mcp.tools")


# ---------------------------------------------------------------------------
# MCP Tool Schemas (JSON Schema Specification)
# ---------------------------------------------------------------------------

TOOLS_DEFINITIONS: List[Dict[str, Any]] = [
    {
        "name": "zernio_post",
        "description": (
            "Unggah atau jadwalkan postingan konten (video Shorts/Reels atau carousel foto) "
            "ke multi-platform media sosial (TikTok, YouTube, Instagram, Facebook, X, Pinterest, dll.) "
            "melalui Zernio API."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "platform": {
                    "type": "string",
                    "description": "Platform tujuan: 'tiktok', 'youtube', 'instagram', 'facebook', 'x', 'pinterest', 'linkedin', 'threads'.",
                },
                "media_urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Daftar URL publik berkas media (video mp4 atau gambar jpg/png).",
                },
                "caption": {
                    "type": "string",
                    "description": "Teks deskripsi atau caption postingan.",
                },
                "title": {
                    "type": "string",
                    "description": "Judul postingan (wajib untuk video YouTube).",
                },
                "account_id": {
                    "type": "string",
                    "description": "ID Akun Zernio tujuan. Jika kosong, akan otomatis mengambil dari konfigurasi tersimpan.",
                },
                "scheduled_at": {
                    "type": "string",
                    "description": "Waktu posting ISO 8601 (contoh: 2026-11-28T15:30:00). Kosongkan untuk publish langsung sekarang.",
                },
                "timezone": {
                    "type": "string",
                    "description": "Zona waktu IANA (default: Asia/Jakarta).",
                },
                "visibility": {
                    "type": "string",
                    "enum": ["public", "private", "unlisted"],
                    "description": "Visibilitas YouTube: public, private, atau unlisted (default: public).",
                },
                "category_id": {
                    "type": "string",
                    "description": "Kategori YouTube (contoh: '22' untuk People & Blogs).",
                },
                "made_for_kids": {
                    "type": "boolean",
                    "description": "Apakah konten ditujukan untuk anak-anak di YouTube (default: false).",
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Daftar tag atau hashtag postingan.",
                },
                "thumbnail_url": {
                    "type": "string",
                    "description": "URL thumbnail gambar kustom untuk video.",
                },
                "extra_settings": {
                    "type": "object",
                    "description": "Pengaturan spesifik tambahan untuk platform tertentu.",
                },
            },
            "required": ["platform", "media_urls"],
        },
    },
    {
        "name": "zernio_list_accounts",
        "description": "Mengambil daftar semua akun media sosial yang telah terhubung dan aktif di Zernio API.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "zernio_list_posts",
        "description": "Mengambil daftar riwayat publikasi atau antrian postingan terjadwal di Zernio.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Jumlah postingan per halaman (default: 20).",
                },
                "page": {
                    "type": "integer",
                    "description": "Nomor halaman (default: 1).",
                },
                "status": {
                    "type": "string",
                    "enum": ["scheduled", "published", "failed"],
                    "description": "Filter status postingan opsional.",
                },
            },
        },
    },
    {
        "name": "zernio_get_post",
        "description": "Melihat detail status publikasi, antrian jadwal, atau pesan error postingan berdasarkan post_id Zernio.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "post_id": {
                    "type": "string",
                    "description": "ID postingan unik dari Zernio.",
                },
            },
            "required": ["post_id"],
        },
    },
    {
        "name": "zernio_delete_post",
        "description": "Menghapus atau membatalkan postingan terjadwal dari antrian Zernio.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "post_id": {
                    "type": "string",
                    "description": "ID postingan Zernio yang akan dihapus.",
                },
            },
            "required": ["post_id"],
        },
    },
    {
        "name": "zernio_configure",
        "description": (
            "Memeriksa atau memperbarui konfigurasi lokal Zernio "
            "(API Key, ID akun default per platform, zona waktu default)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["get", "set"],
                    "description": "'get' untuk melihat konfigurasi aktif, 'set' untuk mengubah konfigurasi.",
                },
                "api_key": {
                    "type": "string",
                    "description": "Zernio API Key baru untuk disimpan.",
                },
                "platform": {
                    "type": "string",
                    "description": "Nama platform untuk mapping account_id (misal: 'tiktok', 'youtube').",
                },
                "account_id": {
                    "type": "string",
                    "description": "ID Akun Zernio default untuk platform tersebut.",
                },
                "default_timezone": {
                    "type": "string",
                    "description": "Zona waktu IANA default baru (misal: 'Asia/Jakarta').",
                },
            },
            "required": ["action"],
        },
    },
]


class ZernioTools:
    """Dispatches MCP tool executions to ZernioClient and ConfigManager."""

    def __init__(self, config: ConfigManager, client: ZernioClient):
        self.config = config
        self.client = client

    def get_definitions(self) -> List[Dict[str, Any]]:
        return TOOLS_DEFINITIONS

    def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatch tool by name and return standard result dictionary."""
        handler_name = f"tool_{name}"
        handler = getattr(self, handler_name, None)
        if not handler:
            return {
                "isError": True,
                "content": [{"type": "text", "text": f"Tool '{name}' is not supported by Zernio MCP Server."}],
            }

        try:
            result = handler(arguments or {})
            formatted_text = json.dumps(result, indent=2, ensure_ascii=False)
            return {
                "isError": False,
                "content": [{"type": "text", "text": formatted_text}],
            }
        except ZernioError as err:
            logger.warning(f"Zernio API error in {name}: {err.message}")
            return {
                "isError": True,
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "status": "error",
                                "code": err.code,
                                "status_code": err.status_code,
                                "message": err.message,
                                "details": err.details,
                            },
                            indent=2,
                            ensure_ascii=False,
                        ),
                    }
                ],
            }
        except Exception as exc:
            logger.exception(f"Unexpected error executing {name}")
            return {
                "isError": True,
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(
                            {
                                "status": "error",
                                "code": "INTERNAL_SERVER_ERROR",
                                "message": str(exc),
                            },
                            indent=2,
                            ensure_ascii=False,
                        ),
                    }
                ],
            }

    # -------------------------------------------------------------------------
    # Tool Handlers
    # -------------------------------------------------------------------------

    def tool_zernio_post(self, args: Dict[str, Any]) -> Dict[str, Any]:
        platform = args.get("platform", "").strip().lower()
        media_urls = args.get("media_urls", [])

        # Auto-resolve account ID if not provided
        account_id = args.get("account_id")
        if not account_id:
            account_id = self.config.get_account_id(platform)

        if not account_id:
            # Let's attempt to look up from connected accounts
            try:
                accounts = self.client.list_accounts()
                matched = [
                    a for a in accounts
                    if str(a.get("platform", "")).lower() == platform
                ]
                if matched:
                    account_id = matched[0].get("id") or matched[0].get("_id")
                    logger.info(f"Auto-resolved Zernio account_id: {account_id} for platform {platform}")
            except Exception as e:
                logger.debug(f"Could not auto-fetch accounts: {e}")

        if not account_id:
            raise ZernioError(
                f"ID Akun Zernio untuk platform '{platform}' tidak ditemukan. "
                f"Harap sertakan parameter 'account_id' atau simpan default dengan tool 'zernio_configure'.",
                status_code=422,
                code="ACCOUNT_ID_MISSING",
            )

        timezone_str = args.get("timezone") or self.config.get_default_timezone()

        response = self.client.create_post(
            platform=platform,
            media_urls=media_urls,
            caption=args.get("caption", ""),
            title=args.get("title"),
            account_id=account_id,
            scheduled_at=args.get("scheduled_at"),
            timezone_str=timezone_str,
            visibility=args.get("visibility", "public"),
            category_id=args.get("category_id"),
            made_for_kids=args.get("made_for_kids", False),
            tags=args.get("tags"),
            thumbnail_url=args.get("thumbnail_url"),
            extra_settings=args.get("extra_settings"),
        )

        post_obj = response.get("post") or response
        post_id = post_obj.get("_id") or response.get("_id") or "post_success"
        post_status = post_obj.get("status", "scheduled" if args.get("scheduled_at") else "published")

        return {
            "status": "success",
            "message": f"Konten berhasil {'dijadwalkan' if args.get('scheduled_at') else 'dipublikasikan'} ke {platform}.",
            "post_id": post_id,
            "post_status": post_status,
            "platform": platform,
            "account_id": account_id,
            "scheduled_at": post_obj.get("scheduledFor") or args.get("scheduled_at"),
            "raw_response": response,
        }

    def tool_zernio_list_accounts(self, args: Dict[str, Any]) -> Dict[str, Any]:
        accounts = self.client.list_accounts()
        return {
            "status": "success",
            "total_accounts": len(accounts),
            "accounts": accounts,
        }

    def tool_zernio_list_posts(self, args: Dict[str, Any]) -> Dict[str, Any]:
        limit = int(args.get("limit", 20))
        page = int(args.get("page", 1))
        status = args.get("status")
        return self.client.list_posts(limit=limit, page=page, status=status)

    def tool_zernio_get_post(self, args: Dict[str, Any]) -> Dict[str, Any]:
        post_id = args["post_id"]
        return self.client.get_post(post_id)

    def tool_zernio_delete_post(self, args: Dict[str, Any]) -> Dict[str, Any]:
        post_id = args["post_id"]
        res = self.client.delete_post(post_id)
        return {
            "status": "success",
            "message": f"Postingan {post_id} berhasil dihapus/dibatalkan.",
            "response": res,
        }

    def tool_zernio_configure(self, args: Dict[str, Any]) -> Dict[str, Any]:
        action = args.get("action", "get").lower()
        if action == "set":
            updated = []
            if "api_key" in args and args["api_key"]:
                self.config.set_api_key(args["api_key"])
                self.client.set_api_key(args["api_key"])
                updated.append("api_key")

            if "platform" in args and "account_id" in args:
                plat = args["platform"].strip().lower()
                acc = args["account_id"].strip()
                if plat and acc:
                    self.config.set_account_id(plat, acc)
                    updated.append(f"account_id ({plat})")

            if "default_timezone" in args and args["default_timezone"]:
                self.config.data["default_timezone"] = args["default_timezone"].strip()
                self.config.save()
                updated.append("default_timezone")

            return {
                "status": "success",
                "message": f"Konfigurasi berhasil diperbarui: {', '.join(updated) if updated else 'tidak ada perubahan'}.",
                "config": self.config.as_dict(),
            }

        # action == "get"
        return {
            "status": "success",
            "config": self.config.as_dict(),
        }
