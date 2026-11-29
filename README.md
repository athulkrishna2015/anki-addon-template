# My Addon — Anki Add-on Template

A batteries-included starting point for Anki 2.1 add-ons, distilled from the
conventions used by the add-ons in this workspace.

It gives you:

| Piece | What it is |
|-------|------------|
| `addon/` | The real add-on: entry point, config, logging, settings UI, Anki `manifest.json` |
| `bump.py` | Version bumping (`major` / `minor` / `patch`) keeping `VERSION` + `manifest.json` in sync |
| `make_ankiaddon.py` | Builds a timestamped `.ankiaddon` ZIP from `addon/` |
| `scaffold.py` | Turns this template into a fresh, standalone project in one command |
| `docs/` | Setup, symlink development, configuration, architecture, packaging, AnkiWeb upload, testing |
| `tests/` | Import-safe unit tests with `aqt` stubs |
| `.github/workflows/release.yml` | Build + publish to AnkiWeb on a tag or manually |

## Start a new add-on

```bash
python3 scaffold.py ~/projects/my-addon \
    --name "My Addon" \
    --package my_addon \
    --id 1234567890        # AnkiWeb id; use 1234567890 until you have one
cd ~/projects/my-addon
git init && git add . && git commit -m "Initial add-on"
```

`scaffold.py` replaces the placeholders `My Addon`, `My_Addon`, `my_addon`,
`my-addon`, `1234567890` and `0.1.0` in every text file, so the generated
project is ready to edit. The template folder itself is never modified.

## Included UX patterns

- **Config dialog** (Settings / Logs / Support tabs) wired to the native
  **Config** button, with immediate apply via `setConfigUpdatedAction`.
- **Post-update welcome**: `update_welcome.py` opens the Config dialog on the
  **Support** tab once per version, tracked in `meta.json` and suppressed when
  the user ticks "I have supported this add-on" (`supporter_opt_out`).
- **Defensive bootstrap** with both modern `gui_hooks` and legacy `addHook`
  examples, and an import-safe config/logging layer for tests.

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
- [Build & packaging](docs/packaging.md)
- [Publishing to AnkiWeb](docs/ankiweb.md)
- [Testing](docs/testing.md)

## Starter checklist

- [ ] Run `scaffold.py`, then `git init` in the new folder.
- [ ] Edit `addon/constants.py`, `config.json`, `config.md` and `manifest.json`.
- [ ] Replace the demo callbacks in `addon/main.py`; extend `addon/ui.py` if needed.
- [ ] Symlink `addon/` into Anki and smoke-test in a real profile.
- [ ] Run the tests and build the `.ankiaddon`; install it from file to test the package.
- [ ] Set `ANKIWEB_USERNAME` / `ANKIWEB_PASSWORD` secrets; publish once to get the ID, then set the `ANKIWEB_ADDON_ID` variable ([guide](docs/ankiweb.md)).
- [ ] Update `changelog.md` and tag `vX.Y.Z` for every release.

## Conventions to keep

- `__init__.py` stays tiny; it only calls `main.init()`.
- Config keys are declared once in `constants.py` and mirrored in `config.json` / `config.md` / docs.
- Never commit or ship `meta.json`, `user_files/`, logs, secrets or `__pycache__`.
- Wrap every optional Anki API in `try/except` — Anki upgrades rename things.
- All modules remain import-safe outside Anki (no `aqt` imports at module level in `config.py` / `logging.py`).

## License

GNU AGPL v3 or later — see [LICENSE.md](LICENSE.md).
