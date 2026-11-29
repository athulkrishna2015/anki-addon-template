# My Addon — Anki Add-on Template

A batteries-included starting point for Anki 2.1 add-ons, modelled on the
**AI-Hints** add-on's structure and conventions (the most up-to-date reference
in this workspace).

It gives you:

| Piece | What it is |
|-------|------------|
| `addon/` | The real add-on: startup, `config_io.py`, `logger.py`, `config_ui/` tabs, hooks, `manifest.json` |
| `bump.py` | Version bumping (`major` / `minor` / `patch`) keeping `VERSION` + `manifest.json` in sync |
| `make_ankiaddon.py` | Builds a timestamped `.ankiaddon` ZIP from `addon/` |
| `scaffold.py` | Turns this template into a fresh, standalone project in one command |
| `docs/` | Setup, development, configuration, architecture, storage/logs, packaging, AnkiWeb, testing |
| `tests/` | Import-safe unit tests with `aqt`/`anki` stubs |
| `.github/workflows/` | `ci.yml` (tests/build) and `release.yml` (draft-gated publish to AnkiWeb) |

## Start a new add-on

```bash
python3 scaffold.py ~/projects/my-addon \
    --name "My Addon" \
    --package my_addon \
    --id 1234567890        # AnkiWeb id; use 1234567890 until you have one \
    --owner your-name      # GitHub owner used in the support URL
cd ~/projects/my-addon
git init && git add . && git commit -m "Initial add-on"
```

`scaffold.py` replaces the placeholders `My Addon`, `My_Addon`, `my_addon`,
`my-addon`, `1234567890`, `0.1.0` and `your-name` in every text file (including
`scaffold.py` itself, which is copied so the generated test suite still runs).
The template folder is never modified, and runtime `meta.json*` files are never
copied.

## Included UX patterns

- **Config dialog** (General / Logs / Support tabs) wired to the native
  **Config** button, with immediate apply via `setConfigUpdatedAction`.
- **Post-update welcome**: `config_ui/main_dialog.py` opens the dialog on the
  **Support** tab once per version, tracked in `meta.json` and suppressed by
  `supporter_opt_out`.
- **Logs tab reference**: profile-scoped rotating log, level/search filters,
  background streaming via `mw.taskman`, copy/clear/open-folder actions.
- **Defensive bootstrap** showing modern `gui_hooks` and legacy `addHook`, plus
  merge-safe config writes and an import-safe, testable layout.
- All callbacks are deliberately minimal **showcase code** — replace them in
  your generated project.

## Develop locally (symlink)

Point Anki at the live `addon/` folder so every restart picks up your changes:

```bash
# Linux / macOS
ln -s "$(pwd)/addon" ~/.local/share/Anki2/addons21/my_addon_dev
```

```powershell
# Windows (Admin PowerShell)
New-Item -ItemType SymbolicLink `
  -Path "$env:APPDATA\Anki2\addons21\my_addon_dev" `
  -Target "$pwd\addon"
```

See [docs/setup.md](docs/setup.md) for the full guide, the numeric-ID caveat,
and troubleshooting.

## Day-to-day commands

```bash
python3 -m unittest discover -s tests      # unit tests (no Anki needed)
python3 bump.py patch                      # 0.1.0 -> 0.1.1
python3 make_ankiaddon.py                  # bump patch + build .ankiaddon
python3 make_ankiaddon.py 1.0.0            # build with an explicit version
python3 make_ankiaddon.py --clean          # remove older packages first
```

## Documentation

- [Documentation index](docs/index.md)
- [Setup & symlink development](docs/setup.md)
- [Development workflow & hooks](docs/development.md)
- [Configuration reference](docs/configuration.md)
- [Architecture](docs/architecture.md)
- [Storage & logs](docs/storage.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Build & packaging](docs/packaging.md)
- [Publishing to AnkiWeb](docs/ankiweb.md)
- [Testing](docs/testing.md)

## Starter checklist

- [ ] Run `scaffold.py`, then `git init` in the new folder.
- [ ] Edit `addon/constants.py`, `config.json`, `config.md` and `manifest.json`.
- [ ] Replace the showcase callbacks in `addon/reviewer_hooks.py` and extend `addon/config_ui/` if needed.
- [ ] Symlink `addon/` into Anki and smoke-test in a real profile.
- [ ] Run the tests and build the `.ankiaddon`; install it from file to test the package.
- [ ] Set `ANKIWEB_USERNAME` / `ANKIWEB_PASSWORD` secrets; publish once to get the ID, then set the `ANKIWEB_ADDON_ID` variable ([guide](docs/ankiweb.md)).
- [ ] Create a draft release first; publishing it fires the release workflow.

Everything under `addon/` is reference/showcase code — no real product features
are included by design.

## Conventions to keep

- `__init__.py` is import-safe and only wires startup hooks/UI.
- Config keys are declared once in `constants.py` and mirrored in `config.json` / `config.md` / docs.
- Config writes use `config_io.write_pretty_config_preserve_keys`; state files use `atomic_write_json`.
- Mutable state and logs live in the Anki profile folder, not in `addon/`.
- Never commit or ship `meta.json*`, logs, secrets, payment QR assets or `__pycache__`.
- Wrap every optional Anki API in `try/except` — Anki upgrades rename things.

## License

GNU AGPL v3 or later — see [LICENSE.md](LICENSE.md).
