"""Strictly scoped, async Mealie client. No user-controlled URL paths."""

from __future__ import annotations

import asyncio
import logging
import math
import re
from collections.abc import Callable
from typing import Any
from urllib.parse import quote, urlsplit

import aiohttp

from .const import MAX_PAGE_SIZE, MAX_PARALLEL_REQUESTS, UPLOAD_MAX_BYTES
from .errors import AtelierError, structured_editor_required
from .shopping_parse import PARSE_TIMEOUT, PARSER, accept_parsed, normalize_typed

_LOGGER = logging.getLogger(__name__)

_RECIPE_SLUG = re.compile(r"^[\w\-]{1,150}$", re.ASCII)
_ITEM_ID = re.compile(r"^[\w\-]{1,150}$", re.ASCII)
_FILTER_ID = re.compile(r"^[a-zA-Z0-9_-]{1,150}$")
_ASSET_FILENAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,119}$", re.ASCII)
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_IMAGE_TYPES = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}
_VALID_MEALS = frozenset({"breakfast", "lunch", "dinner", "side", "dessert", "drink", "snack"})


class MealieError(Exception):
    """Remote server or API problem, deliberately without leaking API keys."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


class MealieAuthError(MealieError):
    """Invalid API key (HTTP 401). Setup and the config flow also treat a 403 like this."""


class MealieForbiddenError(MealieAuthError):
    """HTTP 403: the token is valid but its Mealie user lacks a permission such as canOrganize."""


def safe_id(value: Any) -> str:
    """Constrain path segments to non-URL, non-directory identifiers."""
    if not isinstance(value, str) or not _ITEM_ID.fullmatch(value):
        raise ValueError("Invalid identifier")
    return quote(value, safe="-")


def safe_slug(value: Any) -> str:
    if not isinstance(value, str) or not _RECIPE_SLUG.fullmatch(value):
        raise ValueError("Invalid recipe slug")
    return quote(value, safe="-")


def safe_date(value: Any) -> str:
    if not isinstance(value, str) or not _DATE.fullmatch(value):
        raise ValueError("Expected YYYY-MM-DD")
    # Reject impossible calendar dates.
    from datetime import date

    date.fromisoformat(value)
    return value


def safe_text(value: Any, limit: int = 500) -> str:
    if not isinstance(value, str):
        # Validation failures share the ValueError response contract at the API boundary.
        raise ValueError("Text required")  # noqa: TRY004
    cleaned = value.strip()
    if not cleaned or len(cleaned) > limit:
        raise ValueError("Text length outside allowed range")
    return cleaned


def safe_quantity(value: Any) -> int | float:
    """A shopping quantity: a finite, non-negative number of at most 100000."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Quantity must be a number")  # noqa: TRY004
    if not math.isfinite(value) or not 0 <= value <= 100000:
        raise ValueError("Quantity outside allowed range")
    return value


_NO_SCALE = object()


def safe_scale(value: Any = _NO_SCALE) -> float | None:
    """A recipe scale for the shopping list: None when absent or 1, else a number in (0, 100].

    An explicit null is rejected like in the web app: JSON turns NaN and Infinity into null, so
    a broken factor must not silently become the recipe's base amounts.
    """
    if value is _NO_SCALE:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Invalid scale")  # noqa: TRY004
    # The range check comes first: math.isfinite raises OverflowError for a huge JSON integer.
    if not 0 < value <= 100 or not math.isfinite(value):
        raise ValueError("Invalid scale")
    return None if value == 1 else float(value)


def shopping_item_name(item: dict) -> str:
    """The name a list shows for an item: its display text, its note or its food name."""
    for value in (item.get("display"), item.get("note")):
        if isinstance(value, str) and value.strip():
            return value.strip()
    food = item.get("food")
    if isinstance(food, dict) and isinstance(food.get("name"), str):
        return food["name"].strip()
    return ""


def shopping_rename_applied(item: dict, name: str) -> bool:
    """True when an item is already a free text item that carries exactly this name."""
    return (
        not item.get("food")
        and not item.get("isFood")
        and (item.get("note") or "").strip() == name.strip()
    )


def apply_shopping_changes(current: dict, changes: dict) -> dict:
    """Return the item with the changes applied, preserving everything else.

    A rename turns the item into a free text item: the link to its food is dropped, because the
    food name would otherwise keep being shown instead of the new name.
    """
    # An empty display makes Mealie rebuild it (quantity, unit, name, note), as the web app server
    # does, so a stale display is never written back.
    updated = {**current, "display": ""}
    if "name" in changes:
        updated.update(
            note=changes["name"],
            isFood=False,
            food=None,
            foodId=None,
        )
    for key in ("note", "quantity"):
        if key in changes:
            updated[key] = changes[key]
    if not updated.get("food") and not (updated.get("note") or "").strip():
        raise ValueError("An item without a food needs a name")
    return updated


def shopping_update_changes(payload: dict) -> tuple[str, dict]:
    """Validate a shopping_update payload: the item ID and the fields to change.

    `name` renames the item, `note` sets or (when empty) removes its note, `quantity` sets the amount.
    """
    item_id = safe_id(payload.get("item_id"))
    changes: dict[str, Any] = {}
    if "name" in payload:
        if "note" in payload:
            raise ValueError("Rename and note cannot be combined")
        changes["name"] = safe_text(payload["name"], 250)
    if "note" in payload:
        note = payload["note"]
        if not isinstance(note, str) or len(note.strip()) > 250:
            raise ValueError("Text length outside allowed range")
        changes["note"] = note.strip()
    if "quantity" in payload:
        changes["quantity"] = safe_quantity(payload["quantity"])
    if not changes:
        raise ValueError("Nothing to change")
    return item_id, changes


