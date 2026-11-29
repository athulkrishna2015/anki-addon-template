# Publishing to AnkiWeb

## Before you start

- Create the AnkiWeb listing **first** to obtain your numeric add-on ID:
  <https://ankiweb.net/shared/upload>. You will need it for `--id` in
  `scaffold.py` (if you scaffolded before publishing, update the workflow and
  docs placeholders).
- Keep `README.md` under **65 535 bytes** — AnkiWeb rejects larger
  descriptions, and your README doubles as the listing description. The CI
  workflow checks this for you.
- Make sure `addon/manifest.json` names and versions match the listing.
- Run `python3 -m unittest discover -s tests` and smoke-test the built package.

## Manual upload

1. `python3 make_ankiaddon.py 1.0.0` (use the version you are publishing).
2. Go to <https://ankiweb.net/shared/upload> and sign in.
3. Choose **Update an existing add-on** and select your add-on, or create a new
   one. Fill in:
   - **Title:** `My Addon`
   - **Tags:** e.g. `productivity, editor` (max 5)
   - **Support page / homepage:** your GitHub repository URL
   - **Description:** paste `README.md` (stay under 65 535 bytes)
   - **Anki versions / branches:** e.g. `2.1.1-26.05+` — pick the oldest version
     you actually support
4. Attach the generated `.ankiaddon` file and submit.
5. Wait for AnkiWeb's review if it is a new listing; updates usually go live
   immediately.

AnkiWeb users update by **Tools → Add-ons → Check for Updates**. It fetches
the file attached to your AnkiWeb listing (or a GitHub Releases asset if you
configure one for the CI flow below).

## Automated upload with GitHub Actions

`.github/workflows/release.yml` builds the add-on and uploads it via
[`athulkrishna2015/ankiweb-api`](https://github.com/athulkrishna2015/ankiweb-api).
Set these in the repository settings:

| Kind | Name | Value |
|------|------|-------|
| Secret | `ANKIWEB_USERNAME` | your AnkiWeb account email |
| Secret | `ANKIWEB_PASSWORD` | your AnkiWeb password |
| Variable | `ANKIWEB_ADDON_ID` | your numeric add-on ID (overrides the workflow default) |

Triggers:

- push a tag `vX.Y.Z` (recommended),
- publish a GitHub release, or
- run the workflow manually (`workflow_dispatch`) with an optional version.

The workflow has a `dry_run` input: enable it to build and validate without
publishing — useful for the first rehearsal. AnkiWeb may require a one-time
manual verification; do that in the browser, then retry.

### Release flow

```bash
python3 -m unittest discover -s tests
python3 bump.py patch
# update changelog.md
git add . && git commit -m "Release v0.1.1"
git tag v0.1.1
git push origin main --tags
```

The workflow derives `0.1.1` from the tag, forces that version into the
manifest, builds the `.ankiaddon`, checks the description size, attaches it to
the GitHub release, and uploads it to AnkiWeb.

## Pre-flight checklist

- [ ] Version in `VERSION`, `manifest.json`, changelog and tag all agree.
- [ ] README < 65 535 bytes and describes the new version.
- [ ] Tests pass; no `meta.json`, secrets or logs in the ZIP.
- [ ] Package installs cleanly from file in a fresh profile.
- [ ] Support tab and post-update welcome behave (opt-out persists).
- [ ] AnkiWeb branch range still matches your supported Anki versions.
