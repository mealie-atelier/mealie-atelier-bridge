# Uninstall

Remove the Bridge and the cards cleanly.

1. Remove the Mealie Atelier cards from your dashboards first, because a leftover card shows **Configuration error**.
2. Delete the integration entry under **Settings → Devices & services**. This also deletes the recipe backups, sync rules with waiting items, pantry and family data, the journal and the kitchen timers. Backed up cover photos stay in the folder `mealie_atelier/backups/` of your configuration: delete it by hand.
3. Uninstall the Bridge and the cards in the Marketplace or HACS. For a manual install, remove the cards resource and delete `custom_components/mealie_atelier` and the cards files.
4. Restart Home Assistant.

---

Previous: [Security](security.md) · [All chapters](../../README.md#guide) · [Deutsch](../guide.de.md) · Next: [FAQ](../FAQ.md)
