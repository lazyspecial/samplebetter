# SampleBetter Discord Bot

Command center for Paperclip agents. Talk to your AI team from Discord.

## Commands

| Command | What it does |
|---|---|
| `/agents` | List all agents and their status |
| `/status` | Quick overview — running agents + open issues |
| `/assign <agent> <task>` | Create an issue and assign it to an agent |
| `/heartbeat <agent>` | Trigger a heartbeat run |
| `/issues` | List open issues |

## Setup

```bash
cd discord-bot
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in:
- `DISCORD_TOKEN` — from Discord Developer Portal
- `PAPERCLIP_API_KEY` — long-lived key from Paperclip API

```bash
python bot.py
```

## Architecture

- `bot.py` — entry point, client setup
- `config.py` — reads .env
- `paperclip.py` — async Paperclip API client
- `commands.py` — slash command definitions
- `events.py` — event handlers (on_ready, command sync)
