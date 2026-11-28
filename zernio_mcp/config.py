"""
Configuration manager for Zernio MCP Server.

Provides seamless loading, saving, and resolution of API keys, account mappings,
and platform defaults from environment variables and local JSON configuration files.
Designed for zero-dependency execution on both desktop environments and Termux.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger("zernio_mcp.config")

DEFAULT_BASE_URL = "https://api.zernio.com/v1"
DEFAULT_TIMEZONE = "Asia/Jakarta"


class ConfigManager:
    """Manages Zernio credentials and platform configurations."""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = self._resolve_config_path(config_path)
        self.data: Dict[str, Any] = self._load_file_config()

    def _resolve_config_path(self, explicit_path: Optional[str]) -> Path:
        """Resolve the target path for configuration storage."""
        if explicit_path:
            return Path(explicit_path).expanduser().resolve()

        env_path = os.getenv("ZERNIO_CONFIG_PATH")
        if env_path:
            return Path(env_path).expanduser().resolve()

        # Check local folder first
        local_cfg = Path("zernio_config.json").resolve()
        if local_cfg.exists():
            return local_cfg

        # Fallback to user home config: ~/.config/zernio/config.json
        user_cfg = Path.home() / ".config" / "zernio" / "config.json"
        return user_cfg

    def _load_file_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file if available."""
        if self.config_path and self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        return json.loads(content)
            except Exception as e:
                logger.warning(f"Failed to read config file {self.config_path}: {e}")
        return {}

    def save(self) -> bool:
        """Persist current configuration to disk."""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save config to {self.config_path}: {e}")
            return False

    def get_api_key(self) -> Optional[str]:
        """Resolve Zernio API Key with environment variable precedence."""
        # 1. Environment variable
        env_key = os.getenv("ZERNIO_API_KEY")
        if env_key and env_key.strip():
            return env_key.strip()

        # 2. File config
        cfg_key = self.data.get("api_key")
        if cfg_key and str(cfg_key).strip():
            return str(cfg_key).strip()

        return None

    def set_api_key(self, api_key: str) -> bool:
        """Set and persist Zernio API Key."""
        self.data["api_key"] = api_key.strip()
        return self.save()

    def get_base_url(self) -> str:
        """Get Zernio API base URL."""
        return os.getenv("ZERNIO_BASE_URL", self.data.get("base_url", DEFAULT_BASE_URL)).rstrip("/")

    def get_default_timezone(self) -> str:
        """Get default timezone for scheduling."""
        return os.getenv("ZERNIO_DEFAULT_TIMEZONE", self.data.get("default_timezone", DEFAULT_TIMEZONE))

    def get_account_id(self, platform: str) -> Optional[str]:
        """Get default account ID mapped to a specific platform."""
        norm_platform = (platform or "").strip().lower()
        
        # 1. Check platform-specific env (e.g. ZERNIO_ACCOUNT_ID_TIKTOK, ZERNIO_ACCOUNT_ID_YOUTUBE)
        env_key = f"ZERNIO_ACCOUNT_ID_{norm_platform.upper()}"
        env_acc = os.getenv(env_key)
        if env_acc and env_acc.strip():
            return env_acc.strip()

        # 2. Check accounts map in file config
        accounts = self.data.get("accounts", {})
        if isinstance(accounts, dict) and norm_platform in accounts:
            val = accounts[norm_platform]
            if val and str(val).strip():
                return str(val).strip()

        # 3. Check generic account ID fallback
        generic_env = os.getenv("ZERNIO_ACCOUNT_ID")
        if generic_env and generic_env.strip():
            return generic_env.strip()

        return self.data.get("default_account_id")

    def set_account_id(self, platform: str, account_id: str) -> bool:
        """Set default account ID for a platform."""
        norm_platform = (platform or "").strip().lower()
        if "accounts" not in self.data or not isinstance(self.data["accounts"], dict):
            self.data["accounts"] = {}
        self.data["accounts"][norm_platform] = account_id.strip()
        return self.save()

    def as_dict(self) -> Dict[str, Any]:
        """Return safe representation of configuration without leaking full secrets."""
        key = self.get_api_key()
        masked_key = f"{key[:4]}...{key[-4:]}" if key and len(key) >= 8 else ("Set" if key else "Not Set")
        return {
            "config_path": str(self.config_path),
            "base_url": self.get_base_url(),
            "api_key_configured": bool(key),
            "api_key_masked": masked_key,
            "default_timezone": self.get_default_timezone(),
            "accounts": self.data.get("accounts", {}),
            "default_account_id": self.data.get("default_account_id"),
        }
