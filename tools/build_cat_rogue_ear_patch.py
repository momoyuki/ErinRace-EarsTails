"""Build a standalone Erin Race headpart plugin from its existing ear record."""

from pathlib import Path
import struct
import sys
import zlib


root = Path(__file__).resolve().parents[1]
source = root / "ErinRace" / "ErinRace.esm"
mesh = root / "CatRogueArmor" / "Meshes" / "Armor" / "xgArmor" / "MGCat" / "CatEar_Erin.nif"
output = Path(sys.argv[1]) if len(sys.argv) == 2 else root / "CatRogueErinRaceMenu" / "CatRogueErinEars.esp"

if not source.is_file() or not mesh.is_file():
    raise SystemExit("ErinRace.esm and CatEar_Erin.nif are required")

# Skyrim headparts render the first reachable shape. Split the three armor
# surfaces into a selected headpart and two linked extra parts.
nif = mesh.read_bytes()
count = struct.unpack_from("<I", nif, nif.index(b"\n") + 10)[0]
position = nif.index(b"NiNode") - 6
type_count = struct.unpack_from("<H", nif, position)[0]
position += 2
for _ in range(type_count):
    length = struct.unpack_from("<I", nif, position)[0]
    position += 4 + length
position += 2 * count
size_table = position
position += 4 * count
string_count, _ = struct.unpack_from("<II", nif, position)
position += 8
for _ in range(string_count):
    length = struct.unpack_from("<I", nif, position)[0]
    position += 4 + length
position += 4
root_offset = position
if (
    count != 34
    or struct.unpack_from("<I", nif, size_table)[0] != 128
    or struct.unpack_from("<I", nif, root_offset + 72)[0] != 12
    or struct.unpack_from("<12I", nif, root_offset + 76)[-3:] != (15, 21, 28)
):
    raise SystemExit("Unexpected CatEar_Erin.nif layout; refusing to split it")

mesh_dir = output.parent / "Meshes" / "Actors" / "Erin" / "CatRogueRaceMenu"
mesh_dir.mkdir(parents=True, exist_ok=True)
for name, shape in (("outer", 15), ("inner", 21), ("fur", 28)):
    split_nif = bytearray(
        nif[: root_offset + 72]
        + struct.pack("<I", 10)
        + struct.pack("<10I", *range(1, 10), shape)
        + nif[root_offset + 124 :]
    )
    struct.pack_into("<I", split_nif, size_table, 120)
    (mesh_dir / f"{name}.nif").write_bytes(split_nif)

plugin = source.read_bytes()
todo = [(24 + struct.unpack_from("<I", plugin, 4)[0], len(plugin))]
donor = None
while todo:
    position, end = todo.pop()
    while position < end:
        signature = plugin[position : position + 4]
        size = struct.unpack_from("<I", plugin, position + 4)[0]
        if signature == b"GRUP":
            todo.append((position + 24, position + size))
            position += size
            continue
        if signature == b"HDPT":
            data = plugin[position + 24 : position + 24 + size]
            flags = struct.unpack_from("<I", plugin, position + 8)[0]
            if flags & 0x40000:
                data = zlib.decompress(data[4:])
            if b"EDID\x0c\x00EarsErinCat\x00" in data:
                donor = data
                break
        position += 24 + size
    if donor is not None:
        break

if donor is None:
    raise SystemExit("Could not find the Erin Race ear headpart template")

fields = []
position = 0
while position < len(donor):
    signature = donor[position : position + 4]
    size = struct.unpack_from("<H", donor, position + 4)[0]
    value = donor[position + 6 : position + 6 + size]
    position += 6 + size
    if signature != b"HNAM":
        fields.append((signature, value))

records = []
for index, (editor_id, label, name) in enumerate(
    (
        (b"CatRogueErinEars\x00", b"Cat Rogue Ears\x00", b"outer"),
        (b"CatRogueErinEarsInner\x00", b"Cat Rogue Ear Inner\x00", b"inner"),
        (b"CatRogueErinEarsFur\x00", b"Cat Rogue Ear Fur\x00", b"fur"),
    )
):
    parts = []
    for signature, original in fields:
        value = original
        if signature == b"EDID":
            value = editor_id
        elif signature == b"FULL":
            value = label
        elif signature == b"MODL":
            value = b"Actors\\Erin\\CatRogueRaceMenu\\" + name + b".nif\x00"
        elif signature == b"DATA":
            value = b"\x05" if index == 0 else b"\x09"
        elif signature == b"PNAM":
            value = struct.pack("<I", 35 if index == 0 else 0)
        if signature == b"RNAM" and index == 0:
            for extra_id in (0x04000801, 0x04000802):
                parts.append(b"HNAM" + struct.pack("<HI", 4, extra_id))
        parts.append(signature + struct.pack("<H", len(value)) + value)
    body = b"".join(parts)
    records.append(struct.pack("<4sIIIIHH", b"HDPT", len(body), 0, 0x04000800 + index, 0, 44, 0) + body)
author = b"Cat Rogue Patch\x00"
description = b"Erin Race ear addon\x00"
header_fields = [
    b"HEDR" + struct.pack("<HfII", 12, 1.7, 3, 0x803),
    b"CNAM" + struct.pack("<H", len(author)) + author,
    b"SNAM" + struct.pack("<H", len(description)) + description,
]
for master in ("Skyrim.esm", "Dawnguard.esm", "Dragonborn.esm", "ErinRace.esm"):
    encoded = master.encode("ascii") + b"\x00"
    header_fields.append(b"MAST" + struct.pack("<H", len(encoded)) + encoded)
    header_fields.append(b"DATA" + struct.pack("<H", 8) + b"\x00" * 8)

header_data = b"".join(header_fields)
group = struct.pack("<4sI4sIHHI", b"GRUP", 24 + sum(map(len, records)), b"HDPT", 0, 0, 0, 0)
file_header = struct.pack("<4sIIIIHH", b"TES4", len(header_data), 0, 0, 0, 44, 0)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(file_header + header_data + group + b"".join(records))
