"""Paperclip API client — talks to the local Paperclip instance."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp

import config

log = logging.getLogger("paperclip")

HEADERS = {
    "Content-Type": "application/json",
}


def _auth_headers() -> dict[str, str]:
    return {**HEADERS, "Authorization": f"Bearer {config.PAPERCLIP_API_KEY}"}


async def _get(path: str) -> dict[str, Any]:
    url = f"{config.PAPERCLIP_BASE_URL}{path}"
    async with aiohttp.ClientSession() as s:
        async with s.get(url, headers=_auth_headers()) as r:
            r.raise_for_status()
            return await r.json()


async def _post(path: str, body: dict | None = None) -> dict[str, Any]:
    url = f"{config.PAPERCLIP_BASE_URL}{path}"
    async with aiohttp.ClientSession() as s:
        async with s.post(url, headers=_auth_headers(), json=body or {}) as r:
            r.raise_for_status()
            return await r.json()


# ── Agent helpers ────────────────────────────────────────────────


async def list_agents() -> list[dict[str, Any]]:
    """Return all agents for the configured company."""
    # The list endpoint uses company UUID, but we can also try the
    # company-scoped route. Fall back to iterating known shortnames.
    try:
        data = await _get(f"/api/companies/{config.PAPERCLIP_COMPANY}/agents")
        if isinstance(data, list):
            return data
        return data.get("agents", data.get("data", []))
    except Exception:
        log.warning("Company-scoped agent list failed, trying individual lookups")
        agents = []
        for name in ("ceo", "engineer", "pulse", "push", "scout"):
            try:
                a = await get_agent_by_name(name)
                if a:
                    agents.append(a)
            except Exception:
                pass
        return agents


async def get_agent(uuid: str) -> dict[str, Any]:
    """Get a single agent by UUID."""
    return await _get(f"/api/agents/{uuid}")


async def get_agent_by_name(shortname: str) -> dict[str, Any] | None:
    """Try to resolve a shortname via the AGENT_MAP or direct lookup."""
    uuid = config.AGENT_MAP.get(shortname.lower())
    if uuid:
        return await get_agent(uuid)
    # Fallback: try the UI-style route (won't work on API, but worth a shot)
    try:
        return await _get(f"/api/agents/{shortname}?companyId={config.PAPERCLIP_COMPANY}")
    except Exception:
        return None


async def populate_agent_map() -> None:
    """Fill AGENT_MAP with shortname → UUID from the API."""
    agents = await list_agents()
    for a in agents:
        name = (a.get("role") or a.get("name", "")).lower()
        config.AGENT_MAP[name] = a["id"]
        # Also map by display name
        display = a.get("name", "").lower()
        if display and display != name:
            config.AGENT_MAP[display] = a["id"]
    log.info("Agent map: %s", config.AGENT_MAP)


# ── Issue / task helpers ─────────────────────────────────────────


async def list_issues(status: str | None = None) -> list[dict[str, Any]]:
    """List issues, optionally filtered by status."""
    path = f"/api/companies/{config.PAPERCLIP_COMPANY}/issues"
    if status:
        path += f"?status={status}"
    try:
        data = await _get(path)
        if isinstance(data, list):
            return data
        return data.get("issues", data.get("data", []))
    except Exception as e:
        log.error("Failed to list issues: %s", e)
        return []


async def assign_task(agent_name: str, title: str, description: str = "") -> dict[str, Any] | None:
    """Create a new issue and assign it to an agent."""
    uuid = config.AGENT_MAP.get(agent_name.lower())
    if not uuid:
        log.error("Unknown agent: %s", agent_name)
        return None
    try:
        return await _post(
            f"/api/companies/{config.PAPERCLIP_COMPANY}/issues",
            {
                "title": title,
                "description": description,
                "assigneeAgentId": uuid,
            },
        )
    except Exception as e:
        log.error("Failed to assign task: %s", e)
        return None


async def trigger_heartbeat(agent_name: str) -> dict[str, Any] | None:
    """Trigger a heartbeat run for an agent."""
    uuid = config.AGENT_MAP.get(agent_name.lower())
    if not uuid:
        log.error("Unknown agent: %s", agent_name)
        return None
    try:
        return await _post(f"/api/agents/{uuid}/heartbeat")
    except Exception as e:
        log.error("Failed to trigger heartbeat: %s", e)
        return None
