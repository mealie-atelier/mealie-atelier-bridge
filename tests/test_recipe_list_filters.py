"""Recipe list filters of mealie_atelier/recipes: favorites, categories, tags and sort order."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlsplit

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.mealie_atelier.api import MealieClient

from .conftest import JSON, MEALIE_URL


class Client(MealieClient):
    """Records every Mealie call; favorites come from `favorites`, listings from `pages`."""

    def __init__(self, favorites=None, pages=None):
        super().__init__(object(), MEALIE_URL, "token")
        self.favorites = favorites
        self.pages = pages
        self.calls: list[tuple[str, list[tuple[str, str]]]] = []

    async def request(self, method, path, **kwargs):
        params = [(k, str(v)) for k, v in kwargs.get("params") or []]
        self.calls.append((path, params))
        if path == "/api/users/self/favorites":
            return {"ratings": self.favorites}
        return {"items": [{"name": "Curry"}], "total_pages": 1}

    def listing(self):
        return [params for path, params in self.calls if path == "/api/recipes"]


def rating(recipe_id, favorite=True):
    return {"recipeId": recipe_id, "isFavorite": favorite}


async def test_favorites_filter_keeps_only_favorite_valid_unique_ids():
    client = Client(favorites=[rating("a"), rating("b", False), rating("a"), rating("bad id!")])

    await client.recipes(favorites_only=True)

    assert ("queryFilter", 'id IN ["a"]') in client.listing()[0]


async def test_without_favorites_mealie_is_not_asked_for_a_listing():
    client = Client(favorites=[rating("b", False)])

    result = await client.recipes(per_page=12, favorites_only=True)

    assert result == {"page": 1, "per_page": 12, "total": 0, "total_pages": 0, "items": []}
    assert client.listing() == []


async def test_favorites_filter_carries_at_most_200_ids():
    client = Client(favorites=[rating(f"id{i}") for i in range(205)])

    await client.recipes(favorites_only=True)

    value = dict(client.listing()[0])["queryFilter"]
    assert value.count('"') == 400
    assert '"id199"' in value
    assert '"id200"' not in value


async def test_favorites_and_search_send_both_to_mealie():
    client = Client(favorites=[rating("a")])

    await client.recipes(search="Curry", favorites_only=True)

    sent = dict(client.listing()[0])
    assert sent["search"] == "Curry"
    assert sent["queryFilter"] == 'id IN ["a"]'


async def test_favorites_with_punctuation_search_filters_by_ids_in_the_literal_search():
    client = Client(favorites=[rating("a")])

    await client.recipes(search="%", favorites_only=True)

    assert client.listing()
    for params in client.listing():
        assert ("queryFilter", 'id IN ["a"]') in params
        assert ("search", "%") not in params


async def test_categories_and_tags_are_sent_as_repeated_params_matching_any():
    client = Client()

    await client.recipes(categories=["vegan", "quick"], tags=["kids"])

    params = client.listing()[0]
    assert [v for k, v in params if k == "categories"] == ["vegan", "quick"]
    assert ("requireAllCategories", "false") in params
    assert [v for k, v in params if k == "tags"] == ["kids"]
    assert ("requireAllTags", "false") in params


async def test_organizers_are_also_sent_by_the_literal_search():
    client = Client()

    await client.recipes(search="%", categories=["vegan"], order="recent")

    params = client.listing()[0]
    assert ("categories", "vegan") in params
    assert ("orderBy", "updatedAt") in params


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("categories", [f"c{i}" for i in range(11)]),
        ("categories", ["no spaces!"]),
        ("tags", [f"t{i}" for i in range(11)]),
        ("tags", ["no spaces!"]),
    ],
)
async def test_invalid_organizer_filters_never_reach_mealie(field, value):
    client = Client()

    with pytest.raises(ValueError):
        await client.recipes(**{field: value})

    assert client.calls == []


async def test_recent_order_sorts_by_update_time_and_name_is_the_default():
    client = Client()

    await client.recipes(order="recent")
    await client.recipes()

    recent, by_name = client.listing()
    assert ("orderBy", "updatedAt") in recent
    assert ("orderDirection", "desc") in recent
    assert ("orderBy", "name") in by_name
    assert ("orderDirection", "asc") in by_name


async def test_websocket_accepts_the_picker_filters(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    mock_mealie: AiohttpClientMocker,
    hass_ws_client,
):
    mock_mealie.get(
        f"{MEALIE_URL}/api/users/self/favorites",
        json={"ratings": [rating("a")]},
        headers=JSON,
    )
    mock_mealie.get(
        f"{MEALIE_URL}/api/recipes", json={"items": [], "total": 0, "total_pages": 0}, headers=JSON
    )
    client = await hass_ws_client(hass)

    await client.send_json_auto_id(
        {
            "type": "mealie_atelier/recipes",
            "favorites_only": True,
            "categories": ["vegan"],
            "tags": ["quick"],
            "order": "recent",
        }
    )
    response = await client.receive_json()

    assert response["success"] is True, response
    query = parse_qsl(str(urlsplit(str(mock_mealie.mock_calls[-1][1])).query))
    assert ("orderBy", "updatedAt") in query
    assert ("queryFilter", 'id IN ["a"]') in query


async def test_websocket_rejects_an_unknown_order(
    hass: HomeAssistant, setup_integration: MockConfigEntry, hass_ws_client
):
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "mealie_atelier/recipes", "order": "random"})
    response = await client.receive_json()

    assert response["success"] is False
    assert response["error"]["code"] == "invalid_format"


async def test_websocket_reports_invalid_organizer_slugs_without_calling_mealie(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    mock_mealie: AiohttpClientMocker,
    hass_ws_client,
):
    before = mock_mealie.call_count
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "mealie_atelier/recipes", "categories": ["no spaces!"]})
    response = await client.receive_json()

    assert response["success"] is False
    assert mock_mealie.call_count == before
