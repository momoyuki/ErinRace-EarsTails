"""Build Erin RaceMenu tail headparts for Cat Rogue and Succubus Scout."""

from pathlib import Path
import struct
import sys
import zlib


root = Path(__file__).resolve().parents[1]
source = root / "ErinRace" / "ErinRace.esm"
output = Path(sys.argv[1]) if len(sys.argv) == 2 else root / "ErinRaceTailWingMenu" / "ErinRaceTailWingMenu.esp"
assets = (
    (root / "CatRogueArmor" / "Meshes" / "Armor" / "xgArmor" / "MGCat" / "Tail_Erin_1.nif", b"Armor\\xgArmor\\MGCat\\Tail_Erin_1.nif\x00"),
    (root / "SuccubusScoutArmor" / "Meshes" / "Armor" / "xgArmor" / "Succubus Scout" / "TailElin.nif", b"Armor\\xgArmor\\Succubus Scout\\TailElin.nif\x00"),
)


def make_red_tail(source_mesh: Path, target_mesh: Path) -> None:
    """Apply the armor's red diffuse texture to a standalone headpart mesh."""
    data = bytearray(source_mesh.read_bytes())
    original = b"textures\\armor\\xgarmor\\succubus scout\\wing1.dds"
    replacement = b"textures\\armor\\xgarmor\\succubus scout\\wing1_Red.dds"
    if data.count(original) != 1:
        raise ValueError("Expected exactly one tail diffuse texture")

    block_count = struct.unpack_from("<I", data, data.index(b"\n") + 10)[0]
    cursor = data.index(b"NiNode") - 6
    type_count = struct.unpack_from("<H", data, cursor)[0]
    cursor += 2
    block_types = []
    for _ in range(type_count):
        length = struct.unpack_from("<I", data, cursor)[0]
        cursor += 4
        block_types.append(bytes(data[cursor : cursor + length]))
        cursor += length
    type_indices = struct.unpack_from(f"<{block_count}H", data, cursor)
    cursor += 2 * block_count
    size_table = cursor
    sizes = struct.unpack_from(f"<{block_count}I", data, cursor)
    cursor += 4 * block_count
    string_count, _ = struct.unpack_from("<II", data, cursor)
    cursor += 8
    for _ in range(string_count):
        length = struct.unpack_from("<I", data, cursor)[0]
        cursor += 4 + length
    group_count = struct.unpack_from("<I", data, cursor)[0]
    cursor += 4 + 4 * group_count

    texture_offset = data.index(original)
    if struct.unpack_from("<I", data, texture_offset - 4)[0] != len(original):
        raise ValueError("Unexpected NIF texture string length")
    block_start = cursor
    for index, size in enumerate(sizes):
        if block_start <= texture_offset < block_start + size:
            if block_types[type_indices[index]] != b"BSShaderTextureSet":
                raise ValueError("Tail diffuse texture is outside its texture set")
            struct.pack_into("<I", data, size_table + 4 * index, size + len(replacement) - len(original))
            break
        block_start += size
    else:
        raise ValueError("Tail diffuse texture is outside NIF blocks")

    struct.pack_into("<I", data, texture_offset - 4, len(replacement))
    data[texture_offset : texture_offset + len(original)] = replacement
    target_mesh.parent.mkdir(parents=True, exist_ok=True)
    target_mesh.write_bytes(data)


if not source.is_file() or any(not path.is_file() for path, _ in assets):
    raise SystemExit("ErinRace.esm and all selected armor meshes are required")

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
            if b"EDID\x0d\x00TailsErinCat\x00" in data:
                donor = data
                break
        position += 24 + size
    if donor is not None:
        break
if donor is None:
    raise SystemExit("Could not find the Erin Race tail headpart template")

fields = []
position = 0
while position < len(donor):
    signature = donor[position : position + 4]
    size = struct.unpack_from("<H", donor, position + 4)[0]
    value = donor[position + 6 : position + 6 + size]
    position += 6 + size
    fields.append((signature, value))

parts = (
    (b"CatRogueErinTail\x00", b"Cat Rogue Tail\x00", 36, assets[0][1]),
    (b"SuccubusScoutErinTail\x00", b"Succubus Scout Tail Black\x00", 36, assets[1][1]),
    (b"SuccubusScoutErinTailRed\x00", b"Succubus Scout Tail Red\x00", 36,
     b"Actors\\Erin\\SuccubusScout\\TailElin_Red.nif\x00"),
)
records = []
for index, (editor_id, label, headpart_type, model) in enumerate(parts):
    body_fields = []
    for signature, original in fields:
        value = original
        if signature == b"EDID":
            value = editor_id
        elif signature == b"FULL":
            value = label
        elif signature == b"MODL":
            value = model
        elif signature == b"PNAM":
            value = struct.pack("<I", headpart_type)
        body_fields.append(signature + struct.pack("<H", len(value)) + value)
    body = b"".join(body_fields)
    records.append(struct.pack("<4sIIIIHH", b"HDPT", len(body), 0, 0x04000800 + index, 0, 44, 0) + body)

author = b"Erin Race Patch\x00"
description = b"Cat Rogue and Succubus Scout tail headparts\x00"
header_fields = [
    b"HEDR" + struct.pack("<HfII", 12, 1.7, len(records), 0x800 + len(records)),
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
make_red_tail(
    assets[1][0],
    output.parent / "Meshes" / "Actors" / "Erin" / "SuccubusScout" / "TailElin_Red.nif",
)
for stale_file in (
    output.parent / "Meshes" / "Actors" / "Erin" / "SuccubusScout" / "Wing1_Black_RaceMenu.nif",
    output.parent / "Meshes" / "Actors" / "Erin" / "SuccubusScout" / "Wing1_Red_RaceMenu.nif",
    output.parent / "Meshes" / "actors" / "character" / "facegenmorphs" / output.name / "races.ini",
    output.parent / "Meshes" / "actors" / "character" / "facegenmorphs" / output.name / "sliders" / "Erin.ini",
    output.parent / "Interface" / "Translations" / "ErinRaceTailWingMenu_english.txt",
):
    stale_file.unlink(missing_ok=True)
