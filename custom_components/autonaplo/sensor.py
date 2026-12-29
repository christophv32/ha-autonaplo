"""Szenzorok."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import UnitOfLength, UnitOfTime

from .entitas import AutoEntitas


@dataclass(frozen=True, kw_only=True)
class Leiras(SensorEntityDescription):
    """Érték és attribútumok az összesítésből."""

    ertek: Callable[[dict], Any]
    attr: Callable[[dict], dict] = lambda o: {}


def _ev(o: dict) -> int:
    return sum(v[k] for h, v in o["havi"].items() if h[:4] == o["ma"][:4] for k in ("uzemanyag", "szerviz", "biztositas", "parkolas", "egyeb"))


def _elso(o: dict) -> dict:
    return next((e for e in o["emlekezteto"]), {})


SZENZOROK = (
    Leiras(key="km", icon="mdi:counter", native_unit_of_measurement=UnitOfLength.KILOMETERS, device_class=SensorDeviceClass.DISTANCE,
           state_class=SensorStateClass.TOTAL_INCREASING, suggested_display_precision=0, ertek=lambda o: o["km"],
           attr=lambda o: {"rogzitve": o["km_datum"], "becsult_most": o["becsult_km"]}),
    Leiras(key="fogyasztas", icon="mdi:gas-station", native_unit_of_measurement="l/100 km", state_class=SensorStateClass.MEASUREMENT, ertek=lambda o: o["atlag"]),
    Leiras(key="ft_km", icon="mdi:cash", state_class=SensorStateClass.MEASUREMENT, ertek=lambda o: o["km_ar"]),
    Leiras(key="idei_koltseg", icon="mdi:wallet", ertek=_ev),
    Leiras(key="kovetkezo", icon="mdi:bell-ring", ertek=lambda o: _elso(o).get("nev"),
           attr=lambda o: {k: _elso(o).get(k) for k in ("nap", "hatra_km", "allapot")}),
    Leiras(key="kovetkezo_nap", icon="mdi:calendar-clock", native_unit_of_measurement=UnitOfTime.DAYS,
           ertek=lambda o: min((e["nap"] for e in o["emlekezteto"] if e["nap"] is not None), default=None)),
)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(AutoSzenzor(entry.runtime_data, d) for d in SZENZOROK)


class AutoSzenzor(AutoEntitas, SensorEntity):
    """Egy összesített érték."""

    entity_description: Leiras

    def __init__(self, naplo, d: Leiras) -> None:
        super().__init__(naplo, d.key)
        self.entity_description = d
        t = naplo.t
        if d.key == "fogyasztas" and naplo.adat["auto"].get("hajtas") == "elektromos":
            self._attr_native_unit_of_measurement = "kWh/100 km"
        elif d.key == "ft_km":
            self._attr_native_unit_of_measurement = f"{t.jel}/km"
        elif d.key == "idei_koltseg":
            self._attr_native_unit_of_measurement, self._attr_suggested_display_precision = t.jel, t.tized

    @property
    def native_value(self):
        return self.entity_description.ertek(self.naplo.osszes())

    @property
    def extra_state_attributes(self):
        return self.entity_description.attr(self.naplo.osszes())
