"""Pure unit tests for guarded structured ingredients (no live Mealie writes)."""

import asyncio
from copy import deepcopy
from uuid import uuid4

import pytest

from custom_components.mealie_atelier.recipe_safety import fingerprint, merge, preview, verified

REFERENCE = str(uuid4())
RECIPE = {
    "slug": "test",
    "recipeIngredient": [
        {
            "referenceId": REFERENCE,
            "quantity": 250.0,
            "food": {"id": "food-1", "name": "Tomaten"},
            "unit": {"id": "unit-1", "name": "g"},
            "note": "",
            "originalText": "250 g Tomaten",
            "customData": {"kept": True},
        }
    ],
}


async def resolver(kind, key):
    return {"id": key, "name": kind}


def test_preview_hash_is_stable_and_detects_external_changes():
    current = deepcopy(RECIPE)
    p = preview(current)
    assert p["expected_hash"] == fingerprint(current)
    assert p["rows"][0]["food"]["id"] == "food-1"
    current["recipeIngredient"][0]["quantity"] = 300.0
    assert p["expected_hash"] != fingerprint(current)


def test_merge_preserves_unrelated_fields_and_existing_reference():
    new = asyncio.run(
        merge(RECIPE, [{"referenceId": REFERENCE, "quantity": 180.0, "note": "weniger"}], resolver)
    )
    assert new[0]["referenceId"] == REFERENCE
    assert new[0]["customData"] == {"kept": True}
    assert new[0]["food"]["id"] == "food-1"
    assert RECIPE["recipeIngredient"][0]["quantity"] == 250.0
    assert verified(new, {"recipeIngredient": new})
    different = deepcopy(new)
    different[0]["unit"]["id"] = "other"
    assert not verified(new, {"recipeIngredient": different})


def test_invalid_ids_and_missing_descriptions_fail_closed():
    with pytest.raises(ValueError):
        asyncio.run(merge(RECIPE, [{"referenceId": str(uuid4()), "quantity": 5}], resolver))
    with pytest.raises(ValueError):
        asyncio.run(merge(RECIPE, [{"referenceId": REFERENCE, "quantity": float("nan")}], resolver))
    with pytest.raises(ValueError):
        asyncio.run(merge({"slug": "empty", "recipeIngredient": []}, [{"quantity": 5}], resolver))


def _merge_one(row):
    return asyncio.run(merge(RECIPE, [{"referenceId": REFERENCE, **row}], resolver))[0]


def test_changed_row_drops_stale_original_text_and_display():
    recipe = deepcopy(RECIPE)
    recipe["recipeIngredient"][0]["display"] = "250 g Tomaten"
    for row in ({"quantity": 777}, {"unit_id": "unit-2"}, {"food_id": "food-2"}, {"note": "reif"}):
        new = asyncio.run(merge(recipe, [{"referenceId": REFERENCE, **row}], resolver))[0]
        assert new["originalText"] is None
        assert "display" not in new


def test_unchanged_row_keeps_original_text_but_never_sends_display():
    recipe = deepcopy(RECIPE)
    recipe["recipeIngredient"][0]["display"] = "250 g Tomaten"
    new = asyncio.run(merge(recipe, [{"referenceId": REFERENCE, "quantity": 250}], resolver))[0]
    assert new["originalText"] == "250 g Tomaten"
    assert "display" not in new


def test_changed_row_without_food_and_note_keeps_its_only_text():
    recipe = {
        "slug": "t",
        "recipeIngredient": [
            {
                "referenceId": REFERENCE,
                "quantity": 1.0,
                "food": None,
                "unit": None,
                "note": "",
                "originalText": "eine Prise Salz",
            }
        ],
    }
    new = asyncio.run(merge(recipe, [{"referenceId": REFERENCE, "quantity": 2}], resolver))[0]
    assert new["originalText"] == "eine Prise Salz"


def test_verified_compares_note_and_title():
    new = _merge_one({"note": "reif"})
    for key, value in (("note", "andere"), ("title", "Sauce")):
        other = deepcopy(new)
        other[key] = value
        assert not verified([new], {"recipeIngredient": [other]})
    padded = deepcopy(new)
    padded["note"] = " reif "
    assert verified([new], {"recipeIngredient": [padded]})
