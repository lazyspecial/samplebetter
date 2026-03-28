"""Discord slash commands — the control surface for Paperclip agents."""
from __future__ import annotations

import logging

import discord
from discord import app_commands

import paperclip
import config

log = logging.getLogger("commands")


def register(tree: app_commands.CommandTree, guild: discord.Object | None = None):
    """Register all slash commands on the tree."""

    @tree.command(name="agents", description="List all Paperclip agents and their status")
    async def cmd_agents(interaction: discord.Interaction):
        await interaction.response.defer()
        agents = await paperclip.list_agents()
        if not agents:
            await interaction.followup.send("No agents found or API unreachable.")
            return
        lines = []
        for a in agents:
            name = a.get("name", "?")
            status = a.get("status", "unknown")
            emoji = {"running": "\u2705", "paused": "\u23f8\ufe0f", "idle": "\u26aa"}.get(status, "\u2753")
            lines.append(f"{emoji} **{name}** — {status}")
        embed = discord.Embed(
            title="Paperclip Agents",
            description="\n".join(lines),
            color=0x00D4B1,
        )
        await interaction.followup.send(embed=embed)

    @tree.command(name="status", description="Get a quick status overview")
    async def cmd_status(interaction: discord.Interaction):
        await interaction.response.defer()
        agents = await paperclip.list_agents()
        issues = await paperclip.list_issues()
        running = sum(1 for a in agents if a.get("status") == "running")
        total = len(agents)
        open_issues = len([i for i in issues if i.get("status") not in ("done", "cancelled")])
        embed = discord.Embed(
            title="SampleBetter — Status",
            color=0x00D4B1,
        )
        embed.add_field(name="Agents", value=f"{running}/{total} running", inline=True)
        embed.add_field(name="Open Issues", value=str(open_issues), inline=True)
        await interaction.followup.send(embed=embed)

    @tree.command(name="assign", description="Assign a task to an agent")
    @app_commands.describe(agent="Agent name (e.g. pulse, scout, push)", task="Task title")
    async def cmd_assign(interaction: discord.Interaction, agent: str, task: str):
        await interaction.response.defer()
        result = await paperclip.assign_task(agent, task)
        if result:
            issue_id = result.get("identifier", result.get("id", "?"))
            await interaction.followup.send(f"Created **{issue_id}**: {task} → assigned to **{agent.upper()}**")
        else:
            await interaction.followup.send(f"Failed to assign task. Check agent name: `{agent}`")

    @tree.command(name="heartbeat", description="Trigger a heartbeat run for an agent")
    @app_commands.describe(agent="Agent name (e.g. ceo, pulse, scout, push)")
    async def cmd_heartbeat(interaction: discord.Interaction, agent: str):
        await interaction.response.defer()
        result = await paperclip.trigger_heartbeat(agent)
        if result:
            run_id = result.get("id", "started")
            await interaction.followup.send(f"Heartbeat triggered for **{agent.upper()}** — run `{run_id}`")
        else:
            await interaction.followup.send(f"Failed to trigger heartbeat for `{agent}`.")

    @tree.command(name="issues", description="List open issues")
    async def cmd_issues(interaction: discord.Interaction):
        await interaction.response.defer()
        issues = await paperclip.list_issues()
        open_issues = [i for i in issues if i.get("status") not in ("done", "cancelled")]
        if not open_issues:
            await interaction.followup.send("No open issues.")
            return
        lines = []
        for i in open_issues[:15]:  # cap at 15 to avoid embed limits
            ident = i.get("identifier", "?")
            title = i.get("title", "Untitled")
            status = i.get("status", "?")
            lines.append(f"`{ident}` {title} — *{status}*")
        embed = discord.Embed(
            title="Open Issues",
            description="\n".join(lines),
            color=0x00D4B1,
        )
        if len(open_issues) > 15:
            embed.set_footer(text=f"+{len(open_issues) - 15} more")
        await interaction.followup.send(embed=embed)

    log.info("Slash commands registered")
