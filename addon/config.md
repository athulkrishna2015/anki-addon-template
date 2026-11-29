# My Addon — Configuration

Anki shows this file in **Tools → Add-ons → My Addon → Config**. The values
are the shipped defaults; your edits live in Anki's `meta.json` and are merged
on top of these defaults automatically.

- `enabled` (bool, default `true`) — turn the add-on's hook behaviour on/off
  without disabling the add-on itself.
- `greeting` (string, default `"Hello from My Addon"`) — example text used by
  the demo hook.
- `max_items` (int, default `5`) — example numeric option, clamped to `0..50`.

Prefer the **Config** dialog (Settings tab) over editing raw JSON. See
[`docs/configuration.md`](../docs/configuration.md) in the repository for the
full reference and validation rules.
