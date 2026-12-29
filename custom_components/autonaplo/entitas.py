"""Közös entitás."""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, JEL
from .naplo import Naplo


class AutoEntitas(Entity):
    """Az autó adatváltozására frissül."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, naplo: Naplo, kulcs: str) -> None:
        self.naplo = naplo
        self._attr_unique_id = f"{naplo.entry.entry_id}_{kulcs}"
        self._attr_translation_key = kulcs
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, naplo.entry.entry_id)}, name=naplo.auto["nev"], manufacturer="Autónapló", model=naplo.auto.get("rendszam") or None)

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, JEL.format(self.naplo.entry.entry_id), self.async_write_ha_state))
