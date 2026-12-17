# Developer Reference — ErinRace-EarsTails

Technical guide for rebuilding, extending, and verifying `ErinRaceMenuAddons` after cloning the repository.

---

## 1. External Build Prerequisites (Exact Files Needed After Clone)

The three third-party Skyrim mods (~4+ GB) are excluded by `.gitignore`. You only need them locally if you are running [`tools/`](../tools/) build scripts or [`tests/`](../tests/); the pre-built deliverable under [`ErinRaceMenuAddons/`](../ErinRaceMenuAddons/) is already committed.

Place the extracted mod folders in the repository root so the following exact paths exist:

| Repo-Relative Path | Used By | Purpose |
| :--- | :--- | :--- |
| `ErinRace/ErinRace.esm` | `build_cat_rogue_ear_patch.py`, `build_tail_wing_patch.py` | Provides donor `HDPT` records (`EarsErinCat` and `TailsErinCat`, including `RNAM` `0x03001802`) and serves as a master (`MAST`) |
| `ErinRace/Scripts/Source/ErinRace.psc` | `build_erin_racemenu_bundle.py` | Imported (`import ErinRace`) when compiling `RaceMenuErinMisc.psc` |
| `CatRogueArmor/Meshes/Armor/xgArmor/MGCat/CatEar_Erin.nif` | `build_cat_rogue_ear_patch.py` | Source armor ear mesh split into `outer.nif`, `inner.nif`, and `fur.nif` |
| `CatRogueArmor/Meshes/Armor/xgArmor/MGCat/Tail_Erin_1.nif` | `build_tail_wing_patch.py` | Verified to exist at build time; referenced directly in-game via `MODL` |
| `SuccubusScoutArmor/Meshes/Armor/xgArmor/Succubus Scout/TailElin.nif` | `build_tail_wing_patch.py` | Referenced directly for the Black tail and binary-patched into `TailElin_Red.nif` |
| `SKYRIM_SOURCE_DIR` (`Data/Source/Scripts`) | `build_erin_racemenu_bundle.py` | Base Skyrim SE Papyrus source headers (from Creation Kit / SKSE). Defaults to `D:\ProgramFiles\Steam\steamapps\common\Skyrim Special Edition\Data\Source\Scripts` |

### Bundled Papyrus Compiler

[`tools/papyrus-compiler/`](../tools/papyrus-compiler/) contains:
- `papyrus.exe` — Windows binary from `russo-2025/papyrus-compiler` (release `2026.03.15`, v0.0.4, commit `456458c`, MIT license; see [`tools/papyrus-compiler/README.md`](../tools/papyrus-compiler/README.md)).
- Minimal declaration headers in [`tools/papyrus-compiler/headers/`](../tools/papyrus-compiler/headers/):
  - `ColorForm.psc` (`GetColor()`)
  - `NiOverride.psc` (`AddNodeOverrideInt(...)`)
  - `RaceMenuBase.psc` (`CATEGORY_HAIR`, `CATEGORY_EXTRA`, `_targetActor`, `RegisterForModEvent`, `AddSlider`, `SetSliderParameters`, `AddWarpaint`, `OnInit`, `OnGameReload`)

---

## 2. Build Pipeline & Source-of-Truth Map

[`tools/build_erin_racemenu_bundle.py`](../tools/build_erin_racemenu_bundle.py) orchestrates the full build into `ErinRaceMenuAddons/` (or a custom output path passed as `sys.argv[1]`):

```mermaid
flowchart LR
    A["build_erin_racemenu_bundle.py"] --> B["build_cat_rogue_ear_patch.py"]
    A --> C["build_tail_wing_patch.py"]
    B -->|"Temp CatRogueErinEars.esp + outer/inner/fur.nif"| D["Merge & Renumber HDPT Records"]
    C -->|"Temp ErinRaceTailWingMenu.esp + TailElin_Red.nif"| D
    D -->|"Write final ESP & delete temp ESPs"| E["ErinRaceMenuAddons.esp"]
    A -->|"papyrus.exe compile -nocache"| F["RaceMenuErinMisc.pex"]
    A -->|"Write UTF-16"| G["ErinRaceMenuAddons_english.txt"]
```

