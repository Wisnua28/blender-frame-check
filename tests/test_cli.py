import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


class FrameCheckCLI(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.script = Path(__file__).resolve().parents[1] / "frame_check.py"

    def check(self, *args):
        return subprocess.run(
            [sys.executable, str(self.script), str(self.folder), "--start", "1", "--end", "1",
             "--width", "8", "--height", "8", *args],
            capture_output=True, text=True, check=False,
        )

    def test_clean_and_missing_text(self):
        Image.new("RGB", (8, 8)).save(self.folder / "0001.png")
        self.assertEqual(self.check().returncode, 0)
        result = self.check("--end", "2")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.splitlines(), ["0002.png: hilang", "2 frame diperiksa, 1 bermasalah."])

    def test_json_multiple_defects(self):
        Image.new("RGB", (7, 8)).save(self.folder / "0001.png")
        Image.new("RGB", (8, 8)).save(self.folder / "0002.png", format="JPEG")
        path = self.folder / "0003.png"
        Image.new("RGB", (8, 8)).save(path)
        path.write_bytes(path.read_bytes()[:-1])
        (self.folder / "0004.png").mkdir()
        result = self.check("--end", "5", "--format", "json")
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual((report["checked"], report["failed"]), (5, 5))
        self.assertEqual([row["status"] for row in report["issues"]],
                         ["size", "invalid", "invalid", "unreadable", "missing"])

    def test_prefix_digits_and_step(self):
        for number in [1, 3, 5]:
            Image.new("RGB", (8, 8)).save(self.folder / f"shot_{number:03}.png")
        result = self.check("--prefix", "shot_", "--digits", "3", "--end", "6", "--step", "2",
                            "--format", "json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"checked": 3, "failed": 0, "issues": []})

    def test_invalid_arguments(self):
        for args in [("--step", "0"), ("--end", "0"), ("--prefix", "../")]:
            with self.subTest(args=args):
                self.assertEqual(self.check(*args).returncode, 2)
