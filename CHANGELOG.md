# Changelog

All notable changes to the Mealie Atelier Bridge are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Changed

- The README is much shorter. Configuration, security and uninstall have their own pages.
- New German guide with everything you need, linked at the top of the README.
- Dev: tests now use `pytest-homeassistant` (Home Assistant 2026.12.4), and `uv.lock` no longer contains `orjson`.

### Fixed

- Removing the integration now also deletes the backed up cover photos of that entry.

## [0.16.0] - 2026-12-16

### Added

- Shopping sync: new rule option to send the quantity as note, so Bring! recognizes “Ricotta” and sorts it into its section.
- Shopping sync: when two lines with the same name meet in one run, the note keeps both amounts.

## [0.15.0] - 2026-12-13

### Added

- Recipes: the cards can show only your Mealie favorites, also together with a search (needs Mealie Atelier Cards 0.15.0).

### Fixed

- Plan a meal: sorting by newest, categories, tags and favorites in the recipe picker now work with the Bridge, not only in the web app.

## [0.14.1] - 2026-12-11

### Fixed

- Ingredients: after you change an ingredient, the old import text no longer shows under the new value.
- Ingredients: a changed note is now checked after saving, just like amounts and units.

## [0.14.0] - 2026-12-10

> [!IMPORTANT]
> Splitting typed shopping items needs Mealie Atelier Cards 0.14 or newer.

### Added

