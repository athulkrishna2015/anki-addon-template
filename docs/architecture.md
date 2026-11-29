# Architecture

## Module map

```
anki / aqt
   │  addonManager (config + meta), gui_hooks, anki.hooks
   ▼
addon/
   __init__.py   -> calls main.init() at import time
   main.py       -> registers hooks, config callbacks and the Config action
   config.py     -> typed, cached, validated config (no aqt at module level)
   constants.py  -> names, config keys, DEFAULTS (single source of truth)
   logging.py    -> rotating file log + in-memory ring (no aqt at module level)
   ui.py         -> QDialog with Settings and Logs tabs
```

## Bootstrap sequence

1. Anki imports `addon/__init__.py` when the profile is loaded.
2. `__init__.py` calls `main.init()`.
3. `init()` appends callbacks to `gui_hooks`, registers the legacy
   `showQuestion` hook, wires `setConfigUpdatedAction`, and installs the
   Config button action from `ui.py`.
4. `config.get_settings()` lazily merges defaults with user overrides and
   caches a frozen `Settings` object.
5. When the user saves in the dialog, `save_config()` writes `meta.json`,
   `refresh_settings()` invalidates the cache, and the `setConfigUpdatedAction`
   callback applies the change immediately.

## Data flow (example demo hook)

```
showQuestion / profile_did_open
        │
        ▼
get_settings()  ── cache hit ──► Settings(enabled, greeting, max_items)
        │
        ├─ enabled == False ──► return (no work)
        ▼
log(...)  ──► rotating file (user_files/my_addon.log) + in-memory ring
        │
        ▼
Logs tab renders snapshot()
```

## Anki APIs used

| API | Purpose |
|-----|---------|
| `mw.addonManager.getConfig / writeConfig` | read / persist config |
| `mw.addonManager.setConfigAction` | point the Config button at `open_settings` |
| `mw.addonManager.setConfigUpdatedAction` | re-read config after an edit |
| `mw.addonManager.addonMeta / writeAddonMeta` | add-on metadata (supporter flags, etc.) |
| `aqt.gui_hooks.profile_did_open` | profile-load callback |
| `anki.hooks.addHook("showQuestion", ...)` | legacy reviewer callback |
| `aqt.qt` widgets | settings dialog |
| `user_files/` | Anki-preserved folder for logs and state |

## Why `__name__` matters

Anki imports the add-on under the folder name in `addons21` — the numeric
AnkiWeb ID in production, or your `_dev` symlink name in development. Metadata
and config calls must use `__name__.split(".")[0]` (as the template does) so
the same code works in both places. See [setup.md](setup.md#the-numeric-id-caveat).

## Packaging boundary

Only `addon/` is zipped, with `addon/__init__.py` at the archive root. Anything
else in the repository (docs, tests, scripts, `.git`) is not shipped. Runtime
state and caches are filtered by `.gitignore` rules plus a short hard-coded
deny-list in `make_ankiaddon.py`. See [packaging.md](packaging.md).
