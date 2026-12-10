"""Typed shopping adds go through Mealie's nlp parser only when it is sure (issue cards #7)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest

from custom_components.mealie_atelier import api as api_module
from custom_components.mealie_atelier.api import MealieClient, MealieError
from custom_components.mealie_atelier.shopping_parse import (
    PARSE_THRESHOLD,
    PARSE_TIMEOUT,
    PARSER,
    accept_parsed,
    normalize_typed,
)

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "parser_cases.json").read_text())
CASES = {case["name"]: case for case in FIXTURE["cases"]}
CALIBRATION = FIXTURE["calibration"]
ITEMS = "/api/households/shopping/items"
PARSE = "/api/parser/ingredient"


def test_fixture_constants_match_the_code() -> None:
    assert FIXTURE["floor"] == PARSE_THRESHOLD
    assert FIXTURE["parser"] == PARSER


@pytest.mark.parametrize("name", list(CASES))
def test_accept_parsed_matches_every_fixture_case(name: str) -> None:
    case = CASES[name]
    assert accept_parsed(case["input"], case["response"]) == case["expected"]


@pytest.mark.parametrize(
    "case", CALIBRATION, ids=[f"{case['locale']}:{case['input']}" for case in CALIBRATION]
)
def test_accept_parsed_matches_every_real_mealie_answer(case: dict[str, Any]) -> None:
    assert accept_parsed(case["input"], case["response"]) == case["expected"]


def test_calibration_keeps_both_outcomes_and_the_known_traps() -> None:
    """The real answers must keep testing both ways, and the traps that shaped the rule."""
    by_input = {(case["locale"], case["input"]): case["expected"] for case in CALIBRATION}
    assert sum(1 for case in CALIBRATION if case["expected"]) >= 150
    assert sum(1 for case in CALIBRATION if not case["expected"]) >= 100
    # Mealie maps these to a real food with high confidence; each reading would be wrong.
    for trap in ("Eis", "Hefte", "2-3 Zwiebeln", "Milch 3,5%", "3 x 250 g Butter", "2 bis 3 Äpfel"):
        assert by_input[("de", trap)] is None, trap
    # Mealie drops the remainder; the rule keeps it in the note.
    assert by_input[("de", "100 g Butter, weich")]["note"] == "weich"
    assert by_input[("de", "1,5 kg Kartoffeln")]["quantity"] == 1.5
    assert by_input[("en", "1 1/2 lb ground beef")]["quantity"] == 1.5
    assert by_input[("en", "approx. 2 bananas")]["note"] == "approx."


@pytest.mark.parametrize(
    ("typed", "sent"),
    [
        ("1,5 kg Kartoffeln", "1.5 kg Kartoffeln"),
        ("  Milch  ", "Milch"),
        ("Milch, 1,5%", "Milch, 1.5%"),
    ],
)
def test_normalize_typed_turns_decimal_commas_into_points(typed: str, sent: str) -> None:
    assert normalize_typed(typed) == sent


class Rig:
    """A client whose `request` is scripted: parser answer and item POST answers."""

    def __init__(self, parser: Any = None, items: list[Any] | None = None) -> None:
        self.parser = parser
        self.items = list(items if items is not None else [{"createdItems": [{"id": "new"}]}])
        self.calls: list[tuple[str, str, Any, Any]] = []
        self.client = MealieClient(MagicMock(), "http://mealie.test", "token")
        self.client.request = self.request  # type: ignore[method-assign]

    async def request(self, method, path, *, params=None, data=None, timeout=None):
        self.calls.append((method, path, data, timeout))
        if path == PARSE:
            if isinstance(self.parser, BaseException):
                raise self.parser
            if callable(self.parser):
                return await self.parser()
            return self.parser
        answer = self.items.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer

    def parser_calls(self) -> list[tuple]:
        return [call for call in self.calls if call[1] == PARSE]

    def item_posts(self) -> list[dict]:
        return [call[2] for call in self.calls if call[1] == ITEMS]

    async def add(self, note: str, **extra: Any) -> Any:
        return await self.client.mutate(
            "shopping_add", {"list_id": "list-1", "note": note, **extra}
        )


def text_post(note: str) -> dict:
    return {"shoppingListId": "list-1", "note": note, "quantity": 0, "checked": False}


async def test_accepted_parse_posts_a_structured_item() -> None:
    case = CASES["food and unit known"]
    rig = Rig(case["response"])
    result = await rig.add("2 EL sugar", parse=True)
    assert len(rig.parser_calls()) == 1
    assert rig.parser_calls()[0][2] == {"parser": "nlp", "ingredient": "2 EL sugar"}
    expected = case["expected"]
    assert rig.item_posts() == [
        {
            "shoppingListId": "list-1",
            "foodId": expected["foodId"],
            "unitId": expected["unitId"],
            "quantity": 2,
            "note": "",
            "checked": False,
        }
    ]
    assert result["parsed"] is True


async def test_the_parser_gets_decimal_points() -> None:
    rig = Rig(None)
    await rig.add("1,5 kg Kartoffeln", parse=True)
    assert rig.parser_calls()[0][2] == {"parser": "nlp", "ingredient": "1.5 kg Kartoffeln"}


async def test_remainder_is_posted_as_the_note() -> None:
    rig = Rig(CASES["remainder stays as note"]["response"])
    await rig.add("2 EL sugar, sifted", parse=True)
    assert rig.item_posts()[0]["note"] == "sifted"


async def test_no_unit_posts_no_unit_id() -> None:
    rig = Rig(CASES["no unit is fine"]["response"])
    await rig.add("3 limes", parse=True)
    assert "unitId" not in rig.item_posts()[0]
    assert rig.item_posts()[0]["quantity"] == 3


async def test_food_label_is_carried() -> None:
    case = CASES["food label is carried"]
    rig = Rig(case["response"])
    await rig.add("400 Tomaten", parse=True)
    assert rig.item_posts()[0]["labelId"] == case["expected"]["labelId"]


@pytest.mark.parametrize(
    ("name", "typed"),
    [
        ("one part below the floor", "1 Prise salt"),
        ("unit recognised but not in Mealie", "250 g penne"),
        ("food recognised but not in Mealie", "3 Bananen"),
    ],
)
async def test_unaccepted_parse_posts_the_typed_text(name: str, typed: str) -> None:
    rig = Rig(CASES[name]["response"])
    result = await rig.add(typed, parse=True)
    assert rig.item_posts() == [text_post(typed)]
    assert result["parsed"] is False


async def test_parser_http_error_falls_back_to_text() -> None:
    rig = Rig(MealieError("boom", status=500))
    result = await rig.add("2 EL sugar", parse=True)
    assert rig.item_posts() == [text_post("2 EL sugar")]
    assert result["parsed"] is False


async def test_parser_timeout_falls_back_to_text_and_is_bounded() -> None:
    rig = Rig(TimeoutError())
    await rig.add("2 EL sugar", parse=True)
    assert rig.item_posts() == [text_post("2 EL sugar")]
    assert rig.parser_calls()[0][3].total == PARSE_TIMEOUT


async def test_a_parser_that_never_answers_is_cut_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(api_module, "PARSE_TIMEOUT", 0.05)

    async def hang() -> None:
        await asyncio.sleep(30)

    rig = Rig(hang)
    await rig.add("2 EL sugar", parse=True)
    assert rig.item_posts() == [text_post("2 EL sugar")]


@pytest.mark.parametrize(
    "answer", ["<html>oops</html>", [CASES["food and unit known"]["response"]]]
)
async def test_parser_answer_that_is_not_an_object_falls_back_to_text(answer: Any) -> None:
    rig = Rig(answer)
    await rig.add("2 EL sugar", parse=True)
    assert rig.item_posts() == [text_post("2 EL sugar")]


async def test_parser_json_error_falls_back_to_text() -> None:
    rig = Rig(ValueError("bad json"))
    await rig.add("2 EL sugar", parse=True)
    assert rig.item_posts() == [text_post("2 EL sugar")]


async def test_rejected_structured_post_is_followed_by_the_text_add() -> None:
    rig = Rig(
        CASES["food and unit known"]["response"],
        items=[MealieError("bad", status=422), {"createdItems": [{"id": "new"}]}],
    )
    result = await rig.add("2 EL sugar", parse=True)
    posts = rig.item_posts()
    assert len(posts) == 2
    assert "foodId" in posts[0]
    assert posts[1] == text_post("2 EL sugar")
    assert result["parsed"] is False


async def test_server_error_on_the_structured_post_never_sends_a_second_post() -> None:
    rig = Rig(CASES["food and unit known"]["response"], items=[MealieError("down", status=500)])
    with pytest.raises(MealieError):
        await rig.add("2 EL sugar", parse=True)
    assert len(rig.item_posts()) == 1


@pytest.mark.parametrize("extra", [{}, {"parse": False}, {"parse": "true"}, {"parse": 1}])
async def test_parsing_is_off_unless_parse_is_exactly_true(extra: dict) -> None:
    rig = Rig(CASES["food and unit known"]["response"])
    result = await rig.add("2 EL sugar", **extra)
    assert rig.parser_calls() == []
    assert rig.item_posts() == [text_post("2 EL sugar")]
    assert result["parsed"] is False
