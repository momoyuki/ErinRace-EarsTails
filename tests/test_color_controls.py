from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ColorControlsTest(unittest.TestCase):
    def test_bundle_compiles_ear_and_cat_tail_color_controls(self) -> None:
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            output = Path(directory) / "ErinRaceMenuAddons"
            subprocess.run(
                [sys.executable, str(ROOT / "tools" / "build_erin_racemenu_bundle.py"), str(output)],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            script = (output / "Scripts" / "Source" / "RaceMenuErinMisc.psc").read_text()
            self.assertTrue((output / "Scripts" / "RaceMenuErinMisc.pex").is_file())
            self.assertIn('RegisterForModEvent("RSM_HairColorChange"', script)
            self.assertIn("NiOverride.AddNodeOverrideInt", script)
            self.assertIn('"mimi"', script)
            self.assertIn('"Cat Tail"', script)
            self.assertIn("$ERIN_RSM_EAR_RED", script)
            self.assertIn("$ERIN_RSM_TAIL_RED", script)
            self.assertNotIn("SuccubusWings", script)
            self.assertNotIn("EquipItem", script)


if __name__ == "__main__":
    unittest.main()
