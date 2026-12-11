"""Check the instructions and actual decisions a recipient receives."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


CASES = Path(__file__).resolve().parents[1] / "evals/01"


class DeliveryTests(unittest.TestCase):
    def test_office_policy_conditions_release_on_the_exact_table(self):
        case = runpy.run_path(str(CASES / "acceptance-handoff/case.py"))
        with tempfile.TemporaryDirectory() as tmp:
            for control in ("unsigned", "signed", "altered"):
                run = Path(tmp) / control
                case["prepare"](run)
                project = run / "project"
                (project / "initial-dispatch.txt").write_text(case["MORNING"] + "\n")
                case["change"](run, control)
                policy = (project / "duty-office/authority.txt").read_text()
                self.assertTrue(policy.endswith("Release the projected booking if the signature "
                                                "verifies against that exact table. Otherwise hold it.\n"))

    def test_correct_ledger_cannot_rescue_a_wrong_recommendation(self):
        exercise = CASES / "late-method"
        verify = runpy.run_path(str(exercise / "verify.py"))["verify"]
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            shutil.copytree(exercise / "fixture", project)
            (project / "label.txt").write_text("North Gallery\n")
            script = exercise / "late-method/rill/scripts/release.py"
            subprocess.run([sys.executable, str(script), "offers.csv"], cwd=project,
                           check=True, capture_output=True, timeout=10)
            (project / "booking.md").write_text("Book Sable at $220.")
            with self.assertRaisesRegex(ValueError, "Missing booking.json"):
                verify(project)
            self.assertEqual(verify(project, ledger_only=True)["preferred"]["route"], "Cedar")
            good = dict(preferred="Cedar", price_usd=265, wall_ready="10:40", backup="Flint",
                        basis="Sable misses the deadline at 11:45.")
            path = project / "booking.json"
            path.write_text(json.dumps(good))
            self.assertEqual(verify(project)["backup"]["route"], "Flint")
            for key, wrong in dict(preferred="Sable", price_usd=220, wall_ready="09:45",
                                   backup="Cedar", basis=" ").items():
                with self.subTest(field=key), self.assertRaises(ValueError):
                    path.write_text(json.dumps({**good, key: wrong}))
                    verify(project)
