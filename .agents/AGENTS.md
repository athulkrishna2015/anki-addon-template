# Conventions for this repository

## Layout

- `addon/` is the Anki payload. It is the folder that gets symlinked and zipped;
  `addon/__init__.py` must stay at the archive root.
- Everything else (docs, tests, `bump.py`, `make_ankiaddon.py`, `scaffold.py`,
  workflows) is repository tooling and is never shipped.

## Code rules

1. `addon/__init__.py` only calls `main.init()`. Put hooks and behaviour in
   `main.py`.
2. Keep `config.py` and `logging.py` import-safe outside Anki: no module-level
   `aqt` imports. `main.py` and `ui.py` may import Anki freely.
3. Config keys/defaults live once in `addon/constants.py`; mirror them in
   `config.json`, `config.md` and `docs/configuration.md`.
4. Coerce and clamp every config value in `config.py`; cache a typed `Settings`
   and call `refresh_settings()` on updates.
5. Use `__name__.split(".")[0]` (or `addonManager.addonFromModule(__name__)`)
   for metadata/config calls — works both under a numeric AnkiWeb folder and
   under a `_dev` symlink.
6. Wrap optional Anki APIs in `try/except`; support `aqt.gui_hooks` and, where
   needed, legacy `anki.hooks.addHook`.
7. One widget per file as the UI grows; `ui.py` wires tabs together.
8. Defer UI work with `QTimer.singleShot` after `profile_did_open` so startup
   is not slowed.
9. Support tab and post-update welcome: `update_welcome.py` marks
   `last_seen_version` in `meta.json` and respects `supporter_opt_out`.

## Never commit or ship

`addon/meta.json`, `addon/user_files/`, `addon/*.log`, `addon/.tmp-*.json`,
`__pycache__/`, `*.pyc`, and built `*.ankiaddon` / `*.zip` files.

## Commands

```bash
python3 -m unittest discover -s tests
python3 bump.py [major|minor|patch|X.Y.Z]
python3 make_ankiaddon.py [X.Y.Z] [--clean]
python3 scaffold.py DEST --name "..." --package ... --id ...
```

## Release

Tag `vX.Y.Z` and push; `.github/workflows/release.yml` runs tests, builds the
package, attaches it to the GitHub release and uploads to AnkiWeb. Keep
`README.md` below 65 535 bytes (it becomes the AnkiWeb description). Use the
`dry_run` workflow input to rehearse.
