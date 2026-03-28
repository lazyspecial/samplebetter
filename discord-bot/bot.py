#!/usr/bin/env python3
"""SampleBetter Discord Bot — command center for Paperclip agents.

Usage:
    pip install -r requirements.txt
    # Edit .env with your DISCORD_TOKEN and PAPERCLIP_API_KEY
    python bot.py
"""
from __future__ import annotations

import logging
import sys

import discord

import config
import commands
import events

# ── Logging ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)-12s %(levelname)-8s %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("bot")

# ── Validate config ──────────────────────────────────────────────
if not config.DISCORD_TOKEN or config.DISCORD_TOKEN.startswith("your-"):
    log.error("DISCORD_TOKEN not set in .env — grab it from the Discord Developer Portal")
    sys.exit(1)

if not config.PAPERCLIP_API_KEY or config.PAPERCLIP_API_KEY.startswith("pcp_your"):
    log.warning("PAPERCLIP_API_KEY not set — Paperclip commands will fail")

# ── Bot setup ────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)
bot.tree = discord.app_commands.CommandTree(bot)

# Register slash commands
commands.register(bot.tree)


@bot.event
async def on_ready():
    await events.on_ready(bot)


# ── Run ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    bot.run(config.DISCORD_TOKEN)
