"""Diagnostics support for IWK (Indah Water)."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant

from .coordinator import IWKConfigEntry

TO_REDACT = {
    CONF_USERNAME,
    CONF_PASSWORD,
    "email",
    "memberid",
    "san",
    "old_san",
    "owner_name",
    "address",
    "nickname",
    "bill_no",
    "pdf",
    "pdf_url",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: IWKConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for an IWK config entry with PII and SANs redacted."""
    coordinator = entry.runtime_data
    accounts = coordinator.data or {}
    anonymized_accounts = {
        f"account_{idx}": async_redact_data(asdict(acc), TO_REDACT)
        for idx, acc in enumerate(accounts.values(), start=1)
    }
    return {
        "entry": {
            "entry_id": entry.entry_id,
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        },
        "coordinator": {
            "last_update_success": coordinator.last_update_success,
            "account_count": len(accounts),
            "accounts": anonymized_accounts,
        },
    }
