from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CatRogueEarPatchTest(unittest.TestCase):
    def test_builds_headpart_for_erin_ear_slider(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "CatRogueErinEars.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_cat_rogue_ear_patch.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            plugin = output.read_bytes()
            self.assertEqual(plugin[:4], b"TES4")
            header_size = struct.unpack_from("<I", plugin, 4)[0]
            header = plugin[24 : 24 + header_size]
            header_fields = []
            position = 0
            while position < len(header):
                field = header[position : position + 4]
                size = struct.unpack_from("<H", header, position + 4)[0]
                value = header[position + 6 : position + 6 + size]
                header_fields.append((field, value))
                position += 6 + size
            self.assertEqual(position, len(header))
            self.assertEqual(
                [value for field, value in header_fields if field == b"MAST"],
                [b"Skyrim.esm\0", b"Dawnguard.esm\0", b"Dragonborn.esm\0", b"ErinRace.esm\0"],
            )
            group = plugin[24 + header_size :]
            self.assertEqual(group[:4], b"GRUP")
            self.assertEqual(group[8:12], b"HDPT")
            self.assertEqual(struct.unpack_from("<I", group, 4)[0], len(group))
            records = []
            position = 24
            while position < len(group):
                size = struct.unpack_from("<I", group, position + 4)[0]
                records.append(group[position : position + 24 + size])
                position += 24 + size
            self.assertEqual(position, len(group))
            self.assertEqual([record[:4] for record in records], [b"HDPT"] * 3)
            self.assertEqual(
                [struct.unpack_from("<I", record, 12)[0] for record in records],
                [0x04000800, 0x04000801, 0x04000802],
            )
            main = records[0][24:]
            self.assertIn(b"CatRogueErinEars\0", main)
            self.assertIn(b"PNAM\x04\x00\x23\x00\x00\x00", main)
            self.assertIn(b"DATA\x01\x00\x05", main)
            self.assertIn(b"HNAM\x04\x00\x01\x08\x00\x04", main)
            self.assertIn(b"HNAM\x04\x00\x02\x08\x00\x04", main)
            for record in records[1:]:
                self.assertIn(b"PNAM\x04\x00\x00\x00\x00\x00", record)
                self.assertIn(b"DATA\x01\x00\x09", record)
            for record in records:
                self.assertIn(b"RNAM\x04\x00\x02\x18\x00\x03", record)

    def test_each_surface_is_a_separate_reachable_mesh(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "CatRogueErinEars.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_cat_rogue_ear_patch.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            for name, shape in (("outer", 15), ("inner", 21), ("fur", 28)):
                mesh = output.parent / "Meshes" / "Actors" / "Erin" / "CatRogueRaceMenu" / f"{name}.nif"
                data = mesh.read_bytes()
                self.assertTrue(data.startswith(b"Gamebryo File Format"))
                self.assertIn(b"textures\\armor\\xgarmor\\mgcat\\catear_d.dds", data)
                self.assertIn(b"textures\\armor\\xgarmor\\mgcat\\catear_n.dds", data)
                # A headpart loads the first reachable shape. Each file must
                # expose exactly its own surface under Scene Root.
                # This source NIF has a 751-byte header and a 72-byte root prefix.
                self.assertEqual(struct.unpack_from("<I", data, 305)[0], 120)
                self.assertEqual(struct.unpack_from("<I", data, 751 + 72)[0], 10)
                children = struct.unpack_from("<10I", data, 751 + 76)
                self.assertEqual(children[-1], shape)


if __name__ == "__main__":
    unittest.main()
