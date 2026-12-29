"""A teszteszközök neve a Home Assistant 2026.12-től más."""
try:
    from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed, async_mock_service
except ImportError:
    from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed, async_mock_service

__all__ = ["MockConfigEntry", "async_fire_time_changed", "async_mock_service"]
