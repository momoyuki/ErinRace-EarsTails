"""Build one Erin RaceMenu plugin with Cat Rogue ears and three tails."""

from pathlib import Path
import os
import shutil
import struct
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / "ErinRaceMenuAddons"

for script, plugin in (
    ("build_cat_rogue_ear_patch.py", "CatRogueErinEars.esp"),
    ("build_tail_wing_patch.py", "ErinRaceTailWingMenu.esp"),
):
    subprocess.run(
        [sys.executable, str(ROOT / "tools" / script), str(OUTPUT / plugin)],
        cwd=ROOT,
        check=True,
    )


def read_headparts(path: Path) -> list[bytearray]:
    """Read the flat HDPT group emitted by the existing patch builders."""
    data = path.read_bytes()
    if data[:4] != b"TES4":
        raise ValueError(f"Invalid plugin header: {path}")
    offset = 24 + struct.unpack_from("<I", data, 4)[0]
    if data[offset : offset + 4] != b"GRUP" or data[offset + 8 : offset + 12] != b"HDPT":
        raise ValueError(f"Expected HDPT group: {path}")
    records = []
    offset += 24
    while offset < len(data):
        if data[offset : offset + 4] != b"HDPT":
            raise ValueError(f"Unexpected record in {path}")
        size = 24 + struct.unpack_from("<I", data, offset + 4)[0]
        records.append(bytearray(data[offset : offset + size]))
        offset += size
    if offset != len(data):
        raise ValueError(f"Invalid record length in {path}")
    return records


ears = read_headparts(OUTPUT / "CatRogueErinEars.esp")
tails = read_headparts(OUTPUT / "ErinRaceTailWingMenu.esp")
if len(ears) != 3 or len(tails) != 3:
    raise ValueError("Expected three ear and three tail headparts")
for index, record in enumerate(tails, start=3):
    struct.pack_into("<I", record, 12, 0x04000800 + index)
records = ears + tails

author = b"Erin RaceMenu Addons\x00"
description = b"Cat Rogue ears and Cat Rogue/Succubus Scout tails\x00"
header_fields = [
    b"HEDR" + struct.pack("<HfII", 12, 1.7, len(records), 0x800 + len(records)),
    b"CNAM" + struct.pack("<H", len(author)) + author,
    b"SNAM" + struct.pack("<H", len(description)) + description,
]
for master in ("Skyrim.esm", "Dawnguard.esm", "Dragonborn.esm", "ErinRace.esm"):
    encoded = master.encode("ascii") + b"\x00"
    header_fields.extend((
        b"MAST" + struct.pack("<H", len(encoded)) + encoded,
        b"DATA" + struct.pack("<H", 8) + b"\x00" * 8,
    ))
header = b"".join(header_fields)
group = struct.pack("<4sI4sIHHI", b"GRUP", 24 + sum(map(len, records)), b"HDPT", 0, 0, 0, 0)
plugin_header = struct.pack("<4sIIIIHH", b"TES4", len(header), 0, 0, 0, 44, 0)
(OUTPUT / "ErinRaceMenuAddons.esp").write_bytes(plugin_header + header + group + b"".join(records))
for old_plugin in ("CatRogueErinEars.esp", "ErinRaceTailWingMenu.esp"):
    (OUTPUT / old_plugin).unlink()

source_script = ROOT / "ErinRaceMenuAddons" / "Scripts" / "Source" / "RaceMenuErinMisc.psc"
target_source = OUTPUT / "Scripts" / "Source" / source_script.name
target_source.parent.mkdir(parents=True, exist_ok=True)
if source_script.resolve() != target_source.resolve():
    shutil.copy2(source_script, target_source)

game_sources = Path(os.environ.get(
    "SKYRIM_SOURCE_DIR",
    r"D:\ProgramFiles\Steam\steamapps\common\Skyrim Special Edition\Data\Source\Scripts",
))
if not game_sources.is_dir():
    raise SystemExit("Set SKYRIM_SOURCE_DIR to Skyrim's Data/Source/Scripts directory")
subprocess.run(
    [
        str(ROOT / "tools" / "papyrus-compiler" / "papyrus.exe"),
        "compile", "-nocache", "-i", str(target_source),
        "-h", str(ROOT / "tools" / "papyrus-compiler" / "headers"),
        "-h", str(ROOT / "ErinRace" / "Scripts" / "Source"),
        "-h", str(game_sources), "-o", str(OUTPUT / "Scripts"),
    ],
    cwd=ROOT,
    check=True,
)

translations = OUTPUT / "Interface" / "Translations"
translations.mkdir(parents=True, exist_ok=True)
(translations / "ErinRaceTailWingMenu_english.txt").unlink(missing_ok=True)
(translations / "ErinRaceMenuAddons_english.txt").write_text(
    "$ERIN_RSM_EAR_HAIR\tCat Ears Match Hair\n"
    "$ERIN_RSM_EAR_RED\tCat Ears Red\n"
    "$ERIN_RSM_EAR_GREEN\tCat Ears Green\n"
    "$ERIN_RSM_EAR_BLUE\tCat Ears Blue\n"
    "$ERIN_RSM_TAIL_HAIR\tCat Tail Matches Hair\n"
    "$ERIN_RSM_TAIL_RED\tCat Tail Red\n"
    "$ERIN_RSM_TAIL_GREEN\tCat Tail Green\n"
    "$ERIN_RSM_TAIL_BLUE\tCat Tail Blue\n",
    encoding="utf-16",
)
