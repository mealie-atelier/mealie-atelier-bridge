<p align="center"><img width="112" alt="Mealie Atelier Bridge icon: a three-arch bridge on a seven-section plate" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/brand/icon-512.png"></p>

<h1 align="center">Mealie Atelier Bridge</h1>

<p align="center"><strong>The Home Assistant integration behind Mealie Atelier.</strong><br>It keeps your Mealie token on the server and gives the Atelier cards recipe editing with backups, per-user write grants, offline shopping and Smart Shopping Sync to any to-do list, such as Bring!.</p>

<p align="center"><b>English</b> · <a href="docs/guide.de.md">Deutsche Anleitung</a></p>

<p align="center">
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/mealie-atelier/mealie-atelier-bridge?style=flat-square&color=75465d"></a>
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/actions/workflows/validate.yml"><img alt="Validate" src="https://img.shields.io/github/actions/workflow/status/mealie-atelier/mealie-atelier-bridge/validate.yml?branch=main&style=flat-square&label=validate"></a>
<a href="https://hacs.xyz"><img alt="HACS Integration" src="https://img.shields.io/badge/HACS-Integration-41BDF5?style=flat-square"></a>
<img alt="Home Assistant 2026.10 or newer" src="https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5?style=flat-square">
<a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/mealie-atelier/mealie-atelier-bridge?style=flat-square"></a>
<a href="https://github.com/mealie-atelier/mealie-atelier-bridge/commits/main"><img alt="Last commit" src="https://img.shields.io/github/last-commit/mealie-atelier/mealie-atelier-bridge?style=flat-square&color=75465d"></a>
<br>
<a href="https://github.com/mealie-recipes/mealie"><img alt="Mealie 3.x" src="https://img.shields.io/badge/Mealie-3.x-E58325?style=flat-square"></a>
<img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white">
<a href="https://github.com/astral-sh/ruff"><img alt="Code style: Ruff" src="https://img.shields.io/badge/code%20style-ruff-D7FF64?style=flat-square"></a>
<img alt="Languages: German and English" src="https://img.shields.io/badge/languages-DE%20%C2%B7%20EN-555?style=flat-square">
<a href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img alt="Setup video, 30 minutes, German" src="https://img.shields.io/badge/video-30%20min-FF0000?style=flat-square&logo=youtube&logoColor=white"></a>
<a href="https://ko-fi.com/allesautomatisch"><img alt="Support on Ko-fi" src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?style=flat-square&logo=kofi&logoColor=white"></a>
<a href="https://www.youtube.com/@alles-automatisch/join"><img alt="Join the YouTube channel" src="https://img.shields.io/badge/YouTube-join-FF0000?style=flat-square&logo=youtube&logoColor=white"></a>
</p>

<p align="center">
<a href="https://mealie.alles-automatisch.de"><strong>Try the live demo</strong></a> ·
<a href="https://alles-automatisch.de/lernen/mealie-atelier-einrichten">Setup guide</a> ·
<a href="https://github.com/mealie-atelier/mealie-atelier-cards">Atelier Cards</a> ·
<a href="https://github.com/orgs/mealie-atelier/discussions">Discussions</a> ·
<a href="#videos">Videos</a>
</p>

<p align="center"><img width="900" alt="Mealie Atelier kitchen overview in a Home Assistant dashboard, light theme" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/screens/dashboard-light.webp"></p>

It connects Home Assistant to your own Mealie server. It does the server work for the Atelier Cards.

- **Your Mealie token stays on the server.** It never reaches card YAML or the browser.
- **Recipe editing with a safety net.** The editor backs up a recipe before it changes it.
- **You decide who may change what,** with per-user write grants and a read-only mode.
- **Shopping without reception.** Changes wait on the device and are replayed when you are back online.
- **Smart Shopping Sync** from a Mealie list to a Home Assistant to-do list such as Bring!.

<table align="center"><tr>
<td align="center" valign="top"><img width="440" alt="Setup form asking for the Mealie server URL and API token" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/setup.webp"><br><sub>Connect Mealie</sub></td>
<td align="center" valign="top"><img width="440" alt="Mealie Atelier Bridge on the Home Assistant integration page" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/integration.webp"><br><sub>The integration page</sub></td>
</tr><tr>
<td align="center" valign="top"><img width="440" alt="Shopping sync rule with its state and actions" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/sync-status.webp"><br><sub>Shopping sync at work</sub></td>
<td align="center" valign="top"><img width="440" alt="Sync rule editor with source list, destination list and copy or move mode" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-bridge/main/assets/screens/sync-setup.webp"><br><sub>A sync rule</sub></td>
</tr></table>

## What the Bridge adds

Home Assistant's built-in [Mealie integration](https://www.home-assistant.io/integrations/mealie/) already lets the cards browse recipes. The Bridge complements it and does not replace it.

| | Built-in Mealie integration | With the Bridge |
| --- | --- | --- |
| Recipes, search and cooking mode | ✓ | ✓ |
| Recipe and step photos | | ✓ |
| Shopping list and meal plan writes | basic | ✓ with per-user grants and offline replay |
| Recipe editor with backups and restore | | ✓ |
| Per-user write grants and read-only mode | | ✓ |
| Offline shopping that replays safely when you are back online | | ✓ |
| Typed shopping items such as "250 g pasta" split into amount, unit and food by Mealie's parser when the result accounts for every typed word | in its own to-do list | ✓ in the cards |
| Smart Shopping Sync to a to-do list | | ✓ |
| Shopping lists scaled to the servings you chose | | ✓ |
| Servings shared across the family in a cooking session | | ✓ |
| Cooking timers that notify after the browser closes | | ✓ |

