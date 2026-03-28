"""Discord event handlers — startup, errors, and future webhook receivers."""
from __future__ import annotations

import logging

import discord

import paperclip

log = logging.getLogger("events")


async def on_ready(bot: discord.Client):
    """Called when the bot connects to Discord."""
    log.info("Logged in as %s (ID: %s)", bot.user, bot.user.id)

    # Populate the agent shortname → UUID map
    try:
        await paperclip.populate_agent_map()
        log.info("Paperclip agent map loaded")
    except Exception as e:
        log.error("Failed to load agent map: %s", e)

    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        log.info("Synced %d slash commands", len(synced))
    except Exception as e:
        log.error("Failed to sync commands: %s", e)

    log.info("Bot is ready.")
