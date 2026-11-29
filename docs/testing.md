# Testing

## Unit tests (no Anki required)

`tests/` installs minimal `aqt` / `anki` stubs before importing add-on modules,
so the pure logic can be tested anywhere.

```bash
python3 -m unittest discover -s tests
```

Cover at least:

- `bump.py` — version parsing, increment rules, explicit version, two-file sync.
- `make_ankiaddon.py` — artifact naming, gitignore filtering, exclusion of
  `meta.json` / logs, `__init__.py` at the ZIP root.
- `config.py` — coercion of booleans/ints/strings, defaults back-fill, cache
  invalidation via `refresh_settings()`.
- `scaffold.py` — placeholder replacement and that the template is untouched.

## Import-safety / syntax check

```bash
python3 -c "import ast, pathlib; [ast.parse(p.read_text(encoding='utf-8')) for p in pathlib.Path('addon').glob('*.py')]"
```

Keep `config.py` and `logging.py` free of module-level `aqt` imports so this
works; put Anki imports in `main.py` / `ui.py`.

## Live Anki smoke test

1. Symlink `addon/` into `addons21` (see [setup.md](setup.md)).
2. Restart Anki; open **Tools → Add-ons** and confirm the Config button works.
3. Change a setting in the Settings tab, Save, and confirm it applies without
   a restart (`setConfigUpdatedAction` → `refresh_settings`).
4. Review a few cards; check the log file in `addon/user_files/`.
5. Bump the version, restart, and confirm the Support tab opens once, and that
   ticking "I have supported this add-on" suppresses it on the next update.
6. Build the `.ankiaddon`, install it from file, and repeat the basic checks.

## CI

The release workflow runs the unit tests before building. The example in this
template does not need a real Anki installation because the stubs are
self-contained; add real `aqt` imports only for integration jobs.
