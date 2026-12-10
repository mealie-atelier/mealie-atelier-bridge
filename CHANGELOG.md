# Changelog

All notable changes to the Mealie Atelier Bridge are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

## [0.14.0] - 2026-12-10

### Added

- Typed shopping items sent with `parse: true` (Cards 0.14 and newer) are split into amount, unit and food by Mealie's ingredient parser (`nlp`, never OpenAI). The Bridge takes the result only when it accounts for the whole line: the food and any unit exist in Mealie, the food is typed in full ("Eis" never becomes "Reis", "Kohl" never "Rotkohl"), every number is the amount, nothing is ambiguous ("2-3", "3 x 250 g", "3,5%", "oder") and no part is below a confidence of 0.7. Words set apart after a comma, in parentheses or before the amount become the note, German decimal commas are sent as points, and the food's label is carried over. Calibrated on 581 real answers of Mealie 3.31 in German and English: 347 of the 392 lines with a correct reading come through and none is read wrong (an average confidence of 0.98, Home Assistant's rule, takes 233 and reads 9 wrong). The calibration cases ship in the test fixture shared with the standalone web app. Otherwise, on a parser error or a timeout (4 s), or when Mealie rejects the structured item with 400 or 422, the item is added exactly as typed. Adds replayed from the offline queue never parse. Every `shopping_add` result carries `parsed` (`true` or `false`) ([mealie-atelier-cards#7](https://github.com/mealie-atelier/mealie-atelier-cards/issues/7)).

### Fixed

- Offline replay: a tick on a shopping item that was deleted in Mealie meanwhile answers `shopping_item_not_found`, like an edit already did, instead of a generic Mealie 404. The cards show it as a conflict the user can discard instead of resending it on every replay.

## [0.13.1] - 2026-11-29

### Fixed

- A Mealie 403 (Mealie 3.30 and later refuses new foods and units for users without the organize permission) is no longer reported as a rejected token: commands answer `mealie_forbidden`, with a text that names the missing Mealie permission, and no re-authentication starts. A 401 still answers `mealie_auth` and still starts re-authentication.

### Changed

- Studio commands answer a missing or unavailable entry with `entry_not_found`, `entry_reauth` or `entry_unavailable` like every other command, and `unauthorized`, `conflict` and `invalid_request` errors carry their translation key.
- Diagnostics redact the list of Home Assistant users with write access.
- A config entry stored by a newer version of the Bridge is refused instead of loaded with an unknown data shape.
- Removing the entry no longer reads the recipe backup store before deleting it; the store keys live in `const.py`.
- The README, the installation guide and the FAQ no longer describe a catalog fallback: search is the way, manual installation stays.
- Dev: the tests use `pytest-homeassistant` (Home Assistant 2026.11.3), which also runs on 2026.12.0b2. An existing checkout needs `uv sync --all-groups` once: `uv run` keeps the old `pytest-homeassistant-custom-component` installed, and its plugin breaks the run (`httpx was already imported`).

## [0.13.0] - 2026-11-12

### Added

- Scaled shopping: the `mutate` action `shopping_from_recipe` accepts an optional `scale` (greater than 0, at most 100) and adds the recipe's ingredients multiplied by it. This enables the servings scaler in the cards: the shopping list gets the amounts for the servings chosen in the recipe dialog. Requests without `scale` are unchanged. Status advertises it as the `recipe_scale` feature.
- Shared servings: a cooking session can carry `servings` and `servingsBase` (`session_start`, new studio action `session_servings`). The cards use it to share the chosen servings with the family in cook mode. Status advertises it as the `session_servings` feature.

## [0.12.8] - 2026-11-09

### Added

- Favorites and ratings: the Bridge reads and sets the signed-in Mealie user's own rating and favorite flag for a recipe, and the status response advertises it as the `recipe_feedback` feature.
- Meal plan: the `mutate` action `mealplan_move` moves a meal plan entry to another day (payload `entry_id`, `date`) with the same write permission as `mealplan_delete`, and the status response advertises it as the `mealplan_move` feature.

### Changed

- Docs: the README, the installation guide and the FAQ say that the Bridge and the cards are both listed in the default catalog and install by search, with adding by link as the fallback while a new entry has not reached your Home Assistant yet.

## [0.12.7] - 2026-11-03

### Fixed

- Recipe backups: saving, restoring and photo changes no longer touch the disk on Home Assistant's event loop to check a backup photo's path, so they do not stall Home Assistant on slow storage such as SD cards.
- Photo uploads: the checksum is computed chunk by chunk, so the last chunk of a 10 MB photo no longer hashes the whole photo on the event loop.

## [0.12.6] - 2026-11-02

### Fixed

- Smart shopping sync: pointing a rule at another list no longer shows the old list's last delivery.
- Smart shopping sync: a rule whose name was left empty keeps a name that follows its lists, so it updates when you point the rule at another list.
- Smart shopping sync: for rules that send automatically, items waiting to be sent go out after Home Assistant restarts or the integration reloads, instead of waiting for the next change.

## [0.12.5] - 2026-11-02

### Fixed

- Smart shopping sync: ticking a sent item in Mealie no longer marks it "Changed after send" with a resend button. Editing it still does.
- Smart shopping sync: pointing a rule at another source or destination clears the old "list missing" notice and the last run outcome.
- Setup, reauthentication and options: the token hint now names Mealie's real path ("Manage Your API Tokens" in the "API Tokens" tile of your profile), as do the README and installation guide.

### Added

- Smart shopping sync: each rule stores the destination list's name, so the cards can still name a list that was deleted in Home Assistant.

## [0.12.4] - 2026-11-02

### Fixed

- A recipe import that Mealie rejects (for example an address without a readable recipe) now shows the "This URL could not be imported" hint instead of "Mealie is unreachable", and diagnostics downloads no longer reveal the timer notification service name.

## [0.12.3] - 2026-11-01

### Fixed

- A malformed address such as `http://[::1` when adding or reconfiguring the integration now shows the "Enter a valid Mealie URL" error in the form instead of an "Unknown error occurred" message.

## [0.12.2] - 2026-11-01

### Fixed

- Reconfigure with a token from a different Mealie account keeps the form open with an error, like re-authentication. A user name and password typed into the address are no longer shown again after an error, neither when adding nor when reconfiguring the integration.

## [0.12.1] - 2026-11-01

### Fixed

- The saved USDA key help now says how to remove the key, like the AI key help. Re-authentication with a token from a different Mealie account shows an error in the form instead of ending the flow, so the Reconfigure button and repair stay. The German checkboxes for a saved key say "entfernen" like their help text.
- Options key help no longer prints raw ✓/✗ glyphs inside the sentence (the help text states in words whether a key is saved), the re-authentication token help adds only new information, and the USDA and AI key help no longer tells you to leave the field empty to keep a key when none is saved or points to a remove option that only appears once a key is saved.
- Smart Shopping Sync: items waiting for an unavailable destination go out on their own once it is reachable again, with a few timed retries as a fallback, and are retried again after a Home Assistant restart instead of staying at "waiting" until the next manual send.
- Nutrition lab: the food search prefills only the food name for lines such as "2 EL Zucker" or "1 Ei", without the leading quantity and unit.
- Recipe editor: fractional servings such as 2.5 save again, and saving other servings from the card also updates the yield text and its quantity in Mealie, so "2,5 Portionen" becomes "3,5 Portionen". A range such as "2-3 Portionen" and other yield texts stay as they are.
- Recipe editor: a yield text without a decimal separator gets a decimal comma in German, so "4 Portionen" becomes "2,5 Portionen" at 2.5 servings. English keeps the point.
- Setup: a failed start of the Bridge no longer leaves the periodic token check running.
- Smart Shopping Sync: a destination list that has no state in Home Assistant reports "not found" instead of "unsupported", also when it is still in the entity registry.
- Smart Shopping Sync: a run that leaves nothing pending cancels the scheduled follow-up run and clears the next run time.
- Setup: an address without `http://` or `https://` gets an error that names the scheme instead of talking about spaces. Spaces in the address keep their own error.
- The help link in every setup, options and re-authentication dialog opens the setup guide instead of the GitHub readme.
- The connection address in the options and re-authentication text is plain text without `http://` or `https://`, so it wraps cleanly and Home Assistant no longer turns it into a link.
- A Mealie token revoked while Home Assistant runs starts re-authentication from any rejected call, including the background sync, and a periodic check catches it even when nobody opens a card.
- Smart Shopping Sync: "Send again" starts a run, a run that only skipped duplicates reports "nothing to send", items beyond the first 50 are sent in follow-up passes, an empty first batch activates the rule, read-only mode stops automatic runs, an unavailable or removed destination keeps counting the waiting items and names the problem, and changed items carry their current Mealie text.
- Setup and options: a pasted address drops its query and fragment, credentials or spaces in the address get a clear error, an unknown connection reports "entry not found", the options show whether a USDA or AI key is saved, and the version history records combined edits of basics and steps.
- Kitchen timer notifications use the language the card sent with the timer, falling back to the Home Assistant language. Default sync rule names are shortened per list name with an ellipsis and keep the destination.
- The options and re-authentication text names the connection once: "Settings for admin@mealie:9000" instead of repeating the host in parentheses. A renamed connection still shows its address.
- The setup dialog titles "Reconfigure Bridge" and "Re-authenticate Bridge" are short enough to stay on one line on a phone.
- German texts: re-authentication uses one wording ("neu anmelden") in the dialog title, the success message and the error text.
- German texts: the read-only help says "aber", and the setup description keeps its "replaces nothing" half sentence without a comma before "und".
- Smart Shopping Sync: the preview sample skips duplicates that would not be sent, and shows no sample when everything is skipped.
- German texts: the re-authentication success message reads "Die erneute Anmeldung war erfolgreich."
- Docs: the guides, screenshots and capture scripts match the current screens and setup steps.

## [0.12.0] - 2026-10-31

### Added

- New error codes `entry_reauth` (Mealie rejected the saved token) and `entry_unavailable` (Mealie cannot be reached and Home Assistant is retrying), so cards tell these entries apart from a missing setup (`not_configured`). A command without `entry_id` gets them too when exactly one entry exists.
- New error codes `sync_source_gone` and `sync_source_checked`: Send again is refused for a Smart Shopping Sync item that no longer exists in Mealie or is ticked off there. The item stays under review, and an edited item shows its new text in the waiting list.
- A sync rule whose source list was deleted in Mealie reports the outcome `source_missing` instead of looking like a healthy empty rule.
- `mealie_atelier/recipe_backups` entries carry `ingredient_count` and `step_count` (null for old backups), so cards can localize the backup summary. `summary` stays an English fallback.
- `recipe_update` accepts step objects and merges them by step id.
- `docs/WEBSOCKET_API.md` lists every allowlisted command with its access level.

### Changed

- Generated entry titles are shorter (`user@host`), which supersedes the `Mealie Atelier Bridge · user@host` title of 0.11.0. The server host is lower-cased.
- The setup connection check gives up after 10 seconds instead of 25.
- `recipe_update` skips the backup and the write when nothing changed.
- Resuming a paused sync rule catches up items that were added during the pause.
- Items sent under Copy stay open in Mealie when the rule later switches to Move.
- Sync run results count only delivered items, not skipped duplicates.
- The re-authentication form names the account, and the read-only mode help lists everything it blocks.
- `notify.persistent_notification` is refused as the timer notification service.
- German texts use "Schlüssel" for credentials, and the setup intro reads the same in both languages. The backup failure wording matches the cards.
- The install docs name Settings, Marketplace and its route.

### Fixed

- A recipe search without letters or digits (such as `%`) is matched literally instead of listing every recipe. Mealie turns every punctuation character into a space, so searches with letters and characters such as `_`, `<`, `>` or `%` go to Mealie unchanged. The literal search reads at most 3000 recipes (50 pages) and logs a warning when it stops there.
- The studio and timer stores are removed together with the entry.
- A token with a line break is reported as an authentication error.

## [0.11.0] - 2026-10-30

### Added

- Shopping list editing. The mutate command accepts `shopping_update` (rename, note and quantity; a rename of an item linked to a food turns it into a free text item, and an empty note removes the note), `shopping_delete` and `shopping_clear_checked`, behind the same write permission as the other shopping actions. The offline replay ledger accepts the same three actions: an update is compared with the value the user saw (`expected_name`, `expected_note`, `expected_quantity`, each optional: without it the edit wins) and becomes a conflict when another device changed it, a delete of an item that is already gone counts as done (online and offline), and an offline clear must name the ticked item IDs the user saw and becomes a conflict when another device ticked or unticked an item meanwhile. None of them is ever blocked as a possible duplicate after a crash. A new error code `shopping_item_not_found` reports an update of an item that no longer exists, online and offline. The status payload advertises `features.shopping_edit`.
- Free text shopping items added through the Bridge no longer get a forced quantity of 1, so Mealie shows the text without a leading "1". The cards send the values the user saw (`expected_name`, `expected_note`, `expected_quantity`, `expected_ids`) with queued offline edits, and the Bridge checks them when present.
- Each status entry carries `ai_enabled` and `ai_provider` (`openai`, `anthropic` or `none`). The WebSocket contract with every error code is documented in `docs/WEBSOCKET_API.md`.
- The AI helpers also work with an Anthropic API key (Claude); the provider follows the key.

### Fixed

- The README screenshots (setup, integration page, Smart Shopping Sync status and the complete rule editor) are recaptured from the current release with fictional data; the capture scripts live in `tests/live/`.
- Install docs match Home Assistant 2026.11 (Marketplace "Add from link" with GitHub login, manual resource under Dashboards, "By card" tab, editor wording), name Mealie 3.x as recommended and gain an uninstall section. The Smart Shopping Sync doc uses the UI policy names. The comparison table no longer claims the built-in integration cannot write. README screenshot pairs fit GitHub's column width.
- Consistent German and English copy: "das Token", "Benachrichtigungsdienst", the Mealie page name "API-Token" and "die Mealie Atelier Bridge".
- Canceling a kitchen timer that already finished or is being delivered succeeds instead of failing, so the card can remove it. The error code `timer_dispatched` is therefore never raised.
- Kitchen timer notifications follow the Home Assistant language (German or English).
- `notify.persistent_notification` is no longer offered as the timer notification service and no longer creates a second notification. `notify.send_message` is rejected, because it can never deliver.
- Translated validation errors (too many timers, foreign timer, recipe changed, protected nutrition values, AI not configured) reach the card with their own error code instead of `invalid_request`.
- A refused USDA FoodData Central key is reported as `usda_key_invalid` (and an exhausted rate limit as `usda_rate_limited`) instead of a Mealie error.
- AI alternatives and the AI recipe review answer in the requested language (optional `language` field, else the Home Assistant language) with a matching disclaimer. The status lists `features.ai` so cards can hide the AI review without a key.
- The photo size limit reads 10 MB in all Bridge messages, like the cards.
- The security policy, the sponsor links and the Show and tell link point to the right targets. The brand README names the artwork source and the font license. The social preview mark is complete. The changelog links its version headings.
- A Mealie account can only be set up once, even when it is reachable under two addresses. Existing entries are migrated to an account based id.
- Existing entries with the old generated title are renamed during the upgrade, and reconfiguring the address renames a generated title too. The rename happens once, only for entries migrated from the old version, and only for the exact generated title, so a title you choose yourself stays. Stored write lists are left as they are.
- Entries are titled `Mealie Atelier Bridge · user@host`, so several servers stay distinguishable. The setup dialogs use the same product name.
- A pasted browser address such as `/login`, `/api` or `/g/home` is cut back to the server address. A port above 65535 is reported as an invalid address.
- Reconfigure and the options no longer send the saved Mealie token, USDA key or AI key to the browser. Leave a key field empty to keep it, or use the new remove switch.
- Administrators are listed under the users allowed to change data. The help text explains that a selection restricts everyone else, and that selecting only administrators limits writing to administrators.
- The reconfigure step shows the port 9090 hint for the Mealie Home Assistant app, and the example address uses port 9925.
- The setup retry message names only the HTTP status or error type, instead of mixing English text into the German message.
- The Mealie token, the USDA key and the AI key are entered in masked password fields.
- The timer notify service only accepts lowercase ASCII names such as `notify.mobile_app_pixel`.
- The example address in the URL help text is shown as code, so Home Assistant no longer turns it into a link.
- AI failures show their own message instead of claiming Mealie is unreachable.
- `mealie_atelier/status` accepts the `entry_id` that a card bound to one entry sends, instead of rejecting the request.
- The sign-up links in the options are passed as description placeholders, because hassfest rejects URLs inside translations.
- At most six requests per entry reach Mealie at the same time. Mealie stops answering for good once about 30 arrive at once, which a tablet with several cards could trigger.

### Changed

- The German copy says "Backup" (like the cards and Home Assistant) instead of "Sicherung".
- New Home Assistant brand icons and logos (the Week Dial bridge mark), in light and dark variants, at normal and 2x size. They replace the photo icon.
- Live tests: `sync_live.py` can target a dedicated Bring! list (`SYNC_TODO`) and passed all 30 checks against one (Mealie v3.29.0, Home Assistant 2026.11.0b0). `capture_sync.py` records the sync setup for the guide. It writes only to the list named `SYNC_TEST_LIST` (default "Mealie Atelier") and fails if an account address would be visible.
- The options explain what the USDA FoodData Central key and the OpenAI or Anthropic key are for, what is lost without them and where to get them, with links.

## [0.10.0] - 2026-10-29

### Added

- Per-user write grants. A new option limits who may change shopping lists and meal plans to selected Home Assistant users. An empty selection keeps the old behavior for everyone, administrators always can, and read-only mode still wins over any grant. Recipe management stays admin only. Journal entries and kitchen timers are personal and are blocked only by read-only mode. Every mutating command passes the same permission gate, and the status payload reports the permissions of the calling user.
- Structured recipe editing backend: ingredients with linked foods and units, recipe basics (name, description, servings), steps, cover photo, step photos and restore. Food and unit search creates a new entry only when no exact match exists.
- Recipe backups. Before every recipe write the Bridge saves a snapshot in Home Assistant storage (newest 10 per recipe, up to 200 recipes, the newest 3 cover photos as private files). If the snapshot cannot be saved, nothing is changed in Mealie. Backups can be listed and restored, and they are deleted when the integration is removed.
- Photo uploads in ordered chunks with size, checksum and file type checks (JPEG, PNG or WebP, at most 10 MB).
- Smart Shopping Sync. One Mealie shopping list can be copied or moved to a Home Assistant to-do list. The sync uses Home Assistant's generic to-do entity contract, so a provider that supports adding items should work. It keeps a persisted outbox per rule, checks an item off in Mealie (move mode) only after the destination accepted it, reconciles timeouts against the destination before sending again, flags edits made after sending as conflicts, and never runs automatically before an administrator confirmed the first batch. At most 5 rules, with pause, resume, run, retry and conflict handling. Diagnostics contain counts only. See [Smart Shopping Sync](docs/SMART_SHOPPING_SYNC.md).
- Offline replay ledger for the offline shopping queue of the cards (`mealie_atelier/offline_replay`). Queued toggles and adds are replayed idempotently: the operation is persisted before the Mealie write, conflicts with changes made elsewhere are detected, and a possibly sent add is never posted twice. The status payload advertises `features.offline_queue`.
- Config flow steps for re-authentication and reconfiguration, with a guard against switching an entry to a different Mealie account. Every option has a label and a help text, in German and English.
- Diagnostics with redacted credentials and counts instead of content.
- Marketplace readiness: brand folder with Marketplace-sized icons (`icon.png` 256 px, `icon@2x.png` 512 px), a complete `manifest.json` (dependencies, documentation, issue tracker, category) and a `validate.yml` workflow that runs the HACS action and hassfest.
- A disposable live acceptance rig in `tests/live/` that starts Mealie and Home Assistant in Docker, seeds fictional demo recipes and runs a smoke test and a browser test of the cards.
- A local development environment with `uv`, a pinned lock file and a `.githooks/pre-commit` hook that runs Ruff and the tests.

### Changed

- The integration stores its state on `entry.runtime_data` and uses translated exceptions, in line with current Home Assistant conventions.
- The option for experimental ingredient editing now enables the structured ingredient editor. Plain-text ingredient replacement is no longer available and is refused with `use_structured_editor`.
- Removing the integration also deletes the shopping sync outbox, which holds item titles.
- Documentation (FAQ, installation guide, contributing notes) was brought up to date.

### Fixed

- Kitchen timers: finished timers are removed after two days and only active timers count against the global cap of 300, so stored finished timers can no longer block new ones for everyone. Each user may also have at most 20 active timers.
- Photo proxy: recipe photos, step images and the original-photo backup were cut off at the first network chunk (about 64 KiB). Bodies are now read until the end or the size limit, so large photos arrive whole.
- Four contract error codes (`invalid_request`, `mealie_auth`, `mealie_error`, `conflict`) had no translated message, so German users saw raw English. Every contract error code is now translated.
- Invalid recipe update payloads are rejected before a backup is taken, so they cannot push real restore points out of the ten slots.
- Setup loads the backup store before starting timers and sync, so a failed setup leaves nothing running. Timers and background sync passes shut down cleanly on unload.
- Offline ledger: the record of an operation in hand is no longer pruned when the ledger is full, a completed add expires only by age, open records are bounded, and a stored operation without an action no longer breaks pruning. A lost answer therefore cannot make the same add reach Mealie twice.

## Earlier history

Before 0.10.0 the repository was an unreleased developer preview with no tagged versions. It contained the initial import of the Bridge source (secure server-side Mealie access, WebSocket commands for recipes, meal plans, shopping lists, nutrition, cooking sessions and timers, optional read-only mode, German and English setup translations), the pasta and tomatoes brand artwork, security and support links, and the first FAQ.

[Unreleased]: https://github.com/mealie-atelier/mealie-atelier-bridge/compare/v0.14.0...HEAD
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
