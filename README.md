# UIOD Upstream Check

This repository monitors three UI Overhaul Dynamic Steam Workshop mods and regenerates the Multiplayer Spacebar Pause mod folders when upstream changes are detected.

<!-- status-badges:start -->

![Version: 2026.12.07.0519](https://img.shields.io/badge/Version-2026.12.07.0519-blue) ![UIOD: 4.6.*](https://img.shields.io/badge/UIOD-4.6.%2A-purple) ![Stellaris: v4.6.*](https://img.shields.io/badge/Stellaris-v4.6.%2A-informational) ![Sync: synced](https://img.shields.io/badge/Sync-synced-brightgreen)

<!-- status-badges:end -->

## What This Produces

The repository keeps committed copies of upstream baselines, generated patched files, and complete upload-ready mod folders:

- `vendor/...` stores the current upstream GUI files downloaded from Steam Workshop.
- `patched/...` stores generated GUI files with the Multiplayer Spacebar Pause patch reapplied.
- `mods/...` stores the complete generated Stellaris mod folders, including descriptors, thumbnails, and patched GUI files.
- `badges/` stores generated status metadata, badge definitions, and badge documentation.

The GitHub Actions workflow refreshes these files and opens or updates a pull request when the committed outputs differ from the latest upstream state.

When generated mod files are merged into `main`, a separate workflow packages each variant as an installable ZIP and publishes them as assets on a GitHub Release.

## Repository Layout

| Path                 | Purpose                                                                       |
| -------------------- | ----------------------------------------------------------------------------- |
| `variants.json`      | Metadata for the supported UIOD variants and their generated output paths.    |
| `vendor/`            | Vendored upstream GUI files downloaded from Steam Workshop.                   |
| `patched/`           | Generated patched GUI files.                                                  |
| `mods/`              | Complete generated mod folders ready for local deployment or Workshop upload. |
| `scripts/`           | Update, verification, and badge generation scripts.                           |
| `badges/`            | Badge definitions and generated metadata.                                     |
| `.github/workflows/` | Scheduled upstream check workflow.                                            |

## Variants

Variant metadata lives in `variants.json`.

| Variant       | Upstream Workshop item                                                                        | Published patched mod                                                                                             | Upstream file               | Generated mod folder                   |
| ------------- | --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | --------------------------- | -------------------------------------- |
| `uiod`        | [UIOD `1623423360`](https://steamcommunity.com/workshop/filedetails/?id=1623423360)           | [UIOD + MP Spacebar Pause `3759229377`](https://steamcommunity.com/sharedfiles/filedetails/?id=3759229377)        | `interface/main.gui`        | `mods/UIOD + MP Spacebar Pause`        |
| `uiod-et`     | [UIOD ET `1780481482`](https://steamcommunity.com/sharedfiles/filedetails/?id=1780481482)     | [UIOD ET + MP Spacebar Pause `3759229978`](https://steamcommunity.com/sharedfiles/filedetails/?id=3759229978)     | `interface/main_topbar.gui` | `mods/UIOD ET + MP Spacebar Pause`     |
| `uiod-etfdlc` | [UIOD ETFDLC `3090328185`](https://steamcommunity.com/sharedfiles/filedetails/?id=3090328185) | [UIOD ETFDLC + MP Spacebar Pause `3759228189`](https://steamcommunity.com/sharedfiles/filedetails/?id=3759228189) | `interface/main_topbar.gui` | `mods/UIOD ETFDLC + MP Spacebar Pause` |

## Patch Logic

`scripts/update_uiod_gui.py` applies the Multiplayer Spacebar Pause patch by:

- Replacing `alwaysTransparent = yes` in the `start_stop_icons` button with `frame = 1` and `shortcut = "SPACE"`.
- Removing `clicksound = "ui_click_pause"` only for the base `uiod` `interface/main.gui` variant. This behavior is retained because the base UIOD variant requires it for the spacebar shortcut to work reliably in tested multiplayer scenarios.

## Prerequisites

- Python 3.11 or newer. The scripts use only the Python standard library.
- SteamCMD for full upstream refreshes through GitHub Actions or equivalent local automation.
- Already downloaded Steam Workshop files when running local regeneration commands without SteamCMD.

## GitHub Actions

`.github/workflows/check-uiod-upstream.yml` runs every twelve hours, can be run manually, and reruns on pushes to `main` after merges.

The workflow:

1. Downloads all three workshop items with SteamCMD.
2. Updates `vendor/...` with the current upstream GUI files.
3. Regenerates `patched/...` and `mods/...` with the spacebar pause patch reapplied.
4. Verifies every generated patched file and generated mod GUI can be recreated from its vendored baseline.
5. Refreshes the README badge line and `badges/README.md` from `badges/index.json` and `badges/metadata.json`.
6. Opens or updates a pull request only when generated files changed.

SteamCMD and downloaded workshop content are cached in `.steamcmd-cache` between workflow runs. The workflow still uses SteamCMD `validate` so cached workshop items are checked and updated when Steam has newer content.

`.github/workflows/package-mods.yml` runs after changes to generated mod folders are pushed to `main`. It creates one ZIP per variant with `descriptor.mod` at the archive root and publishes the ZIPs as assets on a commit-specific GitHub Release. The release title includes the Stellaris `supported_version` and upstream UIOD `version` read from the generated descriptors. Extract a ZIP into the Stellaris `mod` directory to install it locally.

## Common Workflow

1. Check generated files with `python scripts/update_uiod_gui.py --check-generated --all`.
2. If generated files are stale, regenerate the affected variant from its downloaded upstream GUI file.
3. Refresh badges with `python scripts/update_status_badges.py`.
4. Review changes under `vendor/`, `patched/`, `mods/`, and `badges/`.

## Failure Modes

- If the `start_stop_icons` block changes enough that `scripts/update_uiod_gui.py` cannot patch it safely, the workflow fails instead of guessing.
- If Steam has newer workshop content, SteamCMD `validate` can refresh cached workshop files before generation runs.
- Pull requests are opened or updated only when vendored files, generated patches, or badge metadata change.

## Local Commands

Check all generated patched files without Steam:

```powershell
python scripts/update_uiod_gui.py --check-generated --all
```

The same check also verifies the complete generated mod folders under `mods/`.

Regenerate one variant from an already downloaded upstream file:

```powershell
python scripts/update_uiod_gui.py "<steam-workshop-path>\281990\1623423360\interface\main.gui" --variant uiod --update
```

Verify a local mod file matches upstream plus the patch:

```powershell
python scripts/update_uiod_gui.py "<steam-workshop-path>\281990\1623423360\interface\main.gui" --variant uiod --local-main-gui "..\UIOD + MP Spacebar Pause\interface\main.gui"
```

Refresh the README badge line and badge documentation from existing metadata:

```powershell
python scripts/update_status_badges.py
```

Set this repository's internal badge version to the current UTC date/time:

```powershell
python scripts/update_status_badges.py --version-now
```

Refresh the UIOD badge from the downloaded mod descriptor version, falling back to Steam workshop metadata and then a vendored file content hash:

```powershell
python scripts/update_status_badges.py --uiod-descriptor ".steamcmd-cache/content/steamapps/workshop/content/281990/1623423360/descriptor.mod" --workshop-acf ".steamcmd-cache/content/steamapps/workshop/appworkshop_281990.acf" --uiod-file-fallback vendor/uiod/1623423360/interface/main.gui
```

Upload from the generated mod stack in the parent repository:

```powershell
python ..\scripts\upload_uiod_workshop.py --variant uiod --steam-user <steam-user>
```
