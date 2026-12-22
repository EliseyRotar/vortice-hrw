"""Sensor platform for Vortice HRW (mesh diagnostics)."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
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
    async_add_entities([
        VorticeSpeedSensor(hub),
        VorticeTopologySensor(hub),
        VorticeDeviceIdSensor(hub),
    ])


class VorticeSpeedSensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Speed"

    def __init__(self, hub):
        self._hub = hub
        self._attr_unique_id = f"{hub.node_id}_speed"
        hub.add_listener(self._on_update)

    def _on_update(self):
        self.schedule_update_ha_state()

    @property
    def available(self):
        return self._hub.available

    @property
    def native_value(self):
        return self._hub.speed


class VorticeTopologySensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Mesh nodes"

    def __init__(self, hub):
        self._hub = hub
        self._attr_unique_id = f"{hub.node_id}_topology"
        hub.add_listener(self._on_update)

    def _on_update(self):
        self.schedule_update_ha_state()

    @property
    def available(self):
        return self._hub.available

    @property
    def native_value(self):
        return len(self._hub.topology)

    @property
    def extra_state_attributes(self):
        return {"nodes": [hex(n) for n in self._hub.topology]}


class VorticeDeviceIdSensor(SensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Device node ID"

    def __init__(self, hub):
        self._hub = hub
        self._attr_unique_id = f"{hub.node_id}_device_id"
        hub.add_listener(self._on_update)

    def _on_update(self):
        self.schedule_update_ha_state()

    @property
    def available(self):
        return self._hub.available

    @property
    def native_value(self):
        if self._hub.device_node_id is None:
            return None
        return hex(self._hub.device_node_id)