## Install

You need Home Assistant 2026.10 or newer and a Mealie server that Home Assistant can reach (Mealie 3.x recommended, tested with v3.31). The Bridge and the cards are both in the default catalog (`hacs/default`), so you install them by search.

1. **Home Assistant Marketplace** (2026.11 and newer): open **Settings → Marketplace**, tab **Browse** (`/marketplace/browse`), search for **Mealie Atelier Bridge** and choose **Install**. In **HACS** (up to 2026.10) search for it and choose **Download**.
2. Do the same for **Mealie Atelier Cards**.
3. HACS and manual installs need a restart. The Marketplace usually does not: restart only for a repair or the **Restart required** notice, or if the integration is missing under **Add integration**.

[![Open the repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mealie-atelier&repository=mealie-atelier-bridge&category=integration)

Manual route: copy `custom_components/mealie_atelier` from the [latest release](https://github.com/mealie-atelier/mealie-atelier-bridge/releases/latest), see the [installation guide](docs/INSTALLATION.md).

## Quick start

1. **Create an API token** in Mealie: click your name, then **Manage Your API Tokens** ([if the tile is missing](docs/guide/configuration.md#setup-form)).
2. **Add the integration** and enter the token and the Mealie address (with port) that Home Assistant can reach.
3. **Add a card:** edit a dashboard and add a **Mealie Atelier** card. It finds the Bridge on its own.
4. **Make a Mealie backup** before you test recipe edits.

[![Add the integration to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=mealie_atelier)

## Guide

| Chapter | What you find there |
| --- | --- |
| [Installation](docs/INSTALLATION.md) | From download to first card |
| <a id="configuration-reference"></a>[Configuration](docs/guide/configuration.md) | Setup form and every option |
| <a id="smart-shopping-sync"></a>[Smart Shopping Sync](docs/SMART_SHOPPING_SYNC.md) | Rules, duplicates and guarantees |
| <a id="security"></a>[Security](docs/guide/security.md) | Token, permissions and backups |
| <a id="uninstall"></a>[Uninstall](docs/guide/uninstall.md) | Remove Bridge and cards |
| [FAQ](docs/FAQ.md) | Questions and answers |
| [WebSocket API](docs/WEBSOCKET_API.md) | Commands and error codes |

In German: [overview](https://alles-automatisch.de/lernen/mealie-atelier) and [troubleshooting](https://alles-automatisch.de/lernen/mealie-atelier-fehlerbehebung).

## Good to know

- **Security:** an allowlist of commands, every write checked on the server, no item text or tokens in diagnostics and sync log.
- **Nothing syncs before you confirm** the first batch of a rule.
- **Exactly-once delivery cannot be promised** for every to-do provider.
- **Removing the integration deletes** its recipe backups, sync rules, pantry and family data. Cover photo backups [stay on disk](docs/guide/uninstall.md).
- **Optional extras need your own key:** nutrition lookup (USDA, free) and the AI helpers (OpenAI or Anthropic, billed per request).

## Videos

The videos are in German, each with a written guide.

<table align="center"><tr>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=YHDY8Vc9wKk"><img width="280" alt="Video on YouTube, 30:23, German: Mealie Atelier einrichten" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-atelier-setup.webp"></a><br><sub><b>The Mealie Atelier walkthrough</b>: install, connect, set up every card · <a href="https://alles-automatisch.de/videos/mealie-atelier-home-assistant">written guide</a></sub></td>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=pcqunIQbKbs"><img width="280" alt="Video on YouTube, 23:40, German: Mealie selbst hosten: Rezepte, Essensplan, Home Assistant" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-mealie-hosting.webp"></a><br><sub><b>Mealie itself</b>: hosting it, importing recipes from a photo, the core integration · <a href="https://alles-automatisch.de/videos/mealie-rezeptverwaltung-home-assistant">written guide</a></sub></td>
<td align="center" valign="top" width="33%"><a href="https://www.youtube.com/watch?v=rS3B3l6ugLk"><img width="280" alt="Video on YouTube, 17:39, German: HACS Erweiterungen 2026: 5 Neuheiten direkt im Marketplace" src="https://raw.githubusercontent.com/mealie-atelier/mealie-atelier-cards/main/assets/videos/video-marketplace.webp"></a><br><sub><b>The Marketplace</b>: Mealie Atelier among five new extensions, installed and started · <a href="https://alles-automatisch.de/videos/marketplace-erweiterungen-home-assistant">written guide</a></sub></td>
</tr></table>

## Help and support

Ask in the [Discussions](https://github.com/orgs/mealie-atelier/discussions), report bugs in [Issues](https://github.com/mealie-atelier/mealie-atelier-bridge/issues) and vulnerabilities privately ([security policy](.github/SECURITY.md)). Changes are listed in the [changelog](CHANGELOG.md), development notes in [CONTRIBUTING.md](CONTRIBUTING.md).

Mealie Atelier is free and open source. To support it, [buy me a coffee on Ko-fi](https://ko-fi.com/allesautomatisch), [become a channel member](https://www.youtube.com/@alles-automatisch/join) star the repository or share your setup in [Show and tell](https://github.com/orgs/mealie-atelier/discussions/categories/show-and-tell).

## License

[MIT](LICENSE). Mealie Atelier is an unofficial companion and is not affiliated with Mealie or Home Assistant.

<p align="center"><sub>Made with love by Daniel Boberg · <a href="https://alles-automatisch.de">alles-automatisch.de</a></sub></p>
