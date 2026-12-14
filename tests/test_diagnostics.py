"""Tests for IWK diagnostics redaction."""

from __future__ import annotations

import json

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.iwk.const import DOMAIN
from custom_components.iwk.diagnostics import async_get_config_entry_diagnostics

from .conftest import TEST_SAN


async def test_diagnostics_redacts_pii_and_san(hass, mock_client) -> None:
    """Verify diagnostics export redacts credentials, SANs, owner name, and address."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="12345",
        data={CONF_USERNAME: "secret_user", CONF_PASSWORD: "super_secret_pw"},
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    diag = await async_get_config_entry_diagnostics(hass, entry)
    serialized = json.dumps(diag, default=str)

    assert "secret_user" not in serialized
    assert "super_secret_pw" not in serialized
    assert TEST_SAN not in serialized
    assert "ZUBIR JAMAL" not in serialized
    assert "NO 1 JALAN CONTOH" not in serialized
    assert "10000000001" not in serialized
    assert diag["coordinator"]["account_count"] == 1
    assert list(diag["coordinator"]["accounts"]) == ["account_1"]
