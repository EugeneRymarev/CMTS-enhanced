import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cmts import textures


class AtlasTests(unittest.TestCase):
    @unittest.skipUnless(textures.BUNDLE.exists(), "HD atlases omitted in SD source archives")
    def test_repository_hd_atlases(self):
        for name, expected in textures.ATLAS.items():
            with self.subTest(name=name):
                self.assertEqual(textures.digest(textures.BUNDLE / name), expected)

    def test_missing_custom_and_repeated_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'small'
            source.mkdir()
            atlas = {}
            for name in textures.ATLAS:
                (source / name).write_bytes(name.encode())
                atlas[name] = textures.digest(source / name)
            with patch.object(textures, 'BUNDLE', source), patch.object(textures, 'ATLAS', atlas):
                folder = root / 'gfx/hd4x'
                self.assertEqual(textures.install(root), [])
                original = (folder / 'people.png').stat().st_mtime_ns
                kept = folder / 'pack.png'
                kept.write_bytes(b'custom')
                (folder / 'build.png').unlink()
                self.assertEqual(textures.install(root), [kept])
                self.assertEqual(kept.read_bytes(), b'custom')
                self.assertEqual((folder / 'people.png').stat().st_mtime_ns, original)
                self.assertEqual((folder / 'build.png').read_bytes(), b'build.png')
                (folder / 'build.png').unlink()
                (source / 'build.png').write_bytes(b'damaged')
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    textures.install(root)
                self.assertFalse((folder / 'build.png').exists())
                self.assertFalse(list(folder.glob('.cmts-*')))

    def test_unexpected_destination_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'gfx/hd4x/build.png').mkdir(parents=True)
            with self.assertRaises(ValueError):
                textures.install(root)
