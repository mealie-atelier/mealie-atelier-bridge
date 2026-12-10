"""Durable idempotency and optimistic conflict checks for offline shopping edits.

Mirrors the standalone app's `offline-ledger.mjs`. A started non-idempotent add is never blindly
replayed after a crash: the `sending` state is persisted before Mealie is touched.
"""

from __future__ import annotations

import asyncio
import copy
import logging
import math
import re
import time
from typing import Any

import probatio
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .api import (
    MealieClient,
    MealieError,
    apply_shopping_changes,
    shopping_rename_applied,
)
from .const import (
    OFFLINE_PRUNE_DAYS,
    OFFLINE_RECORD_LIMIT,
    OFFLINE_STORE_KEY,
    OFFLINE_STORE_VERSION,
)
from .errors import AtelierError
from .recipe_editing import _run

_LOGGER = logging.getLogger(__name__)

_UUID = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", re.IGNORECASE
)
_ID = re.compile(r"^[a-zA-Z0-9_-]{1,150}$")
_STATES = frozenset({"checking", "sending", "completed", "conflict", "uncertain"})
_MAX_AGE_SECONDS = OFFLINE_PRUNE_DAYS * 86400


# Actions that read Mealie before any write and can be repeated safely, so a lost answer or a
# crash never needs a blind-replay guard. Only an add must never be sent twice.
_RECHECKABLE = frozenset(
    {"shopping_toggle", "shopping_update", "shopping_delete", "shopping_clear_checked"}
)
_ACTIONS = _RECHECKABLE | {"shopping_add"}


def _invalid(message: str) -> AtelierError:
    return AtelierError("invalid_request", message)


def _is_id(value: Any) -> bool:
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def _is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and 0 <= value <= 100000
    )


def _clean_update(payload: dict[str, Any]) -> dict[str, Any]:
    """An update names its item, the new name, note and/or quantity. The value the user saw for each is optional: without it the edit wins."""
    if not _is_id(payload.get("item_id")):
        raise _invalid("Update needs an item ID")
    clean: dict[str, Any] = {"item_id": payload["item_id"]}
    if "name" in payload:
        name = payload["name"]
        expected = payload.get("expected_name")
        if (
            "note" in payload
            or not isinstance(name, str)
            or not 0 < len(name.strip()) <= 250
            or not (expected is None or isinstance(expected, str))
        ):
            raise _invalid("A rename needs a name, no note, and a text as the original name")
        clean["name"] = name.strip()
        if "expected_name" in payload:
            clean["expected_name"] = expected
        # The quantity the user saw tells a leading number of the name from a free text number.
        shown = payload.get("expected_quantity")
        if "quantity" not in payload and "expected_quantity" in payload:
            if not _is_number(shown):
                raise _invalid("A quantity change needs a number from 0 to 100000")
            clean["expected_quantity"] = shown
    if "note" in payload:
        note = payload["note"]
        expected = payload.get("expected_note")
        if (
            not isinstance(note, str)
            or len(note.strip()) > 250
            or not (expected is None or isinstance(expected, str))
        ):
            raise _invalid("A note change needs a text of at most 250 characters")
        clean["note"] = note.strip()
        if "expected_note" in payload:
            clean["expected_note"] = expected
    if "quantity" in payload:
        quantity = payload["quantity"]
        expected = payload.get("expected_quantity")
        if not _is_number(quantity) or not (expected is None or _is_number(expected)):
            raise _invalid("A quantity change needs a number from 0 to 100000")
        clean["quantity"] = quantity
        if "expected_quantity" in payload:
            clean["expected_quantity"] = expected
    if len(clean) == 1:
        raise _invalid("Update needs a name, a note or a quantity")
    return clean


