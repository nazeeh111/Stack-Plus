"""Local-only TLC checks. External inputs are optional and never downloaded by tests."""
from pathlib import Path
import os
import runpy
import shutil
import subprocess
import tempfile
import unittest
import zipfile

RECIPE = Path(__file__).resolve().parents[1] / "recipes/local-tlc"
TOOL = runpy.run_path(str(RECIPE / "build.py"))


class LocalTLC(unittest.TestCase):
    def test_refuses_drift_and_existing_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            jar = root / "tla2tools.jar"
            jar.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Digest mismatch"):
                TOOL["build"](root, root, "unused")
            target = root / TOOL["OUTPUT"]
            self.assertFalse(target.exists())
            target.write_bytes(b"unrelated")
            with self.assertRaises(FileExistsError):
                TOOL["build"](root, root, "unused")
            self.assertEqual(target.read_bytes(), b"unrelated")
            self.assertEqual(jar.read_bytes(), b"changed")

    @unittest.skipUnless(os.environ.get("TLC_LOCAL_KIT"), "needs an offline TLC source kit")
    def test_compile_and_check_both_outcomes(self):
        kit = Path(os.environ["TLC_LOCAL_KIT"]).resolve()
        with tempfile.TemporaryDirectory(prefix="TLC local ") as temp:
            root = Path(temp)
            for name in ("tla2tools.jar", *TOOL["SOURCES"]):
                shutil.copyfile(kit / name, root / name)
            for name in ("CheckEdit.tla", "CheckEdit.cfg", "LoseEdit.cfg"):
                shutil.copyfile(RECIPE / name, root / name)
            source = root / "MultiFPSet.java"
            original = source.read_bytes()
            source.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "Digest mismatch"):
                TOOL["build"](root, root, "unused")
            source.write_bytes(original)
            output = TOOL["build"](root, root, "javac")
            with zipfile.ZipFile(output) as jar:
                self.assertEqual(set(jar.namelist()), {"META-INF/MANIFEST.MF", "License.txt",
                    "tlc2/tool/fp/FPSet.class", "tlc2/tool/fp/MultiFPSet.class"})
            command = ["java", "-Xmx256m", "-cp", str(output), "tlc2.TLC", "-workers", "1", "-fp", "0"]
            for name, code in (("CheckEdit", 0), ("LoseEdit", 12)):
                result = subprocess.run([*command, "-config", name + ".cfg", "CheckEdit.tla"],
                                        cwd=root, text=True, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                if code == 0:
                    self.assertIn("6 distinct states found, 0 states left on queue", result.stdout)
                else:
                    self.assertIn("Invariant KeepEdit is violated", result.stdout)
                    self.assertIn("edit = TRUE", result.stdout)
                    self.assertIn('phase = "written"', result.stdout)
