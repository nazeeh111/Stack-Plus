"""The example must reject a false claim even when its witnesses are genuine."""
import json
from pathlib import Path
import runpy
import unittest

EXAMPLE = Path(__file__).resolve().parents[1] / "examples/detector"


class DetectorExample(unittest.TestCase):
    def test_witnesses_bounds_and_conclusion(self):
        verify = runpy.run_path(str(EXAMPLE / "verify.py"))["verify"]
        answer = json.loads((EXAMPLE / "certificate.json").read_text())
        verify(answer)
        for key, bad in (("guaranteed", True), ("lower", "0"), ("upper", "1"),
                         ("low_model", answer["high_model"]), ("high_model", {"00000000": "1"})):
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify({**answer, key: bad})
