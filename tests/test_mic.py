"""Run on Linux with python3 -m unittest discover -s tests."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import piano_mic as mic

CARDS = """ 2 [XiaomiPad8Pro  ]: sm8750 - Xiaomi-Pad-8-Pro
                      Xiaomi-Pad8Pro-piano-piano
"""


class TestMic(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dst = Path(folder.name) / "user"
        self.system = Path(folder.name) / "stock"
        self.stock = self.system / mic.CARD / mic.PROFILE
        self.stock.parent.mkdir(parents=True)
        self.stock.write_text("test profile")
        (self.system / "ucm.conf").touch()
        (self.system / "conf.d" / "usb").mkdir()

    def test_detect_nonzero_index(self):
        self.assertEqual(mic.card_id(CARDS), "hw:2")

    def test_unknown_device(self):
        with self.assertRaises(ValueError):
            mic.card_id(CARDS.replace("piano-piano", "something-else"))

    def test_link_and_keep_other_cards(self):
        mic.build_tree(self.system, self.dst)
        alias = self.dst / mic.CARD / (mic.LONG + ".conf")
        self.assertEqual(alias.resolve(), self.stock)
        self.assertTrue((self.dst / "conf.d/usb").is_dir())
        self.assertTrue((self.dst / "ucm.conf").samefile(self.system / "ucm.conf"))
        with self.assertRaises(FileExistsError):
            mic.build_tree(self.system, self.dst)

    def test_no_stock_profile(self):
        self.stock.unlink()
        with self.assertRaises(ValueError):
            mic.build_tree(self.system, self.dst)
        self.assertFalse(self.dst.exists())

    def test_existing_upstream_fix(self):
        (self.stock.parent / (mic.LONG + ".conf")).touch()
        with self.assertRaises(ValueError):
            mic.build_tree(self.system, self.dst)
        self.assertFalse(self.dst.exists())


if __name__ == "__main__":
    unittest.main()
