# Uninstall

Remove the Bridge and the cards cleanly.

1. Remove the Mealie Atelier cards from your dashboards first, because a leftover card shows **Configuration error**.
2. Delete the integration entry under **Settings → Devices & services**. This also deletes the recipe backups including cover photos, sync rules with waiting items, pantry and family data, the journal and the kitchen timers. If you removed an entry with Bridge 0.16.0 or older, its cover photos may still be in the folder `mealie_atelier/backups/` of your configuration. Delete that folder by hand only when no Bridge entry is left, because a current entry keeps its backups there too.
3. Uninstall the Bridge and the cards in the Marketplace or HACS. For a manual install, remove the cards resource and delete `custom_components/mealie_atelier` and the cards files.
4. Restart Home Assistant.

---

Previous: [Security](security.md) · [All chapters](../../README.md#guide) · [Deutsch](../guide.de.md) · Next: [FAQ](../FAQ.md)
