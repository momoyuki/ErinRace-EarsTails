from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BundleTest(unittest.TestCase):
    def test_builds_one_plugin_with_ears_and_tails_only(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceMenuAddons"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_erin_racemenu_bundle.py"), str(output)],
                cwd=ROOT, check=True, capture_output=True,
            )
            plugins = list(output.glob("*.esp"))
            self.assertEqual([plugin.name for plugin in plugins], ["ErinRaceMenuAddons.esp"])
            data = plugins[0].read_bytes()
            self.assertNotIn(b"SuccubusScoutErinWings", data)
            offset = 24 + struct.unpack_from("<I", data, 4)[0] + 24
            records = []
            while offset < len(data):
                size = 24 + struct.unpack_from("<I", data, offset + 4)[0]
                records.append(data[offset : offset + size])
                offset += size
            self.assertEqual(len(records), 6)
            self.assertEqual(
                [struct.unpack_from("<I", record, 12)[0] for record in records],
                [0x04000800 + index for index in range(6)],
            )
            self.assertTrue((output / "Meshes/Actors/Erin/CatRogueRaceMenu/outer.nif").is_file())
            self.assertTrue((output / "Meshes/Actors/Erin/SuccubusScout/TailElin_Red.nif").is_file())
            self.assertFalse((output / "Meshes/Actors/Erin/SuccubusScout/Wing1_Red_RaceMenu.nif").exists())
            self.assertTrue((output / "Scripts/RaceMenuErinMisc.pex").is_file())


if __name__ == "__main__":
    unittest.main()