def validate_operation(operation: Any) -> dict[str, Any]:
    """Return the canonical operation or raise `invalid_request` (contract H.1)."""
    if (
        not isinstance(operation, dict)
        or not isinstance(operation.get("id"), str)
        or not _UUID.fullmatch(operation["id"])
    ):
        raise _invalid("Invalid offline operation ID")
    action = operation.get("action")
    if action not in _ACTIONS:
        raise _invalid("Unsupported offline operation")
    payload = operation.get("payload")
    if not isinstance(payload, dict):
        raise _invalid("Invalid operation payload")
    if action == "shopping_toggle":
        if (
            not _is_id(payload.get("item_id"))
            or not isinstance(payload.get("checked"), bool)
            or not isinstance(payload.get("expected_checked"), bool)
        ):
            raise _invalid("Toggle needs item ID, desired and original state")
        clean = {key: payload[key] for key in ("item_id", "checked", "expected_checked")}
    elif action == "shopping_delete":
        if not _is_id(payload.get("item_id")):
            raise _invalid("Delete needs an item ID")
        clean = {"item_id": payload["item_id"]}
    elif action == "shopping_clear_checked":
        if not _is_id(payload.get("list_id")):
            raise _invalid("Clearing ticked items needs a list ID")
        ids = payload.get("expected_ids")
        if not isinstance(ids, list) or not 0 < len(ids) <= 1000 or not all(map(_is_id, ids)):
            raise _invalid("Clearing ticked items needs the IDs of the items the user saw")
        clean = {"list_id": payload["list_id"], "expected_ids": list(dict.fromkeys(ids))}
    elif action == "shopping_update":
        clean = _clean_update(payload)
    else:
        note = payload.get("note")
        if (
            not _is_id(payload.get("list_id"))
            or not isinstance(note, str)
            or not 0 < len(note.strip()) <= 250
        ):
            raise _invalid("Add needs an existing list and note")
        # Queued adds never parse: `parse` is dropped here, the text goes out as typed.
        clean = {"list_id": payload["list_id"], "note": note}
    return {"id": operation["id"], "action": action, "payload": copy.deepcopy(clean)}


def _valid(data: Any) -> bool:
    return isinstance(data, dict) and all(
        isinstance(key, str)
        and isinstance(record, dict)
        and record.get("state") in _STATES
        and isinstance(record.get("operation"), dict)
        and isinstance(record.get("updated_at"), (int, float))
        for key, record in data.items()
    )


# A toggle, update, delete or clear re-reads Mealie first, so forgetting it is safe. An add that may have
# reached Mealie (`sending`, `uncertain`) is never forgotten: that would allow a blind duplicate.
_PRUNABLE = ("completed", "checking", "conflict")


def _cap_prunable(record: dict[str, Any]) -> bool:
    if record["state"] == "completed":
        return record["operation"].get("action") != "shopping_add"
    return record["state"] in _PRUNABLE


def prune(data: dict[str, dict[str, Any]], now: float, keep: str | None = None) -> None:
    """Drop prunable records older than 30 days, then the oldest ones over the cap.

    `keep` is the operation being processed: its record must survive, or a lost answer could
    let the same add reach Mealie twice.
    """
    for key, record in list(data.items()):
        if key == keep:
            continue
        if record["state"] in _PRUNABLE and record["updated_at"] < now - _MAX_AGE_SECONDS:
            del data[key]
    overflow = len(data) - OFFLINE_RECORD_LIMIT
    if overflow > 0:
        # Completed toggles go first, then the oldest re-checkable toggles. A completed add only
        # expires by age: its answer may have been lost, and a replay must still find it.
        prunable = sorted(
            (key for key, record in data.items() if key != keep and _cap_prunable(record)),
            key=lambda key: (data[key]["state"] != "completed", data[key]["updated_at"]),
        )
        for key in prunable[:overflow]:
            del data[key]