Step-by-step execution:
1. Invokes [`tools/build_cat_rogue_ear_patch.py`](../tools/build_cat_rogue_ear_patch.py) to emit a temporary `CatRogueErinEars.esp` and the three split ear meshes (`outer.nif`, `inner.nif`, `fur.nif`).
2. Invokes [`tools/build_tail_wing_patch.py`](../tools/build_tail_wing_patch.py) to emit a temporary `ErinRaceTailWingMenu.esp` and `TailElin_Red.nif` (and remove any stale legacy wing or facegenmorphs files if present).
3. Reads the 3 ear and 3 tail `HDPT` records, renumbers the 3 tail FormIDs to `0x04000803..0x04000805`, writes `ErinRaceMenuAddons.esp`, and deletes the two temporary `.esp` files.
4. Compiles [`ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc`](../ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc) via `papyrus.exe` (passing `-nocache` and `-h` for local headers, `ErinRace/Scripts/Source`, and `SKYRIM_SOURCE_DIR`) into `ErinRaceMenuAddons/Scripts/RaceMenuErinMisc.pex`.
5. Writes `ErinRaceMenuAddons/Interface/Translations/ErinRaceMenuAddons_english.txt` in UTF-16.

### Source-of-Truth Table

| Category | Paths | Notes |
| :--- | :--- | :--- |
| **Hand-edited sources** | [`tools/*.py`](../tools/), [`tools/papyrus-compiler/headers/*.psc`](../tools/papyrus-compiler/headers/), [`tests/test_*.py`](../tests/), [`ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc`](../ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc), `README.md` files, [`docs/DEVELOPMENT.md`](DEVELOPMENT.md) | Edit these directly. Note that if `build_erin_racemenu_bundle.py` is run with a custom output directory, it copies `RaceMenuErinMisc.psc` from `ErinRaceMenuAddons/Scripts/Source/` into that target directory before compiling. |
| **Generated artifacts** | `ErinRaceMenuAddons/ErinRaceMenuAddons.esp`, `ErinRaceMenuAddons/Meshes/**`, `ErinRaceMenuAddons/Scripts/RaceMenuErinMisc.pex`, `ErinRaceMenuAddons/Interface/Translations/ErinRaceMenuAddons_english.txt` | **Do not hand-edit without updating the build scripts** — running `build_erin_racemenu_bundle.py` overwrites them. |

---

## 3. Plugin (`ESP`) & Binary `NIF` Architecture

### TES4 Masters (`MAST`)

`ErinRaceMenuAddons.esp` uses `HEDR` version `1.7` and TES4 record version `44` with 4 masters:
- `00` — `Skyrim.esm`
- `01` — `Dawnguard.esm`
- `02` — `Dragonborn.esm`
- `03` — `ErinRace.esm`

All local `HDPT` records use master index `04` (`0x04xxxxxx`).

### FormID & Headpart Record Table

