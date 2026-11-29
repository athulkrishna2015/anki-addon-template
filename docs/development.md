# Development workflow

## Iteration loop

1. Edit a file under `addon/`.
2. In Anki: **Tools → Add-ons → Reload** (or restart Anki).
3. Run `python3 -m unittest discover -s tests`.
4. Before a release: `python3 make_ankiaddon.py`, install the package from file
   in a clean profile, and smoke-test there.

Because the symlink points at the live source, there is no copy step.

## Code standards

- **Import-safe modules.** `config.py` and `logging.py` must not import `aqt`
  at module level; Anki-only imports belong in `main.py` and `ui.py`. This keeps
  tests and syntax checks running outside Anki.
- **Tiny entry point.** `addon/__init__.py` only calls `main.init()`. Keep all
  behaviour in named modules so one failure is easy to find.
- **Defensive API use.** Wrap optional Anki APIs in `try/except` or guard with
  `hasattr`. Anki renames Qt enums and hooks between releases.
- **One config contract.** Keys, labels and defaults live in `constants.py`;
  `config.json`, `config.md` and `docs/configuration.md` mirror them.
- **Never trust config.** Coerce every value in `config.py` (`_as_bool`,
  `_as_int`, `_as_str`) and clamp numbers.
- **Log user-visible actions.** Use `get_logger()` / `log()` from `logging.py`;
  pass `exc_info=True` on error paths when you are inside an `except` block.
- **One widget per file** once the UI grows; `ui.py` should stay a thin shell
  that wires tabs together.
- **Never ship state.** `meta.json`, `user_files/`, `*.log`, `.tmp-*` and
  `__pycache__` are gitignored and excluded from the package.

## Hook APIs cheat sheet

Modern Anki prefers `gui_hooks`; the legacy `addHook` still works and is common
in the add-ons in this workspace.

```python
from aqt import gui_hooks
from anki.hooks import addHook

gui_hooks.profile_did_open.append(on_profile_did_open)   # modern
addHook("showQuestion", on_show_question)                # legacy
```

Frequently used hooks/events in this repo:

| Hook | When it fires |
|------|---------------|
| `gui_hooks.profile_did_open` | A profile is loaded |
| `showQuestion` | A question is shown during review (legacy) |
| `showAnswer` | An answer is shown (legacy) |
| `gui_hooks.reviewer_will_show` | Reviewer widget is built |
| `gui_hooks.browser_menus_did_init` | Browser menu bar is ready |
| `gui_hooks.browser_will_show_context_menu` | Browser context menu |
| `gui_hooks.editor_did_init` | Editor widget is created |
| `gui_hooks.webview_will_set_content` | Before web content is injected |

Use `aqt.gui_hooks` (callbacks take explicit arguments) for new code, and
`anki.hooks.addHook` / `wrap` only when the equivalent `gui_hooks` entry does
not exist.

## Config wiring

- Ship defaults in `addon/config.json`.
- Register the native Config button:
  `mw.addonManager.setConfigAction(__name__, open_settings)`.
- Apply edits immediately:
  `mw.addonManager.setConfigUpdatedAction(__name__, on_config_updated)` where
  `on_config_updated()` calls `refresh_settings()`.
- Avoid underscore-prefixed config keys — Anki reserves those.
- `config.md` is shown by Anki's built-in config editor; keep it short.

Avoid hard-coding the package name for metadata calls. Use `__name__.split(".")[0]`
so the same code works under the numeric AnkiWeb folder in production and under
a `_dev` symlink in development.

## Git flow for a release

```bash
python3 -m unittest discover -s tests
python3 bump.py patch                     # or minor / major
# update changelog.md
git add . && git commit -m "Release v0.1.1"
git tag v0.1.1
git push origin main --tags
```

The tag triggers `.github/workflows/release.yml`, which builds the package and
uploads it to AnkiWeb (see [ankiweb.md](ankiweb.md)). If you build manually,
pass the same version to `make_ankiaddon.py` so the manifest and the tag agree.
