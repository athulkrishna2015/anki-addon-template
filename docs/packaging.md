# Build & packaging

Two scripts at the repo root do all the work:

| Script | Purpose |
|--------|---------|
| `bump.py` | Increment (or set) the version in both `addon/VERSION` and `addon/manifest.json` |
| `make_ankiaddon.py` | Bump the patch version, then ZIP `addon/` into a `.ankiaddon` |

## Versioning

Versions are `major.minor` or `major.minor.patch`; `bump.py` normalises and
`make_ankiaddon.py` syncs both `version` and `human_version` in the manifest.

```bash
python3 bump.py                 # patch: 0.1.0 -> 0.1.1
python3 bump.py minor           # 0.1.1 -> 0.2
python3 bump.py major           # 0.2 -> 1.0
python3 bump.py 2.3.4           # explicit version
python3 bump.py --addon-dir addon patch
```

The version lives in exactly **two** places: `addon/VERSION` (plain text) and
`addon/manifest.json`. Never edit one without the other — use `bump.py`.

## Building

```bash
python3 make_ankiaddon.py                 # bump patch, then package
python3 make_ankiaddon.py 1.0.0           # build with an explicit version
python3 make_ankiaddon.py --clean         # remove older packages first
```

Output: `<package>_v<version>_<YYYYMMDDHHMM>.ankiaddon` in the repo root, e.g.
`my_addon_v0.1.1_202611291943.ankiaddon`. Older packages are preserved by
default; `--clean` is opt-in. The name comes from `manifest.json`, so no code
edits are needed when you scaffold a new add-on.

## What goes into the package

Only `addon/` is zipped, with `addon/__init__.py` at the **archive root** (Anki
requires this). Paths are filtered by `.gitignore` rules plus a hard-coded
deny-list:

**Included:** `*.py`, `config.json`, `config.md`, `manifest.json`, `VERSION`,
`Support/`, `web/`, and other runtime assets.

**Excluded:** `meta.json` (user config / possibly secrets), `user_files/`,
`*.log`, `*.log.*`, `__pycache__/`, `*.py[cod]`, `.git/`, anything matched by
`.gitignore`, and all repo-level files (docs, tests, build scripts).

`config.json` is always kept even if a stray ignore pattern would match it.

## Smoke-test the package

1. Run `python3 make_ankiaddon.py`.
2. In Anki: **Tools → Add-ons → Get Add-ons… → Install from file…**.
3. Restart and check the Config dialog, the Support tab and your hooks.
4. Uninstall the `_dev` symlink copy first if both would use the same package id.

## Cleaning build residue

`.ankiaddon` and `.zip` files are gitignored, so they never enter commits. Use
`--clean` to remove old local artifacts, or delete them manually.
