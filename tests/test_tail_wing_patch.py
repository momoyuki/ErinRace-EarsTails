from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TailWingPatchTest(unittest.TestCase):
    def test_builds_only_three_tails(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceTailWingMenu.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_tail_wing_patch.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            plugin = output.read_bytes()
            self.assertEqual(plugin[:4], b"TES4")
            header_size = struct.unpack_from("<I", plugin, 4)[0]
            header = plugin[24 : 24 + header_size]
            self.assertIn(b"ErinRace.esm\0", header)
            self.assertEqual(header.count(b"MAST"), 4)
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
            self.assertEqual([r[:4] for r in records], [b"HDPT"] * 3)
            self.assertEqual(
                [struct.unpack_from("<I", r, 12)[0] for r in records],
                [0x04000800, 0x04000801, 0x04000802],
            )
            data = [r[24:] for r in records]
            self.assertIn(b"Tail_Erin_1.nif\0", data[0])
            self.assertIn(b"TailElin.nif\0", data[1])
            self.assertIn(b"TailElin_Red.nif\0", data[2])
            self.assertIn(b"Succubus Scout Tail Black\0", data[1])
            self.assertIn(b"Succubus Scout Tail Red\0", data[2])
            for body in data:
                self.assertIn(b"PNAM\x04\x00\x24\x00\x00\x00", body)
            for body in data:
                self.assertIn(b"RNAM\x04\x00\x02\x18\x00\x03", body)
                self.assertNotIn(b"Wing", body)

    def test_red_tail_mesh_uses_source_red_diffuse_texture(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceTailWingMenu.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_tail_wing_patch.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            red_mesh = output.parent / "Meshes" / "Actors" / "Erin" / "SuccubusScout" / "TailElin_Red.nif"
            data = red_mesh.read_bytes().lower()
            self.assertIn(b"textures\\armor\\xgarmor\\succubus scout\\wing1_red.dds", data)
            self.assertIn(b"textures\\armor\\xgarmor\\succubus scout\\wing1_n.dds", data)
            self.assertNotIn(b"textures\\armor\\xgarmor\\succubus scout\\wing1.dds", data)

    def test_legacy_wing_meshes_are_not_generated(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceTailWingMenu.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_tail_wing_patch.py"), str(output)],
                cwd=ROOT, check=True, capture_output=True,
            )
            for color in ("Black", "Red"):
                path = output.parent / "Meshes" / "Actors" / "Erin" / "SuccubusScout" / f"Wing1_{color}_RaceMenu.nif"
                self.assertFalse(path.exists())

    def test_does_not_register_broken_headpart_wing_slider(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceTailWingMenu.esp"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_tail_wing_patch.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            config = output.parent / "Meshes" / "actors" / "character" / "facegenmorphs" / output.name
            self.assertFalse((config / "races.ini").exists())
            self.assertFalse((config / "sliders" / "Erin.ini").exists())


if __name__ == "__main__":
    unittest.main()
