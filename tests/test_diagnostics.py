"""Tests for Cari Pasar Malam diagnostics."""
from __future__ import annotations

from homeassistant.components.diagnostics import REDACTED
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.caripasarmalam.const import API_MARKETS, DOMAIN
from custom_components.caripasarmalam.diagnostics import (
    async_get_config_entry_diagnostics,
)

HOME = {
    "latitude": 2.9930,
    "longitude": 101.7890,
    "radius": 100,
    "friendly_name": "Home",
}


async def test_diagnostics_anonymizes_and_redacts(
    hass: HomeAssistant, aioclient_mock, markets_payload
) -> None:
    """Test diagnostics anonymizes person keys and redacts coordinates."""
    aioclient_mock.get(API_MARKETS, json=markets_payload)
    hass.states.async_set("zone.home", "0", HOME)
    hass.states.async_set(
        "person.zubir",
        "home",
        {"latitude": 2.9930, "longitude": 101.7890, "friendly_name": "Zubir"},
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id=DOMAIN,
        options={"radius": 10, "max_markets": 20},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diag = await async_get_config_entry_diagnostics(hass, entry)

    assert diag["last_update_success"] is True
    assert diag["markets_usable"] > 0
    assert "home" in diag["locations"]
    assert "person.zubir" not in diag["locations"]
    assert any(k.startswith("person_") for k in diag["locations"])

    serialized = str(diag)
    assert "2.993" not in serialized
    assert "101.789" not in serialized
    assert REDACTED in serialized
