"""Run from the repository root with python -m unittest discover -s tests -v."""
import contextlib
import hashlib
import io
import os
import sys
import struct
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import patcher
from cmts import cases, game, renderer, tools
from cmts.payloads import controls_sd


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
                     patch.object(game, "build_target", side_effect=self.fake_build)):
            mock.start()
            self.addCleanup(mock.stop)

    def fake_build(self, data, mode):
        self.assertTrue(game.includes(mode, game.identify(data)))
        return self.samples[mode]

    def cli(self, *args, result=0):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            status = patcher.main([str(x) for x in args])
        self.assertEqual(status, result, out.getvalue())
        return out.getvalue()

    def test_steam_default_from_another_directory(self):
        other = self.folder.parent / "game.exe"
        other.write_bytes(self.samples["v4"])
        with (patch.object(patcher, "DEFAULT_GAME_DIR", self.folder),
              patch.object(patcher, "__file__", str(other.with_name("patcher.py"))),
              patch.object(Path, "cwd", return_value=other.parent)):
            self.assertIn(str(self.source), self.cli("--status"))
            with patch("builtins.input", return_value="1"):
                self.cli()
            self.assertEqual(self.source.read_bytes(), self.samples["all"])
            self.assertEqual(self.backup.read_bytes(), self.samples["original"])
            self.cli("--restore")
            self.assertEqual(self.source.read_bytes(), self.samples["original"])
            self.assertEqual(other.read_bytes(), self.samples["v4"])

    def test_explicit_file_or_directory_beats_steam(self):
        with patch.object(patcher, "DEFAULT_GAME_DIR", self.folder):
            custom = self.folder.parent / "other.exe"
            self.assertEqual(patcher.get_path(str(custom)), custom)
            self.assertEqual(patcher.get_path(str(custom.parent)), custom.parent / "game.exe")

    def test_missing_steam_install_falls_back_to_sibling_cwd_then_prompt(self):
        elsewhere = self.folder.parent
        with (patch.object(patcher, "DEFAULT_GAME_DIR", elsewhere / "missing"),
              patch.object(sys, "frozen", True, create=True),
              patch.object(sys, "executable", str(self.folder / "patcher.exe")),
              patch.object(Path, "cwd", return_value=elsewhere)):
            self.assertEqual(patcher.get_path(None), self.source)
            with patch.object(sys, "executable", str(elsewhere / "patcher.exe")):
                with patch.object(Path, "cwd", return_value=self.folder):
                    self.assertEqual(patcher.get_path(None), self.source)
                with patch("builtins.input", return_value=f'"{self.folder}"'):
                    self.assertIn(str(self.source), self.cli("--status"))

    def test_switch_editions_and_restore_hd_backup(self):
        hd = game.TOOL_STATES[game.CURRENT_HD][game.FULL_017]
        self.source.write_bytes(self.samples[hd])
        with patch.object(patcher.textures, 'install', return_value=[]) as install:
            self.cli(self.source, "--edition", "sd", "--patch", "tools")
            self.assertEqual(self.source.read_bytes(), self.samples[game.ALL])
            install.assert_not_called()
            self.assertEqual(self.backup.read_bytes(), self.samples[hd])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples[hd])
            self.cli(self.source, "--edition", "sd", "--patch", "all")
            self.cli(self.source, "--edition", "hd", "--patch", "tools")
            self.assertEqual(self.source.read_bytes(), self.samples[hd])
            install.assert_called_once_with(self.folder)
            self.assertEqual(self.backup.read_bytes(), self.samples[hd])

    def test_hd_textures_only_for_explicit_gameplay_installs(self):
        with patch.object(patcher.textures, "install", return_value=[]) as install:
            self.cli(self.source, "--edition", "hd", "--status")
            self.cli(self.source, "--edition", "hd", "--patch", "text")
            install.assert_not_called()
            self.cli(self.source, "--edition", "hd", "--patch", "all")
            self.assertEqual(self.source.read_bytes(), self.samples[game.TOOL_STATES[game.CURRENT_HD][game.FULL_017]])
            with patch.object(patcher, "publish") as publish:
                self.cli(self.source, "--edition", "hd", "--patch", "all")
                publish.assert_not_called()
            self.assertEqual(install.call_count, 2)
            self.assertEqual(self.backup.read_bytes(), self.samples[game.ORIGINAL])

    def test_hd_texture_error_does_not_replace_executable(self):
        with patch.object(patcher.textures, "install", side_effect=ValueError("bad atlas")):
            self.cli(self.source, "--edition", "hd", "--patch", "all", result=1)
            self.assertEqual(self.source.read_bytes(), self.samples[game.ORIGINAL])

    def test_switch_rejects_backup_with_extra_features(self):
        self.source.write_bytes(self.samples[game.TOOLS])
        self.backup.write_bytes(self.samples[game.TOOL_STATES[game.CURRENT_HD][game.FULL_017]])
        self.cli(self.source, "--restore", result=1)
        self.assertEqual(self.source.read_bytes(), self.samples[game.TOOLS])

    def test_menu(self):
        for number, mode in patcher.MENU.items():
            dest = self.folder / (mode + ".exe")
            with patch("builtins.input", return_value=str(number)):
                self.cli(self.folder, "-o", dest)
            self.assertEqual(dest.read_bytes(), self.samples[mode])
        with patch("builtins.input", return_value="7"):
            self.cli(self.source)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_flat_menu_and_unavailable_restore(self):
        for lang, first, last in (("ru", "Всё", "Выход"), ("en", "All features", "Exit")):
            with patch("builtins.input", side_effect=["6", "7"]):
                result = self.cli(self.source, "--lang", lang)
            lines = [line.strip() for line in result.splitlines() if line.startswith("  ") and line.strip()[:1].isdigit()]
            self.assertEqual([line[:2] for line in lines], [f"{i}." for i in range(1, 8)])
            self.assertEqual(lines[0], "1. " + first)
            self.assertEqual(lines[-1], "7. " + last)
            self.assertIn("FPGA", lines[3])
            self.assertIn("материнских" if lang == "ru" else "motherboard", lines[4])
            self.assertFalse(self.backup.exists())

    def test_upgrade_controls_from_older_sd_versions(self):
        self.backup.write_bytes(self.samples["original"])
        versions = [8, 9, 10, 11, 12, 13, 14, 15, 16, 18]
        for old in (state for v in versions for state in game.TOOL_STATES[v].values()):
            base = game.WITHOUT_TOOLS[old]
            self.source.write_bytes(self.samples[old])
            self.cli(self.source, "--patch", "tools")
            self.assertEqual(self.source.read_bytes(), self.samples[game.WITH_TOOLS[base]])
            self.assertEqual(self.backup.read_bytes(), self.samples["original"])
            with patch.object(patcher, "publish") as publish:
                self.cli(self.source, "--patch", "tools")
                publish.assert_not_called()

    def test_upgrade_cases_from_016(self):
        for base, old in game.PARTIAL_BOARDS.items():
            self.source.write_bytes(self.samples[old])
            self.cli(self.source, "--patch", "power")
            with_power = game.WITH_POWER.get(base, base)
            self.assertEqual(self.source.read_bytes(), self.samples[game.PARTIAL_BOARDS[with_power]])
            self.cli(self.source, "--patch", "cases")
            self.assertEqual(self.source.read_bytes(), self.samples[game.WITH_CASES[with_power]])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples[old])
            self.backup.unlink()

    def test_upgrade_cases_from_015(self):
        for base, old in game.STRICT_CASES.items():
            self.source.write_bytes(self.samples[old])
            self.cli(self.source, "--patch", "power")
            with_power = game.WITH_POWER.get(base, base)
            self.assertEqual(self.source.read_bytes(), self.samples[game.STRICT_CASES[with_power]])
            self.cli(self.source, "--patch", "cases")
            self.assertEqual(self.source.read_bytes(), self.samples[game.WITH_CASES[with_power]])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples[old])
            self.backup.unlink()

    def test_upgrade_cases_from_014(self):
        for base, old in game.OLD_CASES.items():
            self.source.write_bytes(self.samples[old])
            self.cli(self.source, "--patch", "cases")
            self.assertEqual(self.source.read_bytes(), self.samples[game.WITH_CASES[base]])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples[old])
            self.backup.unlink()

    def test_default_menu_and_restore(self):
        with patch("builtins.input", return_value="1"):
            message = self.cli(self.folder, "--lang", "ru")
        self.assertIn("game.exe.cmts.bak", message)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["all"])
        self.assertEqual(self.backup.read_bytes(), self.samples["original"])
        with patch("builtins.input", return_value="6"):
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
            self.assertEqual(self.output.read_bytes(), self.samples["ui"])
            with patch.object(patcher, "publish", side_effect=AssertionError):
                for mode in ("text", "garage"):
                    self.cli(self.source, "--patch", mode, "-o", self.output)
            self.output.unlink()
        self.assertFalse(self.backup.exists())
        self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_backup_once_and_restore(self):
        self.cli(self.source, "--patch", "garage")
        self.cli(self.source, "--patch", "text")
        self.assertEqual(self.source.read_bytes(), self.samples["ui"])
        self.assertEqual(self.backup.read_bytes(), self.samples["original"])
        with patch.object(patcher, "publish", side_effect=AssertionError):
            self.cli(self.source, "--patch", "garage", "--in-place")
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
        self.assertEqual(self.source.read_bytes(), self.samples["ui"])
        self.assertEqual(self.backup.read_bytes(), self.samples["v4"])

    def test_upgrade_with_original_backup(self):
        self.backup.write_bytes(self.samples["original"])
        for previous, expected in (("garage-v5", "garage"), ("all-v5", "ui")):
            self.source.write_bytes(self.samples[previous])
            with patch.object(patcher, "publish", wraps=patcher.publish) as write:
                self.cli(self.source, "--patch", "garage")
                self.assertEqual(self.source.read_bytes(), self.samples[expected])
                self.cli(self.source, "--patch", "garage")
                self.assertEqual(write.call_count, 1)
                self.assertEqual(write.call_args.args[0], self.source)
            self.assertEqual(self.backup.read_bytes(), self.samples["original"])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples["original"])

    def test_text_keeps_old_garage_until_explicit_upgrade(self):
        self.source.write_bytes(self.samples["garage-v5"])
        self.cli(self.source, "--patch", "text")
        self.assertEqual(self.source.read_bytes(), self.samples["all-v5"])
        self.cli(self.source, "--patch", "all")
        self.assertEqual(self.source.read_bytes(), self.samples["all"])
        self.cli(self.source, "--restore")
        self.assertEqual(self.source.read_bytes(), self.samples["garage-v5"])

    def test_cases_upgrade_preserves_existing_features_and_backup(self):
        self.backup.write_bytes(self.samples["original"])
        for previous, expected in game.WITH_CASES.items():
            self.source.write_bytes(self.samples[previous])
            with patch("builtins.input", return_value="5"):
                self.cli(self.source)
            self.assertEqual(self.source.read_bytes(), self.samples[expected])
            with patch.object(patcher, "publish") as write:
                self.cli(self.source, "--patch", "cases")
                write.assert_not_called()
            self.cli(self.source, "--patch", "all")
            self.assertEqual(self.source.read_bytes(), self.samples["all"])
            self.assertEqual(self.backup.read_bytes(), self.samples["original"])

    def test_power_upgrade_preserves_existing_features_and_backup(self):
        self.backup.write_bytes(self.samples["original"])
        for previous, expected in game.WITH_POWER.items():
            self.source.write_bytes(self.samples[previous])
            with patch("builtins.input", return_value="4"):
                self.cli(self.source)
            self.assertEqual(self.source.read_bytes(), self.samples[expected])
            with patch.object(patcher, "publish", side_effect=AssertionError):
                self.cli(self.source, "--patch", "power")
            self.cli(self.source, "--patch", "all")
            self.assertEqual(self.source.read_bytes(), self.samples["all"])
            self.assertEqual(self.backup.read_bytes(), self.samples["original"])
            self.cli(self.source, "--restore")
            self.assertEqual(self.source.read_bytes(), self.samples["original"])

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
        with patch.object(game, "build_target", return_value=b"corrupt result"):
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
            pair = game.build(images[first], second)
            self.assertEqual(game.identify(pair), "ui")
            previous = game.build(pair, "power")
            self.assertEqual(game.identify(previous), "v013")
            v017 = game.build(previous, "cases")
            self.assertEqual(game.identify(v017), "v017")
            self.assertEqual(game.build(v017, "tools"), images["all"])
            self.assertEqual(game.build(game.build(previous, "tools"), "cases"), images["all"])
            partial = game.build(images["power"], first)
            self.assertEqual(partial, game.build(images[first], "power"))
            self.assertEqual(game.build(partial, second), previous)
            self.assertEqual(game.build(game.build(images["cases"], first), second),
                             game.build(pair, "cases"))
        # Original .text must equal the other feature's output at every
        # changed site. Both together must contain the union of those edits.
        code = slice(0x400, 0x400 + 0x33C21C)
        def changes(image):
            return {i: b for i, (a, b) in enumerate(zip(data[code], image[code])) if a != b}
        text, garage, both, power, case_edits, tool_edits = (changes(images[name]) for name in game.MODES)
        self.assertTrue(text and garage)
        self.assertTrue(text.keys().isdisjoint(garage))
        self.assertTrue(power and power.keys().isdisjoint(text | garage))
        self.assertTrue(case_edits and case_edits.keys().isdisjoint(text | garage | power))
        # Calls to the appended cases section depend on the preceding sections.
        self.assertEqual({i: both[i] for i in text | garage | power}, text | garage | power)
        sites = {i for site in cases.CALLS for i in range(site - 0x1000, site - 0x1000 + 5)}
        self.assertTrue(tool_edits and tool_edits.keys().isdisjoint(text | garage | power | case_edits))
        for site in controls_sd.CALLS:
            sites.update(range(site - 0x1000, site - 0x1000 + 5))
        for rva in (0x20a4d, 0x46d60, 0x46dd4):
            sites.update(range(rva-0x1000, rva-0x1000+8))
            self.assertEqual(struct.unpack_from("<d", data, rva-0xc00)[0], 1e5)
            self.assertEqual(struct.unpack_from("<d", images["all"], rva-0xc00)[0], 1e12)
        for rva in (0x20a69, 0x2894d, 0x29102, 0x46d4b, 0x46db8, 0x99fc3):
            sites.update(range(rva-0x1000+4, rva-0x1000+8))
            disp = struct.unpack_from("<i", data, rva-0xc00+4)[0]
            self.assertEqual(rva+8+disp, 0x344878)
        self.assertEqual(struct.unpack_from("<d", controls_sd.CODE, len(controls_sd.CODE)-8)[0], 1e12)
        sites.add(0x7b02f-0x1000)
        self.assertEqual(data[0x7b02f-0xc00], 75)
        self.assertEqual(images["all"][0x7b02f-0xc00], 98)
        for site, expected in renderer._sites():
            self.assertEqual(data[site-0xc00:site-0xc00+len(expected)], expected)
            self.assertEqual(images["all"][site-0xc00:site-0xc00+len(expected)], expected)
        hd = game.build_target(data, game.TOOL_STATES[17][game.FULL_017])
        hd_plan = game.build(hd, "tools")
        self.assertEqual(game.identify(hd_plan), game.TOOL_STATES[game.CURRENT_HD][game.FULL_017])
        for version, mapping in game.TOOL_STATES.items():
            if version not in (19, "19 HD") and not str(version).startswith("19-dev"):
                continue
            expected = hd_plan if str(version).endswith(" HD") else images["all"]
            old = game.build_target(data, mapping[game.FULL_017])
            self.assertEqual(game.build(old, "tools"), expected)
            self.assertEqual(game.build(old, "all"), expected)
            self.assertIs(game.build(old, "text"), old)
        self.assertEqual(game.build(hd, "all"), hd_plan)
        self.assertIs(game.build(hd_plan, "tools"), hd_plan)
        self.assertEqual(tools.strip(hd_plan, version=game.CURRENT_HD), v017)
        self.assertIn(b"Graphics HD / SD", hd_plan)
        self.assertEqual(game.build_target(hd_plan, game.ALL), images["all"])
        self.assertEqual(game.build_target(images["all"], game.TOOL_STATES[game.CURRENT_HD][game.FULL_017]), hd_plan)
        sd = game.build_target(data, game.TOOL_STATES[18][game.FULL_017])
        self.assertEqual(game.build(sd, "tools"), images["all"])
        self.assertNotIn(b"Graphics HD / SD", images["all"])
        self.assertNotIn(b"gfx/hd4x", images["all"])
        self.assertLessEqual(both.keys() - (text | garage | power).keys(), sites)
        self.assertEqual(tools.strip(images["tools"]), data)
        self.assertEqual(cases.strip(tools.strip(images["all"])), previous)
        self.assertEqual(source.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