def check_image(data: bytes, ext: str) -> str:
    """Validate size and magic bytes against the claimed extension; return the content type."""
    if ext not in _IMAGE_TYPES or not 100 <= len(data) <= UPLOAD_MAX_BYTES:
        raise ValueError("Photo must be JPEG, PNG or WebP and 10 MB or smaller")
    magic = {
        "jpg": data[:3] == b"\xff\xd8\xff",
        "png": data[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]),
        "webp": data[:4] == b"RIFF" and data[8:12] == b"WEBP",
    }
    if not magic[ext]:
        raise ValueError("Photo data does not match file extension")
    return _IMAGE_TYPES[ext]


async def read_capped(content: aiohttp.StreamReader, limit: int) -> bytes:
    """Read a body up to limit + 1 bytes; one `read(n)` only returns what is buffered."""
    body = bytearray()
    while len(body) <= limit:
        chunk = await content.read(limit + 1 - len(body))
        if not chunk:
            break
        body.extend(chunk)
    return bytes(body)


# The literal search reads at most this many listing pages of MAX_PAGE_SIZE recipes.
LITERAL_SEARCH_MAX_PAGES = 50
# Recipe list filters: organizer slugs per request and favorite ids in one Mealie queryFilter.
MAX_FILTER_SLUGS = 10
MAX_FAVORITE_IDS = 200


