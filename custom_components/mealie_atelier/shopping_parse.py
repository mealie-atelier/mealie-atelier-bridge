"""Acceptance rule for Mealie's ingredient parser on a typed shopping add.

Mirrors the standalone app's `shopping-parse.mjs`; both are tested against one shared fixture
whose calibration cases are real answers of Mealie 3.31 to 352 typed lines (German and English
seed data). Mealie's average confidence is a poor guide on its own: it drops a remainder such as
"weich" (comment confidence 0, average 0.80) and fuzzily maps "Eis" to "Reis" at 0.97. So a parse
is taken only when every number and every word of the typed line is accounted for.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any

PARSER = "nlp"
# Lowest confidence of the parts Mealie found (food, and unit and quantity when present).
# The guards below decide correctness; this is a floor under them (calibration: no wrong
# reading at any floor, 0.7 costs two correct readings in 392).
PARSE_THRESHOLD = 0.7
# Seconds for the whole parser call, including the wait for a free request slot.
PARSE_TIMEOUT = 4
QTY_MAX = 100000
NOTE_MAX = 250
# A typed word may differ from a food or unit name by this much and still count as that name
# ("Kartofeln", "Spagetti"); shorter words must match exactly ("Eis" is not "Reis", "Hefte"
# is not "Hefe").
SIMILARITY = 0.8
SIMILAR_MIN_LENGTH = 6

_ID = re.compile(r"[A-Za-z0-9_-]{1,150}")
_FRACTIONS = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3}
# Every kind of space becomes one plain space first, identically in Python and JavaScript.
_SPACE = re.compile(
    "[ \t\n\r\f\v\x1c-\x1f\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff]+"
)
# ASCII digits and five fractions only: a line with any other number sign ("٣", "²") stays text.
_NUMBER_SIGNS = set("0123456789½¼¾⅓⅔")
_NUMBER = re.compile(r"[0-9]+ [0-9]+/[0-9]+|[0-9]+ ?[½¼¾⅓⅔]|[0-9]+(?:[.,/][0-9]+)?|[½¼¾⅓⅔]")
# Ranges, multipliers, percentages and alternatives have no single structured reading.
_AMBIGUOUS = re.compile(
    r"[0-9] ?[-–] ?[0-9]|[0-9] ?[x×*] ?[0-9]|%|(?<![^\W\d_])(?:bis|oder|to|or)(?![^\W\d_])",
    re.IGNORECASE,
)
_WORD = re.compile(r"[^\W\d_½¼¾⅓⅔]+")
_FILLERS = {"x", "ca", "je"}
# A typed plural of a name Mealie stores without one ("limes" for "lime"); names of three
# letters or more only, so "Eis" never counts as "Ei".
_PLURAL_ENDINGS = {"s", "es", "n", "en", "e", "er"}


def normalize_typed(text: str) -> str:
    """The line as it goes to the parser: one plain space, trimmed, decimal commas as points."""
    text = _SPACE.sub(" ", text).strip(" ")
    return re.sub(r"([0-9]),(?=[0-9])", r"\1.", text)


def _odd_number(text: str) -> bool:
    return any(
        unicodedata.category(char).startswith("N") and char not in _NUMBER_SIGNS for char in text
    )


def _is_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return not isinstance(value, float) or math.isfinite(value)


def _is_id(value: Any) -> bool:
    return isinstance(value, str) and _ID.fullmatch(value) is not None


def _value(token: str) -> float | None:
    token = token.strip()
    if token in _FRACTIONS:
        return _FRACTIONS[token]
    if mixed := re.fullmatch(r"([0-9]+) ?([½¼¾⅓⅔])", token):
        return int(mixed[1]) + _FRACTIONS[mixed[2]]
    if mixed := re.fullmatch(r"([0-9]+) ([0-9]+)/([0-9]+)", token):
        return int(mixed[1]) + int(mixed[2]) / int(mixed[3]) if int(mixed[3]) else None
    if "/" in token:
        top, bottom = token.split("/")
        return int(top) / int(bottom) if int(bottom) else None
    return float(token.replace(",", "."))


def _distance(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(
                min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (char_a != char_b))
            )
        previous = current
    return previous[-1]


def _names(entity: Any, keys: tuple[str, ...]) -> list[str]:
    if not isinstance(entity, dict):
        return []
    found = [
        entity[key]
        for key in keys
        if isinstance(entity.get(key), str) and _SPACE.sub(" ", entity[key]).strip(" ")
    ]
    aliases = entity.get("aliases")
    if isinstance(aliases, list):
        found += [
            alias["name"]
            for alias in aliases
            if isinstance(alias, dict)
            and isinstance(alias.get("name"), str)
            and _SPACE.sub(" ", alias["name"]).strip(" ")
        ]
    return found


def _matches(word: str, names: list[str]) -> bool:
    word = word.lower()
    for name in names:
        lowered = name.lower()
        for part in [re.sub(r"[\W_]", "", lowered), *_WORD.findall(lowered)]:
            if word == part:
                return True
            if len(part) >= 3 and word.startswith(part) and word[len(part) :] in _PLURAL_ENDINGS:
                return True
            if (
                len(word) >= SIMILAR_MIN_LENGTH
                and 1 - _distance(word, part) / max(len(word), len(part)) >= SIMILARITY
            ):
                return True
    return False


def _typed_in_full(name: str, words: list[re.Match[str]]) -> bool:
    if any(_matches(word.group(), [re.sub(r"[\W_]", "", name.lower())]) for word in words):
        return True
    parts = _WORD.findall(name)
    return bool(parts) and all(
        any(_matches(word.group(), [part]) for word in words) for part in parts
    )


def accept_parsed(typed: str, response: Any) -> dict[str, Any] | None:
    """Return the structured item when the parse accounts for the whole line, else None."""
    if not isinstance(typed, str) or not isinstance(response, dict):
        return None
    line = normalize_typed(typed)
    if _AMBIGUOUS.search(line) or _odd_number(line):
        return None
    ingredient = response.get("ingredient")
    confidence = response.get("confidence")
    if not isinstance(ingredient, dict) or not isinstance(confidence, dict):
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
    note = normalize_typed(note) if isinstance(note, str) else ""
    if _odd_number(note):
        return None

    scores = [confidence.get("food")]
    if unit is not None:
        scores.append(confidence.get("unit"))
    if quantity:
        scores.append(confidence.get("quantity"))
    if not all(_is_number(score) for score in scores) or min(scores) < PARSE_THRESHOLD:
        return None

    # Every number of the line is the quantity or sits in Mealie's note.
    outside = [match.group() for match in _NUMBER.finditer(line)]
    for number in _NUMBER.finditer(note):
        if number.group() in outside:
            outside.remove(number.group())
    if len(outside) > 1:
        return None
    if outside:
        value = _value(outside[0])
        if value is None or abs(value - quantity) > 1e-6:
            return None
    elif quantity:
        return None

    # The food Mealie chose must be typed in full: not a near miss of a shorter word ("Eis" is
    # not "Reis") and not one part of a longer name ("Kohl" is not "Rot-Kohl").
    food_names = _names(food, ("name", "pluralName"))
    words = list(_WORD.finditer(line))
    if not any(_typed_in_full(name, words) for name in food_names):
        return None

    # Every other word is the unit, in Mealie's note, or set apart (after a comma, inside
    # parentheses, before the amount), and then it joins the note. A loose word could change
    # what the food is, so the line stays text.
    names = food_names + _names(unit, ("name", "pluralName", "abbreviation", "pluralAbbreviation"))
    note_words = {word.lower() for word in _WORD.findall(note)}
    first_number = _NUMBER.search(line)
    rest = []
    for word in words:
        text = word.group()
        if text.lower() in _FILLERS or text.lower() in note_words or _matches(text, names):
            continue
        before = line[: word.start()]
        apart = (
            "," in before
            or before.count("(") > before.count(")")
            or (first_number is not None and word.end() <= first_number.start())
        )
        if not apart:
            return None
        rest.append(f"{text}." if line[word.end() : word.end() + 1] == "." else text)
    if rest:
        note = f"{note} {' '.join(rest)}".strip(" ")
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
