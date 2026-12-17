# ErinRace-EarsTails

Build toolchain and deliverable RaceMenu addon (`ErinRaceMenuAddons`) that adds **Cat Rogue ears**, **Cat Rogue tail**, and **Succubus Scout tails (Black & Red)** as selectable headparts for **Erin Race** and **Erin Race Vampire** in Skyrim Special Edition, along with Hair-tab color controls via NiOverride.

> **Note:** No wing records, wing sliders, or wing meshes are included in this project.

## Repository Structure

| Path | Purpose |
| :--- | :--- |
| [`ErinRaceMenuAddons/`](ErinRaceMenuAddons/) | **Deliverable mod folder** (install this folder directly in MO2/Vortex). Contains pre-built `ErinRaceMenuAddons.esp`, split/patched `.nif` meshes, `RaceMenuErinMisc.psc` source and compiled `.pex`, UTF-16 translations, and end-user [`README.md`](ErinRaceMenuAddons/README.md). |
| [`tools/`](tools/) | Python build scripts (`build_erin_racemenu_bundle.py`, `build_cat_rogue_ear_patch.py`, `build_tail_wing_patch.py`) and the bundled Windows Papyrus compiler ([`tools/papyrus-compiler/`](tools/papyrus-compiler/)) with minimal `.psc` headers. |
| [`tests/`](tests/) | `unittest` suite validating the generated ESP structure, FormIDs, split ear NIFs, red tail NIF texture patch, absence of legacy wing records/configs, and Papyrus color controls. |
| [`CatRogueErinRaceMenu/`](CatRogueErinRaceMenu/) & [`ErinRaceTailWingMenu/`](ErinRaceTailWingMenu/) | Legacy standalone folders retained from earlier iterations; superseded by `ErinRaceMenuAddons/` (not needed for installation). |
| `/ErinRace/`, `/CatRogueArmor/`, `/SuccubusScoutArmor/` | **Gitignored local build inputs** (~4+ GB of third-party mods). Required locally only when rebuilding or running tests. |

## Installing the Mod (End Users)

1. Install the [`ErinRaceMenuAddons/`](ErinRaceMenuAddons/) folder as a single mod.
2. Enable `ErinRaceMenuAddons.esp` and load it after `ErinRace.esm`.
3. Load this mod after Erin Race so `Scripts/RaceMenuErinMisc.pex` overrides Erin Race's original script.
4. Keep **RaceMenu**, **Cat Rogue Armor**, and **Succubus Scout Armor** installed for base meshes, textures, physics, and script APIs.
5. Disable the two earlier standalone patch ESPs if present: `CatRogueErinEars.esp` and `ErinRaceTailWingMenu.esp`.

See [`ErinRaceMenuAddons/README.md`](ErinRaceMenuAddons/README.md) for full player-facing usage notes.

## Developer Quickstart (Rebuilding After a Fresh Clone)

### Prerequisites

- **Windows** (required by the bundled `tools/papyrus-compiler/papyrus.exe` binary)
- **Python 3.9+** (uses Python standard library only; no `pip install` needed)
- **Skyrim SE Papyrus source scripts** (`Data/Source/Scripts`)
- **Three gitignored third-party mod folders** placed in the repository root providing these exact files:
  - `ErinRace/ErinRace.esm`
  - `ErinRace/Scripts/Source/ErinRace.psc`
  - `CatRogueArmor/Meshes/Armor/xgArmor/MGCat/CatEar_Erin.nif`
  - `CatRogueArmor/Meshes/Armor/xgArmor/MGCat/Tail_Erin_1.nif`
  - `SuccubusScoutArmor/Meshes/Armor/xgArmor/Succubus Scout/TailElin.nif`

### Build & Test Commands (PowerShell)

`build_erin_racemenu_bundle.py` reads `SKYRIM_SOURCE_DIR` (defaulting to `D:\ProgramFiles\Steam\steamapps\common\Skyrim Special Edition\Data\Source\Scripts`). Set it if your Skyrim installation is elsewhere:

```powershell
$env:SKYRIM_SOURCE_DIR = "C:\Path\To\Skyrim Special Edition\Data\Source\Scripts"
```

Rebuild the entire `ErinRaceMenuAddons/` bundle:

```powershell
python tools/build_erin_racemenu_bundle.py
```

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

## Current Status

- The generated plugin (`ErinRaceMenuAddons.esp`), NIF outputs, and compiled `RaceMenuErinMisc.pex` pass local automated verification when the local prerequisites are present.
- **In-game color rendering verification is still pending** (see [`ErinRaceMenuAddons/README.md`](ErinRaceMenuAddons/README.md)).

For full technical architecture, binary ESP/NIF layouts, the FormID table, Papyrus script internals, and maintenance workflows, see [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md).
