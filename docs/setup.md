# Setup & installation

This template targets **Anki 2.1.50+** (Qt6 / PyQt6, Python 3.10+) and has no
third-party runtime dependencies.

## Install the packaged add-on

1. Build a package: `python3 make_ankiaddon.py`.
2. In Anki: **Tools → Add-ons → Get Add-ons… → Install from file…**.
3. Select the generated `.ankiaddon` and restart Anki.
4. Optional: **Tools → Add-ons → My Addon → Config** to change settings.

You can also drop the `.ankiaddon` straight into your add-ons folder:

| OS | Add-ons folder |
|----|----------------|
| Linux | `~/.local/share/Anki2/addons21/` |
| macOS | `~/Library/Application Support/Anki2/addons21/` |
| Windows | `%APPDATA%\Anki2\addons21\` |

## Develop locally (symlink)

Symlink the **`addon/` folder** — not the repository root — into Anki. Anki
then loads your live code on every restart (or use **Tools → Add-ons →
Reload** after a single-file edit).

```bash
git clone <your-repo> my-addon
cd my-addon
```

**Linux / macOS:**

```bash
ln -s "$(pwd)/addon" "$HOME/.local/share/Anki2/addons21/my_addon_dev"
```

**Windows (Admin PowerShell, or with Developer Mode enabled):**

```powershell
New-Item -ItemType SymbolicLink `
  -Path "$env:APPDATA\Anki2\addons21\my_addon_dev" `
  -Target "$pwd\addon"
```

**macOS variant:**

```bash
ln -s "$(pwd)/addon" "$HOME/Library/Application Support/Anki2/addons21/my_addon_dev"
```

After linking: restart Anki, then check **Tools → Add-ons** — the add-on should
appear under the symlink name (`my_addon_dev`).

### Why the `_dev` suffix?

Anki identifies an add-on by the **folder name** in `addons21`. If you already
have the published add-on installed under its numeric AnkiWeb ID (for example
`1234567890`), you cannot have two folders with the same name. Use a distinct
name such as `my_addon_dev` so both can coexist.

### The numeric-ID caveat

Once published, Anki loads the add-on from a folder named after its numeric
AnkiWeb ID, not the `package` in `manifest.json`. Code that reads
`mw.addonManager.addonMeta(...)` or `getConfig(...)` must therefore use the
**runtime package name**, i.e. `__name__.split(".")[0]`, rather than a hard-coded
value for metadata lookups. This template does that in `main.py` via
`setConfigUpdatedAction(__name__, ...)` and in `ui.py` via
`setConfigAction(__name__, ...)`.

If you want the symlink to mimic production exactly, name the link after the
ID instead:

```bash
ln -s "$(pwd)/addon" "$HOME/.local/share/Anki2/addons21/1234567890"
```

### Troubleshooting

| Symptom | Fix |
|---------|-----|
| Add-on does not appear | Check the link target is the `addon/` folder (contains `__init__.py`), then restart Anki |
| `Config` button missing | `manifest.json` must exist; the dialog is wired via `setConfigAction` in `ui.py` |
| Changes not picked up | Restart Anki, or **Tools → Add-ons → Reload**; delete stale `__pycache__/` |
| Permission denied on Windows | Use an elevated PowerShell or enable Developer Mode |
| Broken link after moving repo | Recreate the symlink; it stores an absolute path |
| WSL / cross-filesystem link | Create the symlink from the Windows side with `New-Item`, not from WSL |
| Config changes do not apply | Ensure `setConfigUpdatedAction` is registered and call `refresh_settings()` on save |

## Repository layout

```
my-addon/
├── addon/                    # the Anki add-on itself (this folder gets symlinked)
│   ├── __init__.py           # tiny entry point: calls main.init()
│   ├── main.py               # hook registration + example behaviour
│   ├── config.py             # validated, cached config access
│   ├── constants.py          # names, config keys, DEFAULTS (source of truth)
│   ├── logging.py            # rotating file + in-memory log ring
│   ├── ui.py                 # Config dialog (Settings / Logs tabs)
│   ├── config.json           # shipped defaults
│   ├── config.md             # reference shown by Anki's config editor
│   ├── manifest.json         # name / package / version for AnkiWeb
│   ├── VERSION               # plain-text version read by bump.py
│   └── user_files/           # (runtime, gitignored) logs and preserved state
├── docs/                     # these guides
├── tests/                    # import-safe unit tests
├── .github/workflows/        # release + AnkiWeb upload
├── bump.py                   # version bumping
├── make_ankiaddon.py         # .ankiaddon packaging
├── scaffold.py               # one-time project generator
├── changelog.md
├── README.md
└── LICENSE.md
```

## Syntax check without Anki

```bash
python3 -c "import ast, pathlib; [ast.parse(p.read_text()) for p in pathlib.Path('addon').glob('*.py')]"
python3 -m unittest discover -s tests
```
