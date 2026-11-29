# Configuration reference

## How Anki stores config

Anki merges two files for you:

| File | Role |
|------|------|
| `addon/config.json` | Shipped defaults. Included in the `.ankiaddon`. |
| `addon/meta.json` | Per-user overrides written by Anki. **Never commit or ship it.** |

`mw.addonManager.getConfig(package)` returns the merged dictionary,
`writeConfig(package, cfg)` writes the user overrides. `config.py` wraps both
and caches a typed `Settings` object for hot paths.

`addon/config.md` is a short human-readable reference that Anki displays in the
built-in config editor. Keep it in sync with `config.json`.

## Shipped defaults (`addon/config.json`)

```json
{
  "enabled": true,
  "greeting": "Hello from My Addon",
  "max_items": 5
}
```

## Keys

### `enabled` — boolean, default `true`

Turns the example hook behaviour on and off without disabling the add-on.
Accepts `true/false`, `1/0` and common string forms (`"yes"`, `"off"`).

### `greeting` — string, default `"Hello from My Addon"`

Example text. Replace it with a real option as you build your add-on.

### `max_items` — integer, default `5`

Example numeric option. Clamped to `0..50`; invalid values fall back to `5`.

## Validation rules

`config.py` never trusts raw JSON:

- Unknown / stale keys are harmless; `ensure_defaults()` back-fills every
  missing key and persists once.
- Booleans accept native bools, numbers and strings.
- Integers are clamped to a safe range.
- Strings fall back to the declared default when the wrong type is supplied.

## Changing settings

- **Recommended:** **Tools → Add-ons → My Addon → Config** → Settings tab →
  Save. The dialog writes the full dict and calls `refresh_settings()`, so the
  change applies immediately.
- **Manually:** View Files → `meta.json` → edit the `"config"` object. Do not
  use underscore-prefixed keys.

## Adding a new option

1. Add a key constant and its default to `addon/constants.py` (`DEFAULTS`).
2. Mirror it in `addon/config.json`.
3. Add a field to the `Settings` dataclass and a coercion line in `get_settings()`.
4. Add a widget to `SettingsTab` in `addon/ui.py` and include it in `values()`.
5. Document it in `addon/config.md` and this file.
