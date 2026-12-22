"""Fan platform for Vortice HRW."""

from __future__ import annotations

from homeassistant.components.fan import (
    FanEntity,
    FanEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    hub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([VorticeFan(hub)])


class VorticeFan(FanEntity):
    _attr_has_entity_name = True
    _attr_name = None
    # Speed control confirmed by the session 18 blind test. Mode is a separate
    # select entity (disabled by default, not yet verified).
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )
    _attr_speed_count = 5
    # The device does not confirm remote commands: state is the last command
    # sent, corrected when the device broadcasts a local change.
    _attr_assumed_state = True

    def __init__(self, hub):
        self._hub = hub
        self._attr_unique_id = f"{hub.node_id}_fan"
        hub.add_listener(self._on_update)

    def _on_update(self):
        self.schedule_update_ha_state()

    @property
    def available(self):
        return self._hub.available

    @property
    def is_on(self):
        return self._hub.speed is not None

    @property
    def percentage(self):
        if self._hub.speed is None:
            return None
        return int(self._hub.speed * 100 / 5)

    async def async_turn_on(self, percentage=None, preset_mode=None, **kwargs):
        if percentage is not None:
            speed = max(1, min(5, round(percentage / 100 * 5)))
            await self._hub.async_set_speed(speed)
        elif self._hub.speed is None:
            await self._hub.async_set_speed(3)

    async def async_turn_off(self, **kwargs):
        # firmware has no power-off over mesh; set minimum speed
        await self._hub.async_set_speed(1)

    async def async_set_percentage(self, percentage: int):
        speed = max(1, min(5, round(percentage / 100 * 5)))
        await self._hub.async_set_speed(speed)
