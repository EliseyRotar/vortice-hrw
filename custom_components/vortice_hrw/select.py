"""Select platform for Vortice HRW (operating mode)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, MODE_NAMES

OPTIONS = list(MODE_NAMES.values())


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    hub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([VorticeModeSelect(hub)])


class VorticeModeSelect(SelectEntity):
    _attr_has_entity_name = True
    _attr_name = "Mode"
    _attr_options = OPTIONS
    # M0-M3 sent from software has never been verified with a camera
    # (analysis/37). Disabled by default; enable it from the entity registry.
    _attr_assumed_state = True

    def __init__(self, hub):
        self._hub = hub
        self._attr_unique_id = f"{hub.node_id}_mode"
        hub.add_listener(self._on_update)

    def _on_update(self):
        self.schedule_update_ha_state()

    @property
    def available(self):
        return self._hub.available

    @property
    def current_option(self):
        return self._hub.mode_name

    async def async_select_option(self, option: str) -> None:
        mode = {v: k for k, v in MODE_NAMES.items()}[option]
        await self._hub.async_set_mode(mode)
