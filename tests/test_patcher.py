"""Run from the repository root with python -m unittest discover -s tests -v."""
import contextlib
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cmts531 as game
import patcher


class FileTests(unittest.TestCase):
    """Synthetic files exercise CLI, safety and state transitions without a game."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "Игры с пробелами"
        self.folder.mkdir()
        self.source = self.folder / "game.exe"
        self.output = self.folder / "game-ui.exe"
        self.backup = self.folder / "game.exe.cmts.bak"
        self.samples = {k: ("fixture-" + k).encode() for k in game.SHA256}
        self.source.write_bytes(self.samples["original"])
        hashes = {k: hashlib.sha256(v).hexdigest() for k, v in self.samples.items()}
        for mock in (patch.object(game, "SHA256", hashes),
                     patch.object(game, "build", side_effect=self.fake_build)):
            mock.start()
            self.addCleanup(mock.stop)

    def fake_build(self, data, mode):
        return self.samples[game.combine(game.identify(data), mode)]

    def cli(self, *args, result=0):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            status = patcher.main([str(x) for x in args])
        self.assertEqual(status, result, out.getvalue())
        return out.getvalue()

    def test_menu(self):
        for number, mode in enumerate(game.MODES, 1):
            dest = self.folder / (mode + ".exe")
            with patch("builtins.input", return_value=str(number)):
                self.cli(self.folder, "-o", dest)
            self.assertEqual(dest.read_bytes(), self.samples[mode])
        with patch("builtins.input", return_value="0"):
            self.cli(self.source)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_default_menu_and_restore(self):
        with patch("builtins.input", return_value="3"):
            message = self.cli(self.folder, "--lang", "ru")
        self.assertIn("game.exe.cmts.bak", message)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["all"])
        self.assertEqual(self.backup.read_bytes(), self.samples["original"])
        with patch("builtins.input", return_value="4"):
            self.cli(self.source)
        self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_default_ignores_old_copy_and_backs_up_first(self):
        self.output.write_bytes(self.samples["all"])
        with patch.object(patcher, "publish", wraps=patcher.publish) as write:
            self.cli(self.folder, "--patch", "garage")
            self.assertEqual([call.args[0] for call in write.call_args_list],
                             [self.backup, self.source])
        self.assertEqual(self.output.read_bytes(), self.samples["all"])
        self.assertEqual(self.source.read_bytes(), self.samples["garage"])
        self.assertEqual(self.backup.read_bytes(), self.samples["original"])

    def test_backup_failure_prevents_install(self):
        with patch.object(patcher, "publish", side_effect=PermissionError("read-only")) as write:
            self.cli(self.source, "--patch", "text", result=1)
            self.assertEqual(write.call_count, 1)
            self.assertEqual(write.call_args.args[0], self.backup)
        self.assertEqual(self.source.read_bytes(), self.samples["original"])
        self.assertFalse(self.output.exists())

    def test_copy_additive_and_already_applied(self):
        for first, second in (("text", "garage"), ("garage", "text")):
            self.cli(self.source, "--patch", first, "-o", self.output)
            self.assertEqual(self.output.read_bytes(), self.samples[first])
            with patch.object(patcher, "publish", side_effect=AssertionError):
                result = self.cli(self.source, "--patch", first, "--lang", "ru", "-o", self.output)
                self.assertIn("Уже применено", result)
            self.cli(self.source, "--patch", second, "-o", self.output)
            self.assertEqual(self.output.read_bytes(), self.samples["all"])
            with patch.object(patcher, "publish", side_effect=AssertionError):
                for mode in game.MODES:
                    self.cli(self.source, "--patch", mode, "-o", self.output)
            self.output.unlink()
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_backup_once_and_restore(self):
        self.cli(self.source, "--patch", "garage")
        self.cli(self.source, "--patch", "text")
        self.assertEqual(self.source.read_bytes(), self.samples["all"])
        self.assertEqual(self.backup.read_bytes(), self.samples["original"])
        with patch.object(patcher, "publish", side_effect=AssertionError):
            self.cli(self.source, "--patch", "all", "--in-place")
            self.cli(self.source, "--patch", "text")
        self.cli(self.source, "--restore")
        self.assertEqual(self.source.read_bytes(), self.samples["original"])
        self.assertEqual(self.backup.read_bytes(), self.source.read_bytes())
        with patch.object(patcher, "publish", side_effect=AssertionError):
            self.cli(self.source, "--restore")

    def test_legacy_upgrade(self):
        self.source.write_bytes(self.samples["v4"])
        self.cli(self.source, "--patch", "text")
        self.assertEqual(self.source.read_bytes(), self.samples["v4"])
        self.assertFalse(self.backup.exists())
        self.cli(self.source, "--patch", "garage")
        self.assertEqual(self.source.read_bytes(), self.samples["all"])
        self.assertEqual(self.backup.read_bytes(), self.samples["v4"])

    def test_status_and_unknown_files(self):
        self.assertIn("original", self.cli(self.source, "--lang", "en", "--status"))
        self.assertFalse(self.output.exists())
        self.output.write_bytes(b"unrelated")
        self.cli(self.source, "--patch", "all", "-o", self.output, result=1)
        self.assertEqual(self.output.read_bytes(), b"unrelated")
        self.output.write_bytes(self.source.read_bytes())
        self.cli(self.source, "--patch", "all", "-o", self.output, result=1)
        self.assertEqual(self.output.read_bytes(), self.source.read_bytes())
        self.cli(self.source, "--patch", "all", "-o", self.source, result=1)
        self.source.write_bytes(b"unknown version")
        self.cli(self.source, "--in-place", "--patch", "all", result=1)
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.source.read_bytes(), b"unknown version")

    def test_backup_conflict(self):
        self.cli(self.source, "--restore", result=1)
        for invalid in (b"damaged", self.samples["garage"]):
            self.backup.write_bytes(invalid)
            self.cli(self.source, "--patch", "text", result=1)
            self.cli(self.source, "--restore", result=1)
            self.assertEqual(self.source.read_bytes(), self.samples["original"])
            self.assertEqual(self.backup.read_bytes(), invalid)

    def test_locked_file_and_bad_result(self):
        with patch.object(game, "build", return_value=b"corrupt result"):
            self.cli(self.source, "--in-place", "--patch", "all", result=1)
        self.assertFalse(self.backup.exists())
        with patch.object(os, "replace", side_effect=PermissionError("busy")):
            self.cli(self.source, "--in-place", "--patch", "all", result=1)
        self.assertEqual(self.source.read_bytes(), self.samples["original"])
        self.assertEqual(self.source.read_bytes(), self.backup.read_bytes())
        self.assertFalse(list(self.folder.glob(".cmts-*")))

    def test_changed_destination(self):
        self.output.write_bytes(self.samples["garage"])
        with self.assertRaises(patcher.PatchError):
            patcher.publish(self.output, self.samples["all"], self.samples["text"], 0o755)
        self.assertEqual(self.output.read_bytes(), self.samples["garage"])


class BuildTests(unittest.TestCase):
    def test_unknown_input(self):
        with self.assertRaises(ValueError):
            game.build(b"MZ" + bytes(game.ORIGINAL_SIZE - 2), "all")

    @unittest.skipUnless(os.getenv("CMTS_ORIGINAL"), "Set CMTS_ORIGINAL to test a local game.exe")
    def test_supported_build(self):
        source = Path(os.environ["CMTS_ORIGINAL"])
        data = source.read_bytes()
        self.assertEqual(game.identify(data), "original")
        images = {name: game.build(data, name) for name in game.MODES}
        for name, image in images.items():
            self.assertEqual(game.identify(image), name)
            self.assertIs(game.build(image, name), image)
            self.assertIs(game.build(images["all"], name), images["all"])
        for first, second in (("text", "garage"), ("garage", "text")):
            self.assertEqual(game.build(images[first], second), images["all"])
        # Original .text must equal the other feature's output at every
        # changed site. Both together must contain the union of those edits.
        code = slice(0x400, 0x400 + 0x33C21C)
        def changes(image):
            return {i: b for i, (a, b) in enumerate(zip(data[code], image[code])) if a != b}
        text, garage, both = (changes(images[name]) for name in game.MODES)
        self.assertTrue(text and garage)
        self.assertTrue(text.keys().isdisjoint(garage))
        self.assertEqual(text | garage, both)
        self.assertEqual(source.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
