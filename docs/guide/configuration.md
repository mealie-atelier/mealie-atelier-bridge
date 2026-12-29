# Configuration

The setup form and the options of the Bridge. Step by step it is all in the [installation guide](../INSTALLATION.md).

## Setup form

| Field | Meaning |
| --- | --- |
| Mealie server URL | The direct address Home Assistant can reach, with `http://` or `https://` and the port. No `/login` or `/api` path, no ingress URL, no credentials in the URL. |
| Mealie API token | Click your name at the top of the Mealie sidebar. On the profile page, open **Manage Your API Tokens** in the **API Tokens** tile. If the tile is missing, turn on **Show advanced features (API Keys, Webhooks, and Data Management)** under **Manage User Profile**. Stored in the Home Assistant config entry and never sent to the browser. |
| Verify TLS certificate | On by default. Turn it off only on a trusted private network with a self-signed certificate. |

## Options

**Settings → Devices & services → Mealie Atelier Bridge → Configure**

| Option | Meaning |
| --- | --- |
| Read-only mode | Blocks all changes to recipes, meal plans, shopping lists, kitchen timers, the journal and pantry and family data. It wins over every write grant. |
| Users allowed to change data | Limits changes to shopping lists, meal plan, ratings, favorites, pantry and family data and the control of sync rules to the chosen Home Assistant users. Empty means every user. Administrators can always write. Selecting only administrators limits writing to them. Recipe editing stays admin only. |
| Structured ingredient editing | Lets administrators edit ingredients with linked foods and units. A backup is saved before every change. |
| USDA FoodData Central API key | Optional. Free key for nutrition lookup. Leave the field empty to keep a saved key, or enable "Remove the saved USDA key" to delete it. |
| AI API key (OpenAI or Anthropic) | Optional. Turns on the AI helpers: food search suggestions, ingredient substitutes and the recipe check. A key starting with `sk-ant-` uses Anthropic Claude, any other key uses OpenAI. Leave the field empty to keep a saved key, or enable "Remove the saved AI key" to turn the helpers off. |
| Timer notification service | Optional. A notify service such as `notify.mobile_app_your_phone` that gets a push message when a kitchen timer ends. |

## Changing the address or token

Re-authentication and **Reconfigure** are available from the integration page.

---

Previous: [Installation](../INSTALLATION.md) · [All chapters](../../README.md#guide) · [Deutsch](../guide.de.md) · Next: [Smart Shopping Sync](../SMART_SHOPPING_SYNC.md)
