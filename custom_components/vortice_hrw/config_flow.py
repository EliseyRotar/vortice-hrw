"""Config flow for Vortice HRW."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_HOST, CONF_PORT

from .const import (
    CONF_PAYLOAD_FORMAT,
    DEFAULT_HOST,
    DEFAULT_NODE_ID,
    DEFAULT_PAYLOAD_FORMAT,
    DEFAULT_PORT,
    DOMAIN,
    PAYLOAD_CR,
    PAYLOAD_LITERAL,
)


class VorticeHRWConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            return self.async_create_entry(
                title=f"Vortice HRW ({user_input[CONF_HOST]})",
                data=user_input,
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                    vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                    vol.Required("node_id", default=DEFAULT_NODE_ID): int,
                    vol.Required(
                        CONF_PAYLOAD_FORMAT, default=DEFAULT_PAYLOAD_FORMAT
                    ): vol.In([PAYLOAD_LITERAL, PAYLOAD_CR]),
                }
            ),
            errors=errors,
        )
