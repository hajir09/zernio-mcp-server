"""
Zernio Model Context Protocol (MCP) Server.

Lightweight, portable, and zero-dependency MCP server for multi-platform
social media publishing and scheduling via Zernio API.
"""

__version__ = "1.0.0"
__author__ = "INAFA AI Team"

from .config import ConfigManager
from .client import ZernioClient, ZernioError
from .tools import ZernioTools
from .server import StdioMCPServer

__all__ = [
    "ConfigManager",
    "ZernioClient",
    "ZernioError",
    "ZernioTools",
    "StdioMCPServer",
    "__version__",
]
