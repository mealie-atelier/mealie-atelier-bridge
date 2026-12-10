"""Acceptance rule for Mealie's ingredient parser on a typed shopping add.

Mirrors the standalone app's `shopping-parse.mjs`; both are tested against one shared fixture.
"""

from __future__ import annotations

import math
import re
from typing import Any

PARSER = "nlp"
# Same minimum as Home Assistant core's Mealie integration (MINIMUM_PARSER_CONFIDENCE).
PARSE_THRESHOLD = 0.98
# Seconds for the whole parser call, including the wait for a free request slot.
PARSE_TIMEOUT = 4
QTY_MAX = 100000
NOTE_MAX = 250

_ID = re.compile(r"[A-Za-z0-9_-]{1,150}")


def _is_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return not isinstance(value, float) or math.isfinite(value)


def _is_id(value: Any) -> bool:
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def accept_parsed(response: Any) -> dict[str, Any] | None:
    """Return the structured item for a confident, fully matched parse, else None."""
    if not isinstance(response, dict):
        return None
    confidence = response.get("confidence")
    average = confidence.get("average") if isinstance(confidence, dict) else None
    if not _is_number(average) or average < PARSE_THRESHOLD:
        return None
    ingredient = response.get("ingredient")
    if not isinstance(ingredient, dict):
        return None
    food = ingredient.get("food")
    if not isinstance(food, dict) or not _is_id(food.get("id")):
        return None
    unit = ingredient.get("unit")
    if unit is not None and (not isinstance(unit, dict) or not _is_id(unit.get("id"))):
        return None
    quantity = ingredient.get("quantity")
    if quantity is None:
        quantity = 0
    if not _is_number(quantity) or quantity < 0 or quantity > QTY_MAX:
        return None
    note = ingredient.get("note")
    note = note.strip() if isinstance(note, str) else ""
    if len(note) > NOTE_MAX:
        return None
    label = food.get("labelId")
    return {
        "foodId": food["id"],
        "unitId": unit["id"] if unit is not None else None,
        "quantity": quantity,
        "note": note,
        "labelId": label if _is_id(label) else None,
    }