class OfflineLedger:
    """Per-entry ledger; one lock serialises every operation of the entry."""

    def __init__(self, hass: HomeAssistant, entry_id: str, client: MealieClient) -> None:
        self._client = client
        self._store: Store[dict[str, Any]] = Store(
            hass, OFFLINE_STORE_VERSION, OFFLINE_STORE_KEY.format(entry_id)
        )
        self._lock = asyncio.Lock()
        self.data: dict[str, dict[str, Any]] = {}

    @classmethod
    async def async_load(
        cls, hass: HomeAssistant, entry_id: str, client: MealieClient
    ) -> OfflineLedger:
        """Load the ledger; a damaged file starts empty and never fails setup."""
        ledger = cls(hass, entry_id, client)
        try:
            loaded = await ledger._store.async_load()
        except Exception:  # noqa: BLE001
            loaded = False
        if loaded is None:
            ledger.data = {}
        elif loaded is not False and _valid(loaded):
            ledger.data = loaded
        else:
            _LOGGER.warning("Offline ledger storage is unreadable; starting empty")
            ledger.data = {}
        return ledger

    async def async_remove(self) -> None:
        await self._store.async_remove()

    async def _save(self) -> None:
        await self._store.async_save(self.data)

    async def process(self, operation: Any) -> dict[str, Any]:
        """Validate and apply one operation exactly once."""
        safe = validate_operation(operation)
        async with self._lock:
            return await self._process_locked(safe)

    async def _process_locked(self, op: dict[str, Any]) -> dict[str, Any]:
        data = self.data
        prune(data, time.time())
        record = data.get(op["id"])
        if record is not None and record["operation"] != op:
            raise AtelierError(
                "offline_op_reused", "That operation ID was already used with different content"
            )
        if record is not None and record["state"] == "completed":
            return {**record["result"], "replayed": True}
        if record is not None and record["state"] == "conflict":
            raise AtelierError(
                "offline_conflict",
                record.get("message") or "A newer edit exists. Resolve it on this device",
            )
        if record is not None and record["state"] == "uncertain" and op["action"] == "shopping_add":
            raise _add_uncertain()
        if record is None:
            record = data[op["id"]] = {
                "operation": op,
                "state": "checking",
                "updated_at": time.time(),
            }
            prune(data, time.time(), keep=op["id"])
            await self._save()

        async def set_state(state: str, **fields: Any) -> None:
            record.update(state=state, updated_at=time.time(), **fields)
            await self._save()

        payload = op["payload"]
        action = op["action"]
        current: dict[str, Any] | None = None
        if action == "shopping_toggle":
            try:
                current = await self._client.shopping_item(payload["item_id"])
            except MealieError as err:
                # Not sticky: a replay must report the same code again. A 404 is a conflict the
                # user resolves, never a retry that holds every later edit of the queue.
                await set_state("checking")
                if err.status == 404:
                    raise AtelierError(
                        "shopping_item_not_found", "This item no longer exists in Mealie"
                    ) from err
                raise
            except Exception:
                await set_state("checking")
                raise
            if not isinstance(current.get("checked"), bool):
                raise AtelierError("mealie_error", "Mealie returned an invalid shopping item")
            if current["checked"] == payload["checked"]:
                result = {"ok": True, "already_applied": True, "item": current}
                await set_state("completed", result=result)
                return result
            if current["checked"] != payload["expected_checked"]:
                message = "This item was changed on another device. Review both values"
                await set_state("conflict", message=message)
                raise AtelierError("offline_conflict", message)
        elif action == "shopping_update":
            try:
                current = await self._client.shopping_item(payload["item_id"])
            except MealieError as err:
                if err.status == 404:
                    # Not sticky: a replay must report the same code again.
                    await set_state("checking")
                    raise AtelierError(
                        "shopping_item_not_found", "This item no longer exists in Mealie"
                    ) from err
                await set_state("checking")
                raise
            except Exception:
                await set_state("checking")
                raise
            changes = _update_changes(payload)
            if all(_applied(key, current, value) for key, value in changes.items()):
                result = {"ok": True, "already_applied": True, "item": current}
                await set_state("completed", result=result)
                return result
            for key in changes:
                # The cards may omit the value they saw. Then the edit simply wins.
                if f"expected_{key}" in payload and not _same(
                    key,
                    _seen(
                        key,
                        current,
                        payload[f"expected_{key}"],
                        payload.get("expected_quantity"),
                    ),
                    payload[f"expected_{key}"],
                ):
                    message = "This item was changed on another device. Review both values"
                    await set_state("conflict", message=message)
                    raise AtelierError("offline_conflict", message)
            try:
                apply_shopping_changes(current, changes)
            except ValueError as err:
                await set_state("checking")
                raise _invalid(str(err)) from err
        elif action == "shopping_clear_checked":
            try:
                items = await self._client.shopping_items(payload["list_id"])
            except Exception:
                await set_state("checking")
                raise
            ticked = {i["id"] for i in items if i.get("checked") is True and "id" in i}
            existing = {i.get("id") for i in items}
            expected = set(payload["expected_ids"])
            # Items the user saw ticked that were deleted meanwhile are fine. Any other
            # difference means another device ticked or unticked something the user never saw.
            if ticked != {i for i in expected if i in existing}:
                message = "The ticked items changed on another device. Review the list"
                await set_state("conflict", message=message)
                raise AtelierError("offline_conflict", message)
        elif record["state"] in ("uncertain", "sending") and action not in _RECHECKABLE:
            raise _add_uncertain()

        # Persist the sending marker BEFORE touching Mealie, so a crash cannot cause a blind replay.
        await set_state("sending")
        try:
            if action == "shopping_toggle":
                # Write exactly the item that was just compared, not a fresh read.
                mealie_result = await self._client.set_shopping_item_checked(
                    payload["item_id"], payload["checked"], current
                )
            elif action == "shopping_update":
                changes = _update_changes(payload)
                mealie_result = await self._client.update_shopping_item(
                    payload["item_id"], changes, current
                )
            elif action == "shopping_delete":
                mealie_result = await self._client.mutate(action, payload)
                if isinstance(mealie_result, dict) and mealie_result.get("already_applied"):
                    # Already gone: the wish of the user is fulfilled.
                    result = {"ok": True, "already_applied": True}
                    await set_state("completed", result=result)
                    return result
            else:
                mealie_result = await self._client.mutate(action, payload)
        except Exception as exc:
            await set_state(
                "checking" if action in _RECHECKABLE else "uncertain",
                message=str(exc)[:200],
            )
            raise
        response = {"ok": True, "result": mealie_result}
        await set_state("completed", result=response)
        return response


