# Security

How the Bridge handles your token, your permissions and your data.

- The Mealie token lives in the Home Assistant config entry and is only used server to server. It never reaches card YAML or the browser.
- The Bridge exposes an allowlist of WebSocket commands, not an open API proxy. Every write checks the Home Assistant user's grant and read-only mode on the server.
- Every edit to name, description, servings, ingredients, steps and photos is backed up first and can be restored from the editor. Saved nutrition values are not part of the backup.
- Diagnostics and the sync log never contain item text or tokens.

Found a vulnerability? Please report it privately, see the [security policy](../../.github/SECURITY.md).

---

Previous: [Smart Shopping Sync](../SMART_SHOPPING_SYNC.md) · [All chapters](../../README.md#guide) · [Deutsch](../guide.de.md) · Next: [Uninstall](uninstall.md)
