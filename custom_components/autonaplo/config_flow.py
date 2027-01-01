"""Beállítás a felületről."""
from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector as sel

from .const import CONF_AR, CONF_ERTESITES, CONF_KM, CONF_MOBIL, CONF_JARMU, JARMUVEK, CONF_KOVETO, CONF_NEV, CONF_OCR, CONF_PONTOK_NAP, CONF_RENDSZAM, CONF_TOLTO, CONF_WAZE_REGIO, DOMAIN


def _urlap(hass, d: dict) -> vol.Schema:
    ert = sorted(f"notify.{n}" for n in hass.services.async_services_for_domain("notify") if n not in ("send_message", "persistent_notification"))
    javaslat = lambda k: {"suggested_value": d.get(k)}  # noqa: E731
    return vol.Schema({
        vol.Required(CONF_NEV, default=d.get(CONF_NEV, "Autó")): sel.TextSelector(),
        vol.Optional(CONF_RENDSZAM, description=javaslat(CONF_RENDSZAM)): sel.TextSelector(),
        vol.Optional(CONF_ERTESITES, description=javaslat(CONF_ERTESITES)): sel.SelectSelector(sel.SelectSelectorConfig(options=ert, custom_value=True, mode=sel.SelectSelectorMode.DROPDOWN)),
        vol.Optional(CONF_KOVETO, description=javaslat(CONF_KOVETO)): sel.EntitySelector(sel.EntitySelectorConfig(domain=["device_tracker", "person"])),
        vol.Required(CONF_PONTOK_NAP, default=d.get(CONF_PONTOK_NAP, 365)): sel.NumberSelector(sel.NumberSelectorConfig(min=1, max=3650, mode=sel.NumberSelectorMode.BOX)),
        vol.Optional(CONF_OCR, description=javaslat(CONF_OCR)): sel.TextSelector(sel.TextSelectorConfig(type=sel.TextSelectorType.URL)),
        **{vol.Optional(k, description=javaslat(k)): sel.EntitySelector(sel.EntitySelectorConfig(domain="sensor")) for k in (CONF_AR, CONF_KM, CONF_TOLTO, CONF_MOBIL)},
        vol.Required(CONF_WAZE_REGIO, default=d.get(CONF_WAZE_REGIO, "eu")): sel.SelectSelector(sel.SelectSelectorConfig(options=["eu", "us", "na", "il", "au"], mode=sel.SelectSelectorMode.DROPDOWN)),
    })


class AutonaploFlow(ConfigFlow, domain=DOMAIN):
    """Új autó."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=user_input[CONF_NEV], data=user_input)
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_JARMU, default="auto"): sel.SelectSelector(sel.SelectSelectorConfig(options=list(JARMUVEK), translation_key=CONF_JARMU, mode=sel.SelectSelectorMode.LIST)),
        }).extend(_urlap(self.hass, {}).schema))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Beallitas()


class Beallitas(OptionsFlow):
    """Módosítás."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            # a kiürített mezők ne a régi értékre essenek vissza
            for k in (CONF_RENDSZAM, CONF_ERTESITES, CONF_KOVETO, CONF_OCR, CONF_AR, CONF_TOLTO, CONF_KM, CONF_MOBIL):
                user_input.setdefault(k, "")
            self.hass.config_entries.async_update_entry(self.config_entry, title=user_input[CONF_NEV])
            return self.async_create_entry(data=user_input)
        return self.async_show_form(step_id="init", data_schema=_urlap(self.hass, {**self.config_entry.data, **self.config_entry.options}))
