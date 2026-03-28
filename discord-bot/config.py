"""Bot configuration — reads from .env"""
import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
PAPERCLIP_API_KEY = os.getenv("PAPERCLIP_API_KEY", "")
PAPERCLIP_BASE_URL = os.getenv("PAPERCLIP_BASE_URL", "http://127.0.0.1:3100")
PAPERCLIP_COMPANY = os.getenv("PAPERCLIP_COMPANY", "SAM")

# Agent shortnames → UUIDs (populated at startup via API)
AGENT_MAP: dict[str, str] = {}