- Shopping list: typed items such as "250 g Nudeln" are split into amount, unit and food by Mealie, but only when the whole line is understood ([#7](https://github.com/mealie-atelier/mealie-atelier-cards/issues/7)).
- Shopping list: if Mealie cannot read the line, is too slow or rejects it, the item is added exactly as typed.
- Shopping list: items replayed from the offline queue are never split.

### Fixed

- Offline shopping: a tick on an item deleted in Mealie meanwhile shows as a conflict you can discard, instead of being resent on every replay.

## [0.13.1] - 2026-11-29

> [!IMPORTANT]
> Developers with an existing checkout must run `uv sync --all-groups` once, because the old `pytest-homeassistant-custom-component` plugin breaks the test run.

### Changed

- Studio: a missing, unavailable or re-auth-needing entry now gives the same error answers as every other Bridge command.
- Unauthorized, conflict and invalid request errors now carry their translation key.
- Diagnostics hide the list of Home Assistant users with write access.
- A config entry saved by a newer Bridge version is now refused instead of loaded with an unknown data shape.
- Docs: the README, installation guide and FAQ no longer mention a catalog fallback. Search and manual installation stay.
- Dev: tests now use `pytest-homeassistant` (Home Assistant 2026.11.3), which also runs on 2026.12.0b2.

### Fixed

- Mealie: a refusal for a missing permission (e.g. creating foods or units on Mealie 3.30+) now names that permission instead of reporting a rejected token.
- Mealie: such a refusal no longer starts re-authentication. A rejected token still does.

## [0.13.0] - 2026-11-12

### Added

- Shopping list: recipe ingredients can be added multiplied by a factor, so the cards' servings scaler sends the amounts for the chosen servings.
- Cook mode: the chosen servings are shared with the family during a cooking session.

## [0.12.8] - 2026-11-09

### Added

- Favorites and ratings: the Bridge can read and set the signed-in Mealie user's own rating and favorite flag for a recipe.
- Meal plan: a meal plan entry can be moved to another day, with the same permission that deleting an entry needs.

### Changed

- Docs: README, installation guide and FAQ say the Bridge and the cards install by search, with adding by link as the fallback.

## [0.12.7] - 2026-11-03

### Fixed

- Recipe backups and photo uploads: saving, restoring and photo changes no longer stall Home Assistant on slow storage such as SD cards.

## [0.12.6] - 2026-11-02

### Fixed

- Smart shopping sync: pointing a rule at another list no longer shows the old list's last delivery.
- Smart shopping sync: a rule with an empty name keeps a name that follows its lists and updates when you change them.
- Smart shopping sync: automatic rules now send waiting items after Home Assistant restarts or the integration reloads.

## [0.12.5] - 2026-11-02

### Added

- Smart shopping sync: each rule remembers its destination list's name, so a list deleted in Home Assistant can still be named.

### Fixed

- Smart shopping sync: ticking a sent item in Mealie no longer marks it "Changed after send" with a resend button. Editing it still does.
- Smart shopping sync: pointing a rule at another source or destination clears the old "list missing" notice and last run outcome.
- Setup, reauthentication and options: the token hint names Mealie's real path ("Manage Your API Tokens" in your profile), as do the README and guide.

## [0.12.4] - 2026-11-02

### Fixed

- Recipe import: an address Mealie rejects now shows "This URL could not be imported" instead of "Mealie is unreachable".
- Diagnostics downloads no longer reveal the timer notification service name.

## [0.12.3] - 2026-11-01

### Fixed

- Setup: a malformed address such as `http://[::1` now shows "Enter a valid Mealie URL" instead of "Unknown error occurred".

## [0.12.2] - 2026-11-01

### Fixed

- Reconfigure: a token from a different Mealie account keeps the form open with an error, like re-authentication.
- Setup: a user name and password typed into the address are no longer shown again after an error, when adding or reconfiguring.

## [0.12.1] - 2026-11-01

### Fixed

- Smart Shopping Sync: items waiting for an unavailable list now go out once it is reachable again, also after a Home Assistant restart.
- Smart Shopping Sync: "Send again" starts a run, and a run that only skipped duplicates reports "nothing to send".
- Smart Shopping Sync: items beyond the first 50 go out in follow-up passes, and read-only mode stops automatic runs.
- Smart Shopping Sync: a destination list with no state in Home Assistant now reports "not found" instead of "unsupported".
- Recipe editor: fractional servings such as 2.5 save again, and the yield text follows, so "2,5 Portionen" becomes "3,5 Portionen".
- Nutrition lab: the food search prefills only the food name, so "2 EL Zucker" gives "Zucker".
- Setup: an address without `http://` or `https://` now gets an error that names the scheme, and credentials in the address get a clear error.
- Re-authentication: a token from a different Mealie account shows an error in the form, so the Reconfigure button and repair stay.
- Re-authentication: a Mealie token revoked while Home Assistant runs now starts re-authentication, also from the background sync.
- Options: they show whether a USDA or AI key is saved, and the key help explains how to remove a saved key.

## [0.12.0] - 2026-10-31

### Added

- Cards can now tell apart a rejected token, an unreachable Mealie (Home Assistant keeps retrying) and a missing setup.
- Smart Shopping Sync: Send again is refused for deleted or ticked-off items, an edited item shows its new text, a deleted source list shows as missing.
- Recipe backups: the backup summary can show ingredient and step counts in the card language (not for old backups).

### Changed

- Setup: entry titles are shorter (`user@host`, host in lower case) and the connection check gives up after 10 seconds instead of 25.
- Smart Shopping Sync: resuming a paused rule catches up missed items, Copy items stay open after a switch to Move, run results count only delivered items.
- Timer: `notify.persistent_notification` is refused as the notification service.
- Re-authentication names the account, and the read-only mode help lists everything it blocks.

### Fixed

- Recipe search: a search without letters or digits (such as `%`) is matched literally instead of listing every recipe.
- Removing the entry now also removes the studio and timer data.
- Setup: a token with a line break is reported as an authentication error.

## [0.11.0] - 2026-10-30

> [!WARNING]
> Kitchen timers: `notify.send_message` is now rejected as timer service, `notify.persistent_notification` is no longer offered, and names must be lowercase ASCII.

### Added

- Shopping list: items can be renamed and given a note or quantity, deleted, and ticked items cleared, with the same write permission as other shopping actions.
- Shopping list: renaming an item linked to a food turns it into a free text item, and offline edits that another device changed meanwhile show as conflicts.
- AI helpers: they also work with an Anthropic API key (Claude), and the provider follows the key.

### Changed

- Setup: entries are titled `Mealie Atelier Bridge · user@host`, and old generated titles are renamed once during the upgrade.
- Options: administrators are listed under the users allowed to change data, and selecting only administrators limits writing to them.

### Fixed

- Options: the saved Mealie token, USDA key and AI key are no longer sent to the browser; leave a key field empty to keep it, or use the remove switch.
- Shopping list: free text items added through the Bridge no longer get a forced quantity of 1, so Mealie shows no leading "1".
- Kitchen timers: canceling a finished timer now works, and notifications follow the Home Assistant language.
- Stability: a tablet with several cards no longer overloads Mealie, because at most six requests per entry run at once.
- Setup: a Mealie account can only be set up once, even when it is reachable under two addresses.

## [0.10.0] - 2026-10-29

> [!WARNING]
> Plain-text ingredient replacement is no longer available and is refused. Use the structured ingredient editor, which the experimental ingredient option enables.

First tagged release: recipe editing with backups, Smart Shopping Sync and per-user write permissions.

### Added

- Write permissions: limit who may change shopping lists and meal plans to selected users (empty means everyone, admins always, read-only mode wins).
- Recipe editing: ingredients with linked foods and units, steps, photos (JPEG, PNG, WebP, up to 10 MB). Foods and units are created only without an exact match.
- Recipe backups: each write saves a restorable backup first (newest 10 per recipe). If it cannot be saved, nothing is changed in Mealie.
- Smart Shopping Sync: copy or move a Mealie shopping list to a Home Assistant to-do list (5 rules max). Nothing runs before an admin confirms the first batch.
- Offline shopping: queued ticks and added items are replayed without duplicates, and a lost answer never adds the same item twice.
- Setup: re-authentication and reconfiguration work, and an entry cannot be switched to another Mealie account. Options have German and English help texts.

### Changed

- Removing the integration also deletes the shopping sync outbox, which holds item titles.

### Fixed

- Kitchen timers: finished timers are removed after two days and no longer block new timers for everyone.
- Photos: recipe photos, step images and the original-photo backup were cut off after about 64 KiB. Large photos now arrive whole.
- Errors: four error messages were shown in English to German users. All errors are now translated.

[Unreleased]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.16.0...HEAD
[0.16.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.15.0...v0.16.0
[0.15.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.14.1...v0.15.0
[0.14.1]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.14.0...v0.14.1
[0.14.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.13.1...v0.14.0
[0.13.1]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.13.0...v0.13.1
[0.13.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.8...v0.13.0
[0.12.8]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.7...v0.12.8
[0.12.7]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.6...v0.12.7
[0.12.6]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.5...v0.12.6
[0.12.5]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.4...v0.12.5
[0.12.4]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.3...v0.12.4
[0.12.3]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.2...v0.12.3
[0.12.2]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.1...v0.12.2
[0.12.1]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/mealie-atelier/mealie-atelier-bridge/releases/tag/v0.10.0
