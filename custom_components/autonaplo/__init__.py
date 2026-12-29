"""Autónapló: tankolás, költségek, emlékeztetők és útnapló."""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import voluptuous as vol
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from . import api
from .const import DOMAIN, KATEGORIAK, VERZIO
from .kepek import ExportView, ImportView, KepLekeres, KepView, PdfView, UtakView
from .naplo import Naplo
from .nyelv import Hiba

_LOGGER = logging.getLogger(__name__)
KARTYA = f"/{DOMAIN}_fajlok/autonaplo-card.js"
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
AutonaploEntry = ConfigEntry[Naplo]

_AUTO = {vol.Optional("auto"): cv.string}
_HELY = {**_AUTO, vol.Inclusive("lat", "hely"): cv.latitude, vol.Inclusive("lon", "hely"): cv.longitude}


def _eroforrasok(hass: HomeAssistant):
    """A dashboard-erőforrások, ha a felületről kezelhetők (YAML-módban nem)."""
    r = getattr(hass.data.get("lovelace"), "resources", None)
    return r if hasattr(r, "async_create_item") else None


async def _kartya_be(hass: HomeAssistant) -> None:
    """A kártya felvétele az erőforrások közé.

    Így a dashboard tölti be, a felület indulása után. Az add_extra_js_url néha megelőzi a felületet, és olyankor a kártya elvész.
    """
    url, a = f"{KARTYA}?v={VERZIO}", hass.data.setdefault(f"{DOMAIN}_kartya", {"zar": asyncio.Lock(), "extra": False})
    async with a["zar"]:
        try:
            if r := _eroforrasok(hass):
                # betöltés nélkül a mentés felülírná a többi kártyát
                await r.async_get_info()
                van = [x for x in r.async_items() if x["url"].split("?")[0] == KARTYA]
                if not van:
                    await r.async_create_item({"res_type": "module", "url": url})
                elif van[0]["url"] != url:
                    await r.async_update_item(van[0]["id"], {"res_type": "module", "url": url})
                for x in van[1:]:
                    await r.async_delete_item(x["id"])
                return
        except Exception:  # noqa: BLE001 - a napló kártya nélkül is működjön
            _LOGGER.exception("A kártyát nem sikerült felvenni az erőforrások közé")
        if not a["extra"]:
            a["extra"] = True
            add_extra_js_url(hass, url)


def _naplo(hass: HomeAssistant, call: ServiceCall) -> Naplo:
    """A kért autó, vagy az egyetlen."""
    mind = [e.runtime_data for e in hass.config_entries.async_loaded_entries(DOMAIN)]
    if nev := call.data.get("auto"):
        mind = [n for n in mind if nev.casefold() in (n.entry.entry_id.casefold(), n.auto["nev"].casefold(), (n.auto.get("rendszam") or "").casefold())]
    if len(mind) != 1:
        raise ServiceValidationError("Több vagy egyetlen autó sem illik rá. Add meg az autó nevét vagy rendszámát.")
    return mind[0]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Közös részek: kártya, websocket, műveletek."""
    mappa = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths([StaticPathConfig(f"/{DOMAIN}_fajlok", str(mappa), True)])
    api.regisztral(hass)
    for v in (KepView, KepLekeres, PdfView, ImportView, ExportView, UtakView):
        hass.http.register_view(v())

    async def ment(call: ServiceCall, fajta: str) -> None:
        n = _naplo(hass, call)
        try:
            await n.ment(fajta, {k: v for k, v in call.data.items() if k != "auto"})
        except Hiba as h:
            raise ServiceValidationError(n.t(h.kulcs, *(n.t(str(x)) for x in h.ertek))) from h

    async def ut_indul(call: ServiceCall) -> None:
        await _naplo(hass, call).ut_indul(call.data.get("lat"), call.data.get("lon"))

    async def ut_vege(call: ServiceCall) -> None:
        await _naplo(hass, call).ut_vege(call.data.get("lat"), call.data.get("lon"))

    async def parkol(call: ServiceCall) -> None:
        await _naplo(hass, call).parkol(call.data.get("lat"), call.data.get("lon"))

    async def tankolas(call: ServiceCall) -> None:
        await ment(call, "tankolas")

    async def toltes(call: ServiceCall) -> None:
        await ment(call, "toltes")

    async def koltseg(call: ServiceCall) -> None:
        await ment(call, "koltseg")

    hass.services.async_register(DOMAIN, "ut_indul", ut_indul, vol.Schema(_HELY))
    hass.services.async_register(DOMAIN, "ut_vege", ut_vege, vol.Schema(_HELY))
    hass.services.async_register(DOMAIN, "parkol", parkol, vol.Schema(_HELY))
    hass.services.async_register(DOMAIN, "tankolas", tankolas, vol.Schema({
        **_AUTO, vol.Required("liter"): vol.Coerce(float), vol.Optional("osszeg"): vol.Coerce(float),
        vol.Optional("km"): vol.Coerce(int), vol.Optional("datum"): cv.string, vol.Optional("kut"): cv.string,
        vol.Optional("tele", default=True): cv.boolean}))
    hass.services.async_register(DOMAIN, "toltes", toltes, vol.Schema({
        **_AUTO, vol.Required("liter"): vol.Coerce(float), vol.Optional("osszeg"): vol.Coerce(float), vol.Optional("km"): vol.Coerce(int),
        vol.Optional("datum"): cv.string, vol.Optional("kut"): cv.string, vol.Optional("tele", default=True): cv.boolean}))
    hass.services.async_register(DOMAIN, "koltseg", koltseg, vol.Schema({
        **_AUTO, vol.Required("kat"): vol.In(KATEGORIAK), vol.Required("nev"): cv.string,
        vol.Required("osszeg"): vol.Coerce(float), vol.Optional("km"): vol.Coerce(int), vol.Optional("datum"): cv.string}))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: AutonaploEntry) -> bool:
    """Egy autó betöltése."""
    await _kartya_be(hass)
    naplo = Naplo(hass, entry)
    await naplo.betolt()
    entry.runtime_data = naplo
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    naplo.indit()
    entry.async_on_unload(entry.add_update_listener(_ujratolt))
    return True


async def _ujratolt(hass: HomeAssistant, entry: AutonaploEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: AutonaploEntry) -> bool:
    """Leállítás, az adat megmarad."""
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        await entry.runtime_data.leallit()
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: AutonaploEntry) -> None:
    """Az autó törlésekor a tárolt adat is törlődik."""
    await Naplo(hass, entry).torol_mindent()
    if not [e for e in hass.config_entries.async_entries(DOMAIN) if e.entry_id != entry.entry_id] and (r := _eroforrasok(hass)):
        await r.async_get_info()
        for x in [x for x in r.async_items() if x["url"].split("?")[0] == KARTYA]:
            await r.async_delete_item(x["id"])
