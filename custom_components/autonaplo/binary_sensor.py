"""Úton van-e."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .entitas import AutoEntitas


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([Uton(entry.runtime_data, "uton")])


class Uton(AutoEntitas, BinarySensorEntity):
    """Fut-e az útrögzítés."""

    _attr_device_class = BinarySensorDeviceClass.MOVING

    @property
    def is_on(self) -> bool:
        return self.naplo.ut is not None