class MealieClient:
    """Mealie API client for both dashboard data and allowlisted mutations."""

    def __init__(
        self, session: aiohttp.ClientSession, url: str, token: str, verify_ssl: bool = True
    ):
        parsed = urlsplit(url)
        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Enter an http(s) URL without credentials, query or fragment")
        # urlsplit only checks the port when it is read: a port above 65535 must fail here.
        parsed.port  # noqa: B018
        self.url = url.rstrip("/")
        self._session = session
        # Mealie stops answering for good once its database pool runs dry (about 30 parallel
        # requests on 3.x), and a tablet with several cards easily sends that many at once.
        self._slots = asyncio.Semaphore(MAX_PARALLEL_REQUESTS)
        self._token = token
        self._verify_ssl = verify_ssl
        # Called for every rejected request, whoever made it (card, sync engine, ledger).
        self.on_auth_rejected: Callable[[MealieAuthError], None] | None = None
        # Written yield texts use a decimal comma when set (German Home Assistant language).
        self.decimal_comma = False
        self._self_id: str | None = None

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | list[tuple[str, Any]] | None = None,
        data: Any = None,
        timeout: aiohttp.ClientTimeout | None = None,
    ) -> Any:
        if (
            method not in ("GET", "POST", "PUT", "PATCH", "DELETE")
            or not path.startswith("/api/")
            or ".." in path
        ):
            raise ValueError("Unsupported request")
        timeout = timeout or aiohttp.ClientTimeout(total=25)
        try:
            async with (
                self._slots,
                self._session.request(
                    method,
                    f"{self.url}{path}",
                    headers={
                        "Authorization": f"Bearer {self._token}",
                        "Accept": "application/json",
                    },
                    params=params,
                    json=data,
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=timeout,
                ) as response,
            ):
                if response.status == 403:
                    raise MealieForbiddenError(
                        "Mealie refused this action: the token's user lacks a permission",
                        status=403,
                    )
                if response.status == 401:
                    auth_error = MealieAuthError(
                        "Mealie refused access: verify API token",
                        status=response.status,
                    )
                    if self.on_auth_rejected is not None:
                        self.on_auth_rejected(auth_error)
                    raise auth_error
                if response.status >= 300:
                    raise MealieError(
                        f"Mealie returned HTTP {response.status}", status=response.status
                    )
                if response.status == 204:
                    return None
                if "json" in response.content_type:
                    return await response.json()
                result = await response.text()
                return result
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError(f"Unable to reach Mealie: {type(exc).__name__}") from exc

    async def parse_ingredient(self, text: str) -> Any:
        """Ask Mealie's nlp parser (never OpenAI) to split one typed ingredient."""
        # The outer limit also covers the wait for a free request slot.
        async with asyncio.timeout(PARSE_TIMEOUT):
            return await self.request(
                "POST",
                "/api/parser/ingredient",
                data={"parser": PARSER, "ingredient": normalize_typed(text)},
                timeout=aiohttp.ClientTimeout(total=PARSE_TIMEOUT),
            )

    async def image(self, recipe_id: str) -> bytes | None:
        """Small images only; no redirect and no media path injection."""
        path = f"/api/media/recipes/{safe_id(recipe_id)}/images/min-original.webp"
        try:
            async with (
                self._slots,
                self._session.get(
                    f"{self.url}{path}",
                    headers={"Authorization": f"Bearer {self._token}"},
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=aiohttp.ClientTimeout(total=15),
                ) as response,
            ):
                if response.status == 404:
                    return None
                if response.status != 200 or response.content_type != "image/webp":
                    raise MealieError("Recipe image not available")
                if response.content_length and response.content_length > 2_000_000:
                    raise MealieError("Image exceeds size limit")
                payload = await read_capped(response.content, 2_000_000)
                if len(payload) > 2_000_000:
                    raise MealieError("Image exceeds size limit")
                return payload
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError("Unable to load recipe image") from exc

    async def recipe_asset(self, recipe_id: str, filename: str) -> tuple[bytes, str] | None:
        """Fetch one bounded raster asset from one recipe, never an arbitrary media path."""
        recipe = safe_id(recipe_id)
        if (
            not isinstance(filename, str)
            or not _ASSET_FILENAME.fullmatch(filename)
            or filename in (".", "..")
        ):
            raise ValueError("Invalid recipe asset")
        path = f"/api/media/recipes/{recipe}/assets/{quote(filename, safe='.-_')}"
        try:
            async with (
                self._slots,
                self._session.get(
                    f"{self.url}{path}",
                    headers={"Authorization": f"Bearer {self._token}"},
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=aiohttp.ClientTimeout(total=15),
                ) as response,
            ):
                if response.status == 404:
                    return None
                if response.status != 200:
                    raise MealieError("Recipe step image not available")
                if response.content_length and response.content_length > UPLOAD_MAX_BYTES:
                    raise MealieError("Recipe step image exceeds size limit")
                payload = await read_capped(response.content, UPLOAD_MAX_BYTES)
                if len(payload) > UPLOAD_MAX_BYTES:
                    raise MealieError("Recipe step image exceeds size limit")
                if payload.startswith(b"\xff\xd8\xff"):
                    return payload, "image/jpeg"
                if payload.startswith(bytes([137, 80, 78, 71, 13, 10, 26, 10])):
                    return payload, "image/png"
                if payload[:4] == b"RIFF" and payload[8:12] == b"WEBP":
                    return payload, "image/webp"
                raise MealieError("Recipe step image has an unsupported format")
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError("Unable to load recipe step image") from exc

    async def upload_image(self, slug: str, image: bytes, ext: str) -> dict:
        """Upload an original photo to the documented Mealie multipart endpoint."""
        content_type = check_image(image, ext)
        form = aiohttp.FormData()
        form.add_field("image", image, filename=f"photo.{ext}", content_type=content_type)
        form.add_field("extension", ext)
        try:
            async with (
                self._slots,
                self._session.put(
                    f"{self.url}/api/recipes/{safe_slug(slug)}/image",
                    headers={
                        "Authorization": f"Bearer {self._token}",
                        "Accept": "application/json",
                    },
                    data=form,
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=aiohttp.ClientTimeout(total=35),
                ) as response,
            ):
                if response.status != 200:
                    raise MealieError(f"Mealie rejected photo (HTTP {response.status})")
                return await response.json()
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError("Photo upload failed") from exc

    async def upload_asset(self, slug: str, name: str, ext: str, data: bytes) -> dict:
        """Attach a raster photo as a recipe asset; returns Mealie's name, icon and fileName."""
        content_type = check_image(data, ext)
        form = aiohttp.FormData()
        form.add_field("name", safe_text(name, 120))
        form.add_field("icon", "mdi-image")
        form.add_field("extension", ext)
        form.add_field("file", data, filename=f"{name}.{ext}", content_type=content_type)
        try:
            async with (
                self._slots,
                self._session.post(
                    f"{self.url}/api/recipes/{safe_slug(slug)}/assets",
                    headers={
                        "Authorization": f"Bearer {self._token}",
                        "Accept": "application/json",
                    },
                    data=form,
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=aiohttp.ClientTimeout(total=35),
                ) as response,
            ):
                if response.status >= 300:
                    raise MealieError(f"Mealie rejected photo (HTTP {response.status})")
                asset = await response.json()
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError("Photo upload failed") from exc
        if not isinstance(asset, dict) or not _ASSET_FILENAME.fullmatch(
            str(asset.get("fileName") or "")
        ):
            raise MealieError("Mealie returned an unexpected asset response")
        return asset

    async def delete_image(self, slug: str) -> None:
        await self.request("DELETE", f"/api/recipes/{safe_slug(slug)}/image")

    async def original_image(self, recipe_id: str) -> bytes:
        """Backup original photo before replacing it. Fail closed on missing original."""
        url = f"{self.url}/api/media/recipes/{safe_id(recipe_id)}/images/original.webp"
        try:
            async with (
                self._slots,
                self._session.get(
                    url,
                    headers={"Authorization": f"Bearer {self._token}"},
                    ssl=self._verify_ssl,
                    allow_redirects=False,
                    timeout=aiohttp.ClientTimeout(total=20),
                ) as response,
            ):
                if response.status != 200 or response.content_type != "image/webp":
                    raise MealieError("Could not back up original photo")
                payload = await read_capped(response.content, UPLOAD_MAX_BYTES)
                if len(payload) > UPLOAD_MAX_BYTES:
                    raise MealieError("Original photo too large for safety backup")
                return payload
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise MealieError("Could not back up original photo") from exc

    async def check_connection(self) -> dict:
        # A host that drops packets must not keep the setup form spinning for the full 25 s.
        data = await self.request(
            "GET", "/api/users/self", timeout=aiohttp.ClientTimeout(total=10, connect=5)
        )
        if not isinstance(data, dict) or not data.get("id"):
            raise MealieError("Mealie returned an unexpected account response")
        return data

    @staticmethod
    def _filter_slugs(name: str, values: Any) -> list[str]:
        if (
            not isinstance(values, (list, tuple))
            or len(values) > MAX_FILTER_SLUGS
            or not all(isinstance(v, str) and _FILTER_ID.fullmatch(v) for v in values)
        ):
            raise ValueError(f"Invalid {name}")
        return list(values)

    async def _favorite_filter(self) -> str | None:
        """Mealie queryFilter limiting a listing to the user's favorites, None without any."""
        favorites = await self.request("GET", "/api/users/self/favorites")
        ratings = favorites.get("ratings") if isinstance(favorites, dict) else None
        ids = dict.fromkeys(
            rating["recipeId"]
            for rating in (ratings if isinstance(ratings, list) else [])
            if isinstance(rating, dict)
            and rating.get("isFavorite") is True
            and isinstance(rating.get("recipeId"), str)
            and _FILTER_ID.fullmatch(rating["recipeId"])
        )
        if not ids:
            return None
        quoted = ",".join(f'"{recipe_id}"' for recipe_id in list(ids)[:MAX_FAVORITE_IDS])
        return f"id IN [{quoted}]"

    async def _literal_search(
        self, query: str, page: int, per_page: int, filters: list[tuple[str, Any]]
    ) -> dict:
        needle = query.casefold()
        matches: list[dict] = []
        for source_page in range(1, LITERAL_SEARCH_MAX_PAGES + 1):
            result = await self.request(
                "GET",
                "/api/recipes",
                params=[("page", source_page), ("perPage", MAX_PAGE_SIZE), *filters],
            )
            if not isinstance(result, dict):
                raise MealieError("Unexpected recipe listing")
            items = [item for item in result.get("items") or [] if isinstance(item, dict)]
            matches.extend(
                item
                for item in items
                if needle in f"{item.get('name') or ''} {item.get('description') or ''}".casefold()
            )
            total_pages = int(result.get("total_pages") or 0)
            if source_page >= total_pages:
                break
        else:
            _LOGGER.warning(
                "Recipe search stopped after %s recipes, further recipes are not searched",
                LITERAL_SEARCH_MAX_PAGES * MAX_PAGE_SIZE,
            )
        start = (page - 1) * per_page
        return {
            "page": page,
            "per_page": per_page,
            "total": len(matches),
            "total_pages": -(-len(matches) // per_page),
            "items": matches[start : start + per_page],
        }

    async def recipes(
        self,
        page: int = 1,
        per_page: int = 24,
        search: str = "",
        *,
        favorites_only: bool = False,
        categories: list[str] | None = None,
        tags: list[str] | None = None,
        order: str = "name",
    ) -> dict:
        page = max(1, min(10000, int(page)))
        per_page = max(1, min(MAX_PAGE_SIZE, int(per_page)))
        if order not in ("name", "recent"):
            raise ValueError("Invalid order")
        # Sort, organizer and favorite filters shared by every listing call of this request.
        filters: list[tuple[str, Any]] = [
            ("orderBy", "updatedAt" if order == "recent" else "name"),
            ("orderDirection", "desc" if order == "recent" else "asc"),
        ]
        for name, key, values in (
            ("categories", "requireAllCategories", categories),
            ("tags", "requireAllTags", tags),
        ):
            slugs = self._filter_slugs(name, values or [])
            if slugs:
                filters.extend((name, slug) for slug in slugs)
                filters.append((key, "false"))
        if favorites_only:
            favorite_filter = await self._favorite_filter()
            if favorite_filter is None:
                return {"page": 1, "per_page": per_page, "total": 0, "total_pages": 0, "items": []}
            filters.append(("queryFilter", favorite_filter))
        query = search.strip()[:100]
        if query and not any(char.isalnum() for char in query):
            # Mealie turns every punctuation character into a space and splits on it, so a query
            # without letters or digits (for example "%") has no tokens and lists every recipe.
            # A query with letters is safe: "a_b" or "<b>x</b>" become plain tokens.
            return await self._literal_search(query, page, per_page, filters)
        params: list[tuple[str, Any]] = [("page", page), ("perPage", per_page), *filters]
        if query:
            params.append(("search", query))
        result = await self.request("GET", "/api/recipes", params=params)
        if not isinstance(result, dict):
            raise MealieError("Unexpected recipe listing")
        return result

    async def recipe(self, slug: str) -> dict:
        result = await self.request("GET", f"/api/recipes/{safe_slug(slug)}")
        if not isinstance(result, dict):
            raise MealieError("Unexpected recipe response")
        return result

    async def self_id(self) -> str:
        """The id of the token's user, fetched once because ratings and favorites are per user."""
        if self._self_id is None:
            self._self_id = str((await self.check_connection())["id"])
        return self._self_id

    async def recipe_feedback(self, recipe_id: str) -> dict:
        """The user's own rating and favorite flag; a recipe never rated has neither."""
        try:
            data = await self.request("GET", f"/api/users/self/ratings/{safe_id(recipe_id)}")
        except MealieError as exc:
            if exc.status != 404:
                raise
            data = None
        data = data if isinstance(data, dict) else {}
        rating = data.get("rating")
        isnum = isinstance(rating, (int, float)) and not isinstance(rating, bool)
        return {"rating": rating if isnum else None, "favorite": data.get("isFavorite") is True}

    async def rate_recipe(self, slug: str, rating: float | None) -> None:
        if rating is not None and (
            isinstance(rating, bool) or not isinstance(rating, (int, float)) or not 0 <= rating <= 5
        ):
            raise ValueError("Rating must be a number from 0 to 5")
        user = await self.self_id()
        await self.request(
            "POST", f"/api/users/{safe_id(user)}/ratings/{safe_slug(slug)}", data={"rating": rating}
        )

    async def favorite_recipe(self, slug: str, favorite: bool) -> None:
        user = await self.self_id()
        await self.request(
            "POST" if favorite else "DELETE",
            f"/api/users/{safe_id(user)}/favorites/{safe_slug(slug)}",
        )

    async def patch_recipe(self, slug: str, changes: dict) -> dict:
        """PATCH only the given recipe fields; Mealie answers with the updated recipe."""
        if not isinstance(changes, dict) or not changes:
            raise ValueError("Nothing to update")
        result = await self.request("PATCH", f"/api/recipes/{safe_slug(slug)}", data=changes)
        if not isinstance(result, dict):
            raise MealieError("Unexpected recipe response")
        return result

    async def _catalog(self, kind: str, search: str, page: int, per_page: int) -> dict:
        params: dict[str, Any] = {
            "page": max(1, min(10000, int(page))),
            "perPage": max(1, min(50, int(per_page))),
            "orderBy": "name",
            "orderDirection": "asc",
        }
        if search.strip():
            params["search"] = search.strip()[:80]
        result = await self.request("GET", f"/api/{kind}", params=params)
        if not isinstance(result, dict) or not isinstance(result.get("items"), list):
            raise MealieError(f"Unexpected {kind} listing")
        return result

    async def foods(self, search: str = "", page: int = 1, per_page: int = 20) -> dict:
        return await self._catalog("foods", search, page, per_page)

    async def units(self, search: str = "", page: int = 1, per_page: int = 20) -> dict:
        return await self._catalog("units", search, page, per_page)

    async def food(self, food_id: str) -> dict:
        result = await self.request("GET", f"/api/foods/{safe_id(food_id)}")
        if not isinstance(result, dict):
            raise MealieError("Unexpected food response")
        return result

    async def unit(self, unit_id: str) -> dict:
        result = await self.request("GET", f"/api/units/{safe_id(unit_id)}")
        if not isinstance(result, dict):
            raise MealieError("Unexpected unit response")
        return result

    async def _exact(self, kind: str, name: str) -> dict | None:
        found = await self._catalog(kind, name, 1, 50)
        wanted = name.casefold()
        return next(
            (
                item
                for item in found["items"]
                if isinstance(item, dict) and str(item.get("name", "")).casefold() == wanted
            ),
            None,
        )

    async def create_food(self, name: str, plural_name: str = "") -> dict:
        """Create a food, or return the existing exact (case-insensitive) match."""
        name = safe_text(name, 120)
        existing = await self._exact("foods", name)
        if existing:
            return {**existing, "existing": True}
        body = {"name": name}
        if isinstance(plural_name, str) and plural_name.strip():
            body["pluralName"] = safe_text(plural_name, 120)
        created = await self.request("POST", "/api/foods", data=body)
        if not isinstance(created, dict) or not created.get("id"):
            raise MealieError("Unexpected food response")
        return {**created, "existing": False}

    async def create_unit(self, name: str, abbreviation: str = "") -> dict:
        """Create a unit, or return the existing exact (case-insensitive) match."""
        name = safe_text(name, 60)
        existing = await self._exact("units", name)
        if existing:
            return {**existing, "existing": True}
        abbreviation = abbreviation.strip() if isinstance(abbreviation, str) else ""
        if len(abbreviation) > 20:
            raise ValueError("Abbreviation too long")
        body = {"name": name, "abbreviation": abbreviation, "useAbbreviation": bool(abbreviation)}
        created = await self.request("POST", "/api/units", data=body)
        if not isinstance(created, dict) or not created.get("id"):
            raise MealieError("Unexpected unit response")
        return {**created, "existing": False}

    async def mealplan(self, start: str, end: str) -> list:
        safe_date(start)
        safe_date(end)
        if end < start:
            raise ValueError("End date is before start date")
        from datetime import date

        if (date.fromisoformat(end) - date.fromisoformat(start)).days > 62:
            raise ValueError("Date range must be 62 days or shorter")
        result = await self.request(
            "GET", "/api/households/mealplans", params={"start_date": start, "end_date": end}
        )
        if isinstance(result, list):
            return result
        if isinstance(result, dict):
            return result.get("items", [])
        raise MealieError("Unexpected mealplan response")

    async def shopping(self) -> dict:
        lists = await self.request("GET", "/api/households/shopping/lists", params={"perPage": -1})
        items = await self.request("GET", "/api/households/shopping/items", params={"perPage": -1})
        return {
            "lists": lists.get("items", []) if isinstance(lists, dict) else lists,
            "items": items.get("items", []) if isinstance(items, dict) else items,
        }

    async def metadata(self) -> dict:
        categories, tags, cookbooks = await asyncio.gather(
            self.request("GET", "/api/organizers/categories", params={"perPage": -1}),
            self.request("GET", "/api/organizers/tags", params={"perPage": -1}),
            self.request("GET", "/api/households/cookbooks", params={"perPage": -1}),
        )
        return {
            "categories": categories.get("items", [])
            if isinstance(categories, dict)
            else categories,
            "tags": tags.get("items", []) if isinstance(tags, dict) else tags,
            "cookbooks": cookbooks.get("items", []) if isinstance(cookbooks, dict) else cookbooks,
        }

    async def mutate(self, action: str, payload: dict) -> Any:
        """All operations are explicit to prevent arbitrary proxying to Mealie."""
        if action == "shopping_toggle":
            item_id = safe_id(payload.get("item_id"))
            checked = payload.get("checked")
            if not isinstance(checked, bool):
                raise ValueError("checked must be boolean")
            current = await self.request("GET", f"/api/households/shopping/items/{item_id}")
            # Mealie update schema accepts the existing item's fields; preserve food/units.
            updated = {**current, "checked": checked}
            return await self.request(
                "PUT", f"/api/households/shopping/items/{item_id}", data=updated
            )
        if action == "shopping_update":
            item_id, changes = shopping_update_changes(payload)
            return await self.update_shopping_item(item_id, changes)
        if action == "shopping_delete":
            return await self.delete_shopping_item(safe_id(payload.get("item_id")))
        if action == "shopping_clear_checked":
            return await self.clear_checked_shopping(
                safe_id(payload.get("list_id")), clear_expected_ids(payload)
            )
        if action == "shopping_list_create":
            return await self.request(
                "POST",
                "/api/households/shopping/lists",
                data={
                    "name": safe_text(payload.get("name"), 100),
                },
            )
        if action == "shopping_from_recipe":
            list_id = safe_id(payload.get("list_id"))
            recipe_id = safe_id(payload.get("recipe_id"))
            scale = safe_scale(payload["scale"]) if "scale" in payload else safe_scale()
            batch_row: dict[str, Any] = {"recipeId": recipe_id}
            legacy_body: dict[str, Any] = {}
            if scale is not None:
                batch_row["recipeIncrementQuantity"] = scale
                legacy_body["recipeIncrementQuantity"] = scale
            try:
                return await self.request(
                    "POST",
                    f"/api/households/shopping/lists/{list_id}/recipe",
                    data=[batch_row],
                )
            except MealieError as err:
                if err.status not in (404, 405):
                    raise
                return await self.request(
                    "POST",
                    f"/api/households/shopping/lists/{list_id}/recipe/{recipe_id}",
                    data=legacy_body,
                )
        if action == "shopping_add":
            list_id = safe_id(payload.get("list_id"))
            typed = safe_text(payload.get("note"), 250)
            # Only the boolean true switches parsing on. A queued (offline) add never carries it.
            parsed = None
            if payload.get("parse") is True:
                try:
                    parsed = accept_parsed(typed, await self.parse_ingredient(typed))
                except (MealieError, TimeoutError, ValueError) as err:
                    # Never log the item text at warning level.
                    _LOGGER.debug("Ingredient parser unavailable (%s), adding the text", err)
            if parsed:
                structured = {
                    "shoppingListId": list_id,
                    "foodId": parsed["foodId"],
                    "quantity": parsed["quantity"],
                    "note": parsed["note"],
                    "checked": False,
                }
                if parsed["unitId"]:
                    structured["unitId"] = parsed["unitId"]
                if parsed["labelId"]:
                    structured["labelId"] = parsed["labelId"]
                try:
                    result = await self.request(
                        "POST", "/api/households/shopping/items", data=structured
                    )
                except MealieError as err:
                    # Mealie rejected the structured item, nothing was written: the text add is safe.
                    if err.status not in (400, 422):
                        raise
                else:
                    return {**result, "parsed": True} if isinstance(result, dict) else result
            item = {
                "shoppingListId": list_id,
                "note": typed,
                # Free text has no amount. A 1 would show up as "1 <text>" in Mealie.
                "quantity": 0,
                "checked": False,
            }
            result = await self.request("POST", "/api/households/shopping/items", data=item)
            return {**result, "parsed": False} if isinstance(result, dict) else result
        if action == "mealplan_add":
            day = safe_date(payload.get("date"))
            meal = payload.get("meal_type", "dinner")
            if meal not in _VALID_MEALS:
                raise ValueError("Invalid meal type")
            # A plan entry is a recipe or a note. Notes come back through this path on Undo.
            if payload.get("recipe_id") is None:
                note = {"title": safe_text(payload.get("title"))}
                note["text"] = safe_text(payload["text"], 2000) if payload.get("text") else ""
            else:
                note = {"recipeId": safe_id(payload.get("recipe_id")), "title": "", "text": ""}
            return await self.request(
                "POST",
                "/api/households/mealplans",
                data={"date": day, "entryType": meal, **note},
            )
        if action == "mealplan_delete":
            return await self.request(
                "DELETE", f"/api/households/mealplans/{safe_id(payload.get('entry_id'))}"
            )
        if action == "mealplan_move":
            entry_id = safe_id(payload.get("entry_id"))
            day = safe_date(payload.get("date"))
            current = await self.request("GET", f"/api/households/mealplans/{entry_id}")
            if not isinstance(current, dict):
                raise MealieError("Unexpected mealplan response")
            # Mealie replaces the entry, so the stored fields are sent back with the new date.
            moved = {
                key: current[key]
                for key in (
                    "id",
                    "groupId",
                    "userId",
                    "entryType",
                    "title",
                    "text",
                    "recipeId",
                    "recipeScale",
                )
                if key in current
            }
            moved["date"] = day
            return await self.request("PUT", f"/api/households/mealplans/{entry_id}", data=moved)
        if action == "recipe_create":
            return await self.request(
                "POST", "/api/recipes", data={"name": safe_text(payload.get("name"), 120)}
            )
        if action == "recipe_update":
            slug, changes = recipe_update_changes(payload)
            if "servings" in payload or any(
                isinstance(step, dict) for step in payload.get("instructions") or ()
            ):
                # Steps are merged by id into the stored ones so titles and photos survive,
                # and the yield text follows the servings only with the stored recipe at hand.
                slug, changes = recipe_update_changes(
                    payload, await self.recipe(slug), decimal_comma=self.decimal_comma
                )
            return await self.request("PATCH", f"/api/recipes/{slug}", data=changes)
        if action == "recipe_import":
            recipe_url = safe_text(payload.get("url"), 2000)
            parsed = urlsplit(recipe_url)
            if (
                parsed.scheme not in ("https", "http")
                or not parsed.hostname
                or parsed.username
                or parsed.password
            ):
                raise ValueError("Enter a valid recipe URL")
            try:
                return await self.request(
                    "POST", "/api/recipes/create/url", data={"url": recipe_url}
                )
            except MealieAuthError:
                raise
            except MealieError as exc:
                # Mealie answers a page it cannot scrape with 400 or 422: a bad URL, not an outage.
                # A 404, 408 or 429 is about the server or a proxy and keeps its own error.
                if exc.status in (400, 422):
                    raise ValueError("This URL could not be imported") from exc
                raise
        raise ValueError("Unsupported operation")

    async def shopping_lists(self) -> list[dict]:
        """Shopping list summaries, used to validate and name a sync source."""
        result = await self.request("GET", "/api/households/shopping/lists", params={"perPage": -1})
        lists = result.get("items", []) if isinstance(result, dict) else result
        if not isinstance(lists, list):
            raise MealieError("Unexpected shopping list response")
        return [row for row in lists if isinstance(row, dict)]

    async def shopping_items(self, list_id: str) -> list[dict]:
        """Items of one shopping list in list order."""
        list_id = safe_id(list_id)
        result = await self.request(
            "GET",
            "/api/households/shopping/items",
            params={
                "queryFilter": f'shoppingListId="{list_id}"',
                "perPage": -1,
                "orderBy": "position",
            },
        )
        items = result.get("items", []) if isinstance(result, dict) else result
        if not isinstance(items, list):
            raise MealieError("Unexpected shopping item response")
        # The server-side filter is a convenience; never let another list's items through.
        return [
            item
            for item in items
            if isinstance(item, dict) and item.get("shoppingListId") == list_id
        ]

    async def shopping_item(self, item_id: str) -> dict:
        result = await self.request("GET", f"/api/households/shopping/items/{safe_id(item_id)}")
        if not isinstance(result, dict):
            raise MealieError("Unexpected shopping item response")
        return result

    async def set_shopping_item_checked(
        self, item_id: str, checked: bool, current: dict | None = None
    ) -> dict:
        """Check or uncheck one item, preserving its food, unit and note.

        Pass the item that was just read as `current` to write exactly the state that was compared.
        """
        if not isinstance(checked, bool):
            raise ValueError("checked must be boolean")
        if current is None:
            current = await self.shopping_item(item_id)
        result = await self.request(
            "PUT",
            f"/api/households/shopping/items/{safe_id(item_id)}",
            data={**current, "checked": checked},
        )
        return result if isinstance(result, dict) else {**current, "checked": checked}

    async def update_shopping_item(
        self, item_id: str, changes: dict, current: dict | None = None
    ) -> dict:
        """Rename an item or change its note or quantity, preserving unit and checked state.

        Pass the item that was just read as `current` to write exactly the state that was compared.
        """
        try:
            if current is None:
                current = await self.shopping_item(item_id)
            updated = apply_shopping_changes(current, changes)
            result = await self.request(
                "PUT", f"/api/households/shopping/items/{safe_id(item_id)}", data=updated
            )
        except MealieError as err:
            if err.status == 404:
                raise AtelierError(
                    "shopping_item_not_found", "This item no longer exists in Mealie"
                ) from err
            raise
        return result if isinstance(result, dict) else updated

    async def delete_shopping_item(self, item_id: str) -> dict:
        """Delete one item. An item that is already gone counts as done."""
        try:
            await self.request("DELETE", f"/api/households/shopping/items/{safe_id(item_id)}")
        except MealieError as err:
            if err.status != 404:
                raise
            return {"ok": True, "already_applied": True}
        return {"ok": True}

    async def clear_checked_shopping(
        self, list_id: str, expected_ids: list[str] | None = None
    ) -> dict:
        """Delete the ticked items of one list. Items that vanished meanwhile count as done.

        With `expected_ids` only those items are deleted, and only while they are still ticked,
        so an item ticked elsewhere after the user looked is never removed.
        """
        deleted = 0
        for item in await self.shopping_items(list_id):
            if item.get("checked") is not True or not isinstance(item.get("id"), str):
                continue
            if expected_ids is not None and item["id"] not in expected_ids:
                continue
            try:
                await self.request(
                    "DELETE", f"/api/households/shopping/items/{safe_id(item['id'])}"
                )
            except MealieError as err:
                if err.status != 404:
                    raise
            deleted += 1
        return {"deleted": deleted}


def clear_expected_ids(payload: dict) -> list[str] | None:
    """The optional list of ticked item IDs the user saw when asking to clear them."""
    if "expected_ids" not in payload:
        return None
    ids = payload["expected_ids"]
    if not isinstance(ids, list) or not 0 < len(ids) <= 1000:
        raise ValueError("expected_ids must be a list of 1 to 1000 item IDs")
    return [safe_id(item) for item in ids]


def _merge_steps(lines: list, current: list) -> list[dict]:
    """Build the new step list: a submitted {id, text} replaces only the text of that step."""
    stored = {step["id"]: step for step in current if isinstance(step, dict) and step.get("id")}
    merged = []
    for line in lines:
        if not isinstance(line, dict):
            merged.append({"text": safe_text(line, 2000)})
            continue
        text = safe_text(line.get("text"), 2000)
        step_id = line.get("id")
        # An unknown or repeated id becomes a new step instead of a second copy of one.
        original = stored.pop(safe_id(step_id), None) if step_id else None
        merged.append({**original, "text": text} if original else {"text": text})
    return merged


_YIELD_LEAD = re.compile(r"^(\s*)(\d+\s*/\s*\d+|\d+(?:[.,]\d+)?)(?!\d)(.*)$", re.DOTALL)
# A range such as "2-3 Portionen" or "4 to 6 servings" has no single number to follow.
_YIELD_RANGE = re.compile(r"^\s*(?:[-–]|bis\b|to\b)\s*\d", re.IGNORECASE)


def _yield_number(text: str) -> float | None:
    """Value of a yield number written as 4, 1,5, 1.5 or 1/2, or None."""
    try:
        if "/" in text:
            top, bottom = (float(part) for part in text.split("/"))
            return top / bottom
        return float(text.replace(",", "."))
    except (ValueError, ZeroDivisionError):
        return None


def _follow_yield_text(
    changes: dict, recipe: dict, servings: float, decimal_comma: bool = False
) -> None:
    """Keep the yield text in step when it starts with the old servings number.

    Only that leading number is replaced, so "1,5 Portionen" becomes "2,5 Portionen". An empty
    yield or one that starts with another number stays as it is. A number without a separator
    gets a decimal comma when decimal_comma is set ("4 Portionen" becomes "2,5 Portionen").
    """
    old = recipe.get("recipeServings")
    text = recipe.get("recipeYield")
    if isinstance(old, bool) or not isinstance(old, (int, float)) or not isinstance(text, str):
        return
    if math.isclose(old, servings):
        return
    match = _YIELD_LEAD.match(text)
    if not match:
        return
    lead, number, rest = match.groups()
    if _YIELD_RANGE.match(rest):
        return
    value = _yield_number(number)
    if value is None or not math.isclose(value, old, abs_tol=1e-9):
        return
    shown = f"{round(servings, 4):.4f}".rstrip("0").rstrip(".")
    if "," in number or decimal_comma:
        shown = shown.replace(".", ",")
    changes["recipeYield"] = f"{lead}{shown}{rest}"
    changes["recipeYieldQuantity"] = servings


def recipe_update_changes(
    payload: dict, recipe: dict | None = None, *, decimal_comma: bool = False
) -> tuple[str, dict]:
    """Validate a recipe_update payload and return the slug and the Mealie PATCH body.

    Steps may be plain strings or {id, text} objects. With the current recipe, objects are
    merged into the stored steps by id; without it they are only validated.
    """
    slug = safe_slug(payload.get("slug"))
    changes = {}
    if "name" in payload:
        changes["name"] = safe_text(payload["name"], 120)
    if "description" in payload:
        if not isinstance(payload["description"], str) or len(payload["description"]) > 2000:
            raise ValueError("Description too long")
        changes["description"] = payload["description"]
    if "servings" in payload:
        servings = payload["servings"]
        if (
            isinstance(servings, bool)
            or not isinstance(servings, (int, float))
            or not math.isfinite(servings)
            or not 0 < servings <= 100
        ):
            raise ValueError("Servings must be a number above 0 and up to 100")
        changes["recipeServings"] = servings
        if recipe is not None:
            _follow_yield_text(changes, recipe, servings, decimal_comma)
    if "instructions" in payload:
        lines = payload["instructions"]
        if not isinstance(lines, list) or len(lines) > 60:
            raise ValueError("Too many cooking steps")
        current = (recipe or {}).get("recipeInstructions") or []
        changes["recipeInstructions"] = _merge_steps(lines, current)
    if "ingredients" in payload:
        # Plain text would destroy linked foods and units; the structured editor owns this.
        raise structured_editor_required()
    if not changes:
        raise ValueError("Nothing to update")
    return slug, changes


def recipe_update_is_noop(changes: dict, recipe: dict) -> bool:
    """True when saving the validated changes would leave the stored recipe as it is."""
    for key, value in changes.items():
        if key == "recipeInstructions":
            stored = [
                (step.get("id"), str(step.get("text") or "").strip())
                for step in recipe.get(key) or []
            ]
            if [(step.get("id"), step["text"]) for step in value] != stored:
                return False
        elif key == "description":
            if value.strip() != str(recipe.get(key) or "").strip():
                return False
        elif recipe.get(key) != value:
            return False
    return True
