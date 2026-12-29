"""Websocket a kártyának."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api as ws
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, JEL
from .naplo import Naplo
from .nyelv import Hiba


def _keres(hass: HomeAssistant, azon: str) -> Naplo:
    for e in hass.config_entries.async_loaded_entries(DOMAIN):
        if e.entry_id == azon:
            return e.runtime_data
    raise HomeAssistantError("Ez az autó nem található.")


@callback
@ws.websocket_command({vol.Required("type"): "autonaplo/autok"})
def _autok(hass: HomeAssistant, conn: ws.ActiveConnection, msg: dict[str, Any]) -> None:
    conn.send_result(msg["id"], [{"id": e.entry_id, "nev": e.title} for e in hass.config_entries.async_loaded_entries(DOMAIN)])


@callback
@ws.websocket_command({vol.Required("type"): "autonaplo/figyel", vol.Required("auto"): str})
def _figyel(hass: HomeAssistant, conn: ws.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        n = _keres(hass, msg["auto"])
    except HomeAssistantError as h:
        conn.send_error(msg["id"], "nincs", str(h))
        return

    @callback
    def kuld() -> None:
        conn.send_message(ws.event_message(msg["id"], n.osszes()))

    conn.subscriptions[msg["id"]] = async_dispatcher_connect(hass, JEL.format(msg["auto"]), kuld)
    conn.send_result(msg["id"])
    kuld()


@ws.websocket_command({
    vol.Required("type"): "autonaplo/tesz", vol.Required("auto"): str,
    vol.Required("mit"): vol.In(["ment", "torol", "elvegez", "gumicsere", "parkol", "parkolo_ido", "parkolo_fizet", "ut_indul", "ut_vege"]),
    vol.Optional("fajta", default=""): str, vol.Optional("azon", default=""): str, vol.Optional("adat", default=dict): dict})
@ws.async_response
async def _tesz(hass: HomeAssistant, conn: ws.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        n, ki = _keres(hass, msg["auto"]), None
        if msg["mit"] == "ment":
            ki = await n.ment(msg["fajta"], msg["adat"])
        elif msg["mit"] == "torol":
            await n.torol(msg["fajta"], msg["azon"])
        elif msg["mit"] == "elvegez":
            await n.elvegez(msg["azon"], msg["adat"])
        elif msg["mit"] == "gumicsere":
            await n.gumicsere(msg["azon"], msg["adat"])
        elif msg["mit"] == "parkolo_fizet":
            await n.parkolo_fizet(msg["adat"])
        elif msg["mit"] == "parkolo_ido":
            p = msg["adat"].get("perc")
            await n.parkolo_ido(min(1440, max(1, int(p))) if isinstance(p, (int, float)) and p else None)
        else:
            hely = {k: float(msg["adat"][k]) for k in ("lat", "lon") if isinstance(msg["adat"].get(k), (int, float))}
            await getattr(n, msg["mit"])(**hely)
        conn.send_result(msg["id"], ki)
    except Hiba as h:
        conn.send_error(msg["id"], "hiba", n.t(h.kulcs, *(n.t(str(x)) for x in h.ertek)))
    except HomeAssistantError as h:
        conn.send_error(msg["id"], "hiba", str(h))


@callback
@ws.websocket_command({vol.Required("type"): "autonaplo/ut", vol.Required("auto"): str, vol.Required("azon"): str})
def _ut(hass: HomeAssistant, conn: ws.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        conn.send_result(msg["id"], [p[1:] for p in _keres(hass, msg["auto"]).pontok.get(msg["azon"], [])])
    except HomeAssistantError as h:
        conn.send_error(msg["id"], "nincs", str(h))


@callback
def regisztral(hass: HomeAssistant) -> None:
    """Parancsok felvétele."""
    for p in (_autok, _figyel, _tesz, _ut):
        ws.async_register_command(hass, p)