| FormID | EditorID (`EDID`) | Display Name (`FULL`) | `PNAM` | `DATA` / Links | Model (`MODL`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `0x04000800` | `CatRogueErinEars` | `Cat Rogue Ears` | `35` (`0x23`) | `DATA=0x05`; `HNAM` → `0x04000801`, `0x04000802` | `Actors\Erin\CatRogueRaceMenu\outer.nif` |
| `0x04000801` | `CatRogueErinEarsInner` | `Cat Rogue Ear Inner` | `0` | `DATA=0x09` (extra part) | `Actors\Erin\CatRogueRaceMenu\inner.nif` |
| `0x04000802` | `CatRogueErinEarsFur` | `Cat Rogue Ear Fur` | `0` | `DATA=0x09` (extra part) | `Actors\Erin\CatRogueRaceMenu\fur.nif` |
| `0x04000803` | `CatRogueErinTail` | `Cat Rogue Tail` | `36` (`0x24`) | Copied from `TailsErinCat` | `Armor\xgArmor\MGCat\Tail_Erin_1.nif` |
| `0x04000804` | `SuccubusScoutErinTail` | `Succubus Scout Tail Black` | `36` (`0x24`) | Copied from `TailsErinCat` | `Armor\xgArmor\Succubus Scout\TailElin.nif` |
| `0x04000805` | `SuccubusScoutErinTailRed` | `Succubus Scout Tail Red` | `36` (`0x24`) | Copied from `TailsErinCat` | `Actors\Erin\SuccubusScout\TailElin_Red.nif` |

- `RNAM` (`0x03001802`) is inherited from `ErinRace.esm`'s donor headparts (`EarsErinCat` and `TailsErinCat`), restricting these parts to **Erin Race** and **Erin Race Vampire**.

### Why Ear Mesh Splitting Exists

Skyrim headparts render only the **first reachable shape** under `Scene Root`. The source armor mesh `CatEar_Erin.nif` contains three separate ear surfaces (outer ear, inner pink ear, and fur) in one NIF.

[`tools/build_cat_rogue_ear_patch.py`](../tools/build_cat_rogue_ear_patch.py) parses the NIF header and validates the exact layout before writing:
- Total block count `== 34`
- `Scene Root` block size `== 128`
- `Scene Root` child count `== 12`, with the last 3 child indices `== (15, 21, 28)`

It then writes three standalone NIFs, each rewriting `Scene Root` to 10 children (`1..9` plus a single target shape) and updating the `Scene Root` size table entry from `128` to `120`:
- `outer.nif` → shape `15`
- `inner.nif` → shape `21`
- `fur.nif` → shape `28`

### How Red Tail Patching Works

`make_red_tail()` in [`tools/build_tail_wing_patch.py`](../tools/build_tail_wing_patch.py) starts from `TailElin.nif`, locates the single occurrence of `textures\armor\xgarmor\succubus scout\wing1.dds`, verifies it sits inside a `BSShaderTextureSet` block with a matching preceding `uint32` string length, replaces it with `textures\armor\xgarmor\succubus scout\wing1_Red.dds`, and updates both:
1. The preceding `uint32` string length.
2. The corresponding `BSShaderTextureSet` entry in the NIF block size table.

### Why Wings Are Absent

Wing headpart/slider support was intentionally removed (only the legacy script/folder names `build_tail_wing_patch.py` and `ErinRaceTailWingMenu/` still mention wings). Both `build_tail_wing_patch.py` and the test suite explicitly verify that no wing records, wing NIFs (`Wing1_Black_RaceMenu.nif`, `Wing1_Red_RaceMenu.nif`), or `facegenmorphs` INI files (`races.ini`, `sliders/Erin.ini`) are produced.

---

## 4. Papyrus Script & Color Control Architecture (`RaceMenuErinMisc.psc`)

[`ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc`](../ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc) extends `RaceMenuBase` and compiles to `Scripts/RaceMenuErinMisc.pex`, replacing Erin Race's original script of the same name.

### Preserved Erin Race Features

All existing behavior from Erin Race's original `RaceMenuErinMisc.psc` is preserved:
- `EarsReverse` (`$ERIN_RSM_EARS_REVERSE`, `CATEGORY_HAIR`)
- `TailReverse` (`$ERIN_RSM_TAIL_REVERSE`, `CATEGORY_HAIR`)
- `VisibleHeadpart` (`$ERIN_RSM_VISIBLE_HEADPART`, `CATEGORY_EXTRA`)
- `ErinPresetLoadEvent_Misc` handling (`UpdateMiscSliders()`)
- All 9 warpaints (`$Erin Face Paint 01` .. `09`, `Actors\Erin\facepaint\facepaint1..9.dds`)

### Hair-Sync & RGB Color Control Flow

1. **`OnSliderRequest`**:
   - Reads the initial RaceMenu hair color via `Game.GetFormFromFile(0x00000801, "RaceMenu.esp") as ColorForm` and stores `hair.GetColor()` in `CurrentHairColor`.
   - Registers 8 sliders under `CATEGORY_HAIR`:
     - `$ERIN_RSM_EAR_HAIR` (`ChangeCatEarHairSync`, `0.0–1.0`, default `1.0`)
     - `$ERIN_RSM_EAR_RED` / `GREEN` / `BLUE` (`ChangeCatEarRed` / `Green` / `Blue`, `0.0–255.0`, default `255.0`)
     - `$ERIN_RSM_TAIL_HAIR` (`ChangeCatTailHairSync`, `0.0–1.0`, default `1.0`)
     - `$ERIN_RSM_TAIL_RED` / `GREEN` / `BLUE` (`ChangeCatTailRed` / `Green` / `Blue`, `0.0–255.0`, default `255.0`)
   - Calls `ApplyCatColors(target)`.
2. **Hair Color Event**:
   - Registers for mod event `"RSM_HairColorChange"` → `OnErinHairColorChange`, which updates `CurrentHairColor = strArg as int` and re-runs `ApplyCatColors(_targetActor)`.
3. **Slider Interaction (`OnSliderChanged`)**:
   - Toggling `CatEarHairSync` / `CatTailHairSync` switches between `CurrentHairColor` and custom RGB.
   - Moving any ear or tail R/G/B slider sets the corresponding `*HairSync` property to `0.0`, updates the RaceMenu UI toggle via `SetSliderParameters(...)`, and calls `ApplyCatColors(_targetActor)`.
4. **Node Tinting (`ApplyCatColors`)**:
   - Packs RGB into a 24-bit integer: `(R * 65536) + (G * 256) + B`.
   - Calls `NiOverride.AddNodeOverrideInt(target, isFemale, node, 7, -1, color, true)` (key `7` = shader tint color, `persist = true`) on:
     - `"mimi"` (outer Cat Rogue ear) → `earColor`
     - `"mimiGe"` (Cat Rogue ear fur) → `earColor`
     - `"Cat Tail"` (Cat Rogue tail) → `tailColor`
   - The inner pink ear surface (`inner.nif`) and Succubus Scout Black/Red tails are intentionally **not** tinted.

---

## 5. Common Development Tasks & Verification

### Updating Sliders or Color Controls

1. Edit [`ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc`](../ErinRaceMenuAddons/Scripts/Source/RaceMenuErinMisc.psc).
2. If you add, remove, or rename `$ERIN_RSM_*` translation keys, update the translation string block in [`tools/build_erin_racemenu_bundle.py`](../tools/build_erin_racemenu_bundle.py) (lines 101–110).
3. Rebuild and run tests:
   ```powershell
   python tools/build_erin_racemenu_bundle.py
   python -m unittest discover -s tests -v
   ```

### Adding New Ear or Tail Headparts

- [`tools/build_cat_rogue_ear_patch.py`](../tools/build_cat_rogue_ear_patch.py) and [`tools/build_tail_wing_patch.py`](../tools/build_tail_wing_patch.py) construct raw binary `HDPT` records.
- [`tools/build_erin_racemenu_bundle.py`](../tools/build_erin_racemenu_bundle.py) explicitly guards `if len(ears) != 3 or len(tails) != 3` and renumbers tail FormIDs starting at `0x04000803` (`start=3`).
- If you change the record count or FormIDs, update both `build_erin_racemenu_bundle.py` and the assertions in [`tests/test_bundle.py`](../tests/test_bundle.py) / the corresponding patch test.

### Automated Test Suite

All tests require the gitignored external mod folders and `SKYRIM_SOURCE_DIR` (tests build into temporary directories inside the repo root):

| Test File | What It Verifies |
| :--- | :--- |
| [`tests/test_bundle.py`](../tests/test_bundle.py) | Single `ErinRaceMenuAddons.esp`, 6 `HDPT` records (`0x04000800..05`), absence of `SuccubusScoutErinWings` and `Wing1_Red_RaceMenu.nif`, presence of `outer.nif`, `TailElin_Red.nif`, and `RaceMenuErinMisc.pex` |
| [`tests/test_cat_rogue_ear_patch.py`](../tests/test_cat_rogue_ear_patch.py) | TES4 masters (`Skyrim.esm`, `Dawnguard.esm`, `Dragonborn.esm`, `ErinRace.esm`), ear `PNAM`/`DATA`/`HNAM`/`RNAM` fields, and `Scene Root` splitting across `outer.nif`, `inner.nif`, `fur.nif` |
| [`tests/test_tail_wing_patch.py`](../tests/test_tail_wing_patch.py) | 3 tail `HDPT` records (`PNAM=36`, `RNAM`), `TailElin_Red.nif` texture replacement (`wing1_red.dds`), and absence of legacy wing meshes and `facegenmorphs` INIs |
| [`tests/test_color_controls.py`](../tests/test_color_controls.py) | Compiled `RaceMenuErinMisc.pex` output, `RSM_HairColorChange`, `NiOverride.AddNodeOverrideInt` targeting `"mimi"` / `"Cat Tail"`, `$ERIN_RSM_EAR_RED` / `$ERIN_RSM_TAIL_RED`, and absence of wing/equip logic |

### In-Game Verification Checklist

Because automated tests only inspect generated files and compiled script structure, test in Skyrim SE whenever modifying headparts, NIFs, or Papyrus logic:
1. Verify `ErinRaceMenuAddons.esp` loads after `ErinRace.esm` and overrides `Scripts/RaceMenuErinMisc.pex`.
2. Open RaceMenu on both **Erin Race** and **Erin Race Vampire** and select:
   - `Cat Rogue Ears`
   - `Cat Rogue Tail`, `Succubus Scout Tail Black`, and `Succubus Scout Tail Red`
3. Change hair color in the Hair tab and confirm `Cat Rogue Ears` (outer + fur) and `Cat Rogue Tail` follow hair color while the inner ear remains pink.
4. Toggle **Cat Ears Match Hair** / **Cat Tail Matches Hair** off (or move any R/G/B slider 0–255) and confirm custom RGB tinting applies and auto-toggles Match Hair off.
5. Verify **Succubus Scout Tail Black** and **Succubus Scout Tail Red** retain their fixed colors.
6. Save and reload to confirm `NiOverride` node overrides persist.

---

## 6. Known Gotchas & Maintenance Notes

- **`ErinRaceMenuAddons_english.txt` is overwritten on every build**: `build_erin_racemenu_bundle.py` writes this file in `utf-16` from a literal string inside the script. Do not edit the `.txt` file alone without updating `build_erin_racemenu_bundle.py`.
- **Machine-specific `SKYRIM_SOURCE_DIR` default**: The fallback path is hardcoded to `D:\ProgramFiles\Steam\steamapps\common\Skyrim Special Edition\Data\Source\Scripts`. Always set `$env:SKYRIM_SOURCE_DIR` when developing on another machine.
- **Legacy folders**: [`CatRogueErinRaceMenu/`](../CatRogueErinRaceMenu/) and [`ErinRaceTailWingMenu/`](../ErinRaceTailWingMenu/) contain older intermediate `.nif` files (note the lowercase `actors` in `ErinRaceTailWingMenu/Meshes/actors/...`). They are **not** read by `build_erin_racemenu_bundle.py` and are not needed for installation.
- **Strict binary NIF guards**: `build_cat_rogue_ear_patch.py` and `build_tail_wing_patch.py` validate exact NIF block layouts and string counts and exit immediately if an upstream armor mesh changes structure.
