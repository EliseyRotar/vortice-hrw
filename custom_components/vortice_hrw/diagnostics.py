"""Diagnostics platform for Vortice HRW."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

TO_REDACT = {}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    hub = hass.data[DOMAIN][entry.entry_id]
    return async_redact_data(
        {
            "connected": hub.available,
            "node_id": hex(hub.node_id),
            "device_node_id": hex(hub.device_node_id) if hub.device_node_id else None,
            "topology": [hex(n) for n in hub.topology],
            "speed": hub.speed,
            "mode": hub.mode,
            "last_seen": hub.last_seen,
        },
        TO_REDACT,
    )
