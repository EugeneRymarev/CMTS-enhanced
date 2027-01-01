"""The revision catalog must work without an installed game or HD assets."""
import unittest

from cmts import game
from cmts.catalog import CURRENT_HD, CURRENT_SD, REVISIONS


class CatalogTests(unittest.TestCase):
    def test_revisions_cover_the_same_base_builds(self):
        seen = set(game.WITH_TOOLS)
        for version, entry in REVISIONS.items():
            with self.subTest(version=version):
                self.assertEqual(entry.payload.RESULTS.keys(), game.WITH_TOOLS.keys())
                states = game.TOOL_STATES[version]
                for base, state in states.items():
                    self.assertNotIn(state, seen)
                    seen.add(state)
                    self.assertEqual(game.WITHOUT_TOOLS[state], base)
                    self.assertEqual(game.TOOL_REVISION[state], version)
                    self.assertEqual(game.SHA256[state], entry.payload.RESULTS[base][0])
        self.assertEqual(seen, game.SHA256.keys())

    def test_upgrade_preserves_graphics_for_every_revision(self):
        for version, states in game.TOOL_STATES.items():
            with self.subTest(version=version):
                expected = CURRENT_HD if version == 17 or str(version).endswith(" HD") else CURRENT_SD
                for base, state in states.items():
                    self.assertEqual(game.combine(state, game.TOOLS), game.TOOL_STATES[expected][base])