def _update_changes(payload: dict[str, Any]) -> dict[str, Any]:
    return {key: payload[key] for key in ("name", "note", "quantity") if key in payload}


def _rebuilt_labels(item: dict[str, Any]) -> list[str]:
    """The label Mealie shows once it rebuilds the display: quantity, unit, name and note."""
    food = item.get("food") if isinstance(item.get("food"), dict) else None
    unit = item.get("unit") if isinstance(item.get("unit"), dict) else {}
    unit_name = str(unit.get("name") or unit.get("abbreviation") or "").strip()
    name = str((food or {}).get("name") or "") if food else str(item.get("note") or "")
    note = str(item.get("note") or "") if food else ""
    quantity = item.get("quantity")
    amount = (
        quantity
        if isinstance(quantity, (int, float)) and not isinstance(quantity, bool) and quantity > 0
        else None
    )
    labels = []
    for shown in (amount, amount if amount != 1 or unit_name else None):
        number = "" if shown is None else f"{shown:g}"
        parts = [number, unit_name, name.strip(), note.strip()]
        labels.append(" ".join(part for part in parts if part))
    return labels


def _bare_label(item: dict[str, Any]) -> str:
    """The text of an item without quantity and unit: food name plus note, or the note alone."""
    food = item.get("food") if isinstance(item.get("food"), dict) else None
    note = str(item.get("note") or "").strip()
    name = str(food.get("name") or "").strip() if food else ""
    return " ".join(part for part in (name, note) if part)


def _without_amount(text: str, item: dict[str, Any], shown: Any = None) -> str:
    """Drop the leading quantity and unit of the item from a label the user saw.

    Only an item with a quantity above zero shows an amount. A number in a free text item with
    quantity 0 ("2 Milch" stored as the note) belongs to the name and stays. When the quantity the
    user saw is known, only that number counts as an amount, so "10 Eier" stays whole after another
    device renamed the item to "Eier" and set the quantity to 2.
    """
    quantity = item.get("quantity") if shown is None else shown
    has_amount = isinstance(quantity, (int, float)) and not isinstance(quantity, bool)
    if not has_amount or quantity <= 0:
        return text
    found = re.match(r"^\s*(\d+(?:[.,]\d+)?)\s+", text)
    if not found:
        return text
    if shown is not None and float(found.group(1).replace(",", ".")) != float(shown):
        return text
    stripped = text[found.end() :]
    unit = item.get("unit") if isinstance(item.get("unit"), dict) else {}
    for unit_name in (unit.get("name"), unit.get("abbreviation")):
        prefix = str(unit_name or "").strip()
        if prefix and stripped.lower().startswith(prefix.lower() + " "):
            return stripped[len(prefix) :].strip()
    return stripped.strip()


def _seen(key: str, item: dict[str, Any], wanted: Any = None, shown: Any = None) -> Any:
    """The value of an item as the user saw it for one changed field.

    The cards derive the label of an edited item themselves, so a name matches when it equals the
    display text, the label Mealie rebuilds, or the food name and note without a quantity and unit.
    The note alone of an item with a food never matches: another device may have changed the food.
    A name or note changed by another device never matches, only a quantity edit does.
    """
    if key != "name":
        return item.get(key)
    bare = _bare_label(item)
    candidates = [
        item.get("display") or bare,
        item.get("display") or "",
        bare,
        *_rebuilt_labels(item),
    ]
    if isinstance(wanted, str) and _same(
        "name", _without_amount(wanted.strip(), item, shown), bare
    ):
        return wanted
    for value in candidates:
        if isinstance(value, str) and _same("name", value, wanted):
            return value
    return candidates[0]


def _applied(key: str, item: dict[str, Any], wanted: Any) -> bool:
    if key == "name":
        return shopping_rename_applied(item, wanted)
    return _same(key, item.get(key), wanted)


def _same(key: str, current: Any, wanted: Any) -> bool:
    """Compare a name, note or quantity; an empty note equals none, a missing quantity zero."""
    if key in ("note", "name"):
        return (current or "").strip() == (wanted or "").strip()
    return (current or 0) == (wanted or 0)


def _add_uncertain() -> AtelierError:
    return AtelierError(
        "offline_add_uncertain",
        "An earlier add may have reached Mealie. Check the list to avoid a duplicate",
    )


def async_register_commands(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_offline_replay)


@websocket_api.websocket_command(
    {
        probatio.Required("type"): "mealie_atelier/offline_replay",
        probatio.Optional("entry_id"): str,
        probatio.Required("operation"): dict,
    }
)
@websocket_api.async_response
async def ws_offline_replay(hass, connection, msg):
    async def run(entry) -> dict[str, Any]:
        result = await entry.runtime_data.offline.process(msg["operation"])
        if msg["operation"]["action"] == "shopping_add" and "replayed" not in result:
            # Same hook as `mutate`: a confirmed add may feed a shopping sync rule.
            try:
                entry.runtime_data.sync.notify_source_changed(
                    msg["operation"]["payload"]["list_id"], origin="after_atelier_add"
                )
            except Exception:
                _LOGGER.exception("Shopping sync could not be notified")
        return result

    await _run(hass, connection, msg, "write", run)
