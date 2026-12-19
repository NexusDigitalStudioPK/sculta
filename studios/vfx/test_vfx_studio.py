import json
import tempfile
import unittest
from pathlib import Path

from studios.vfx.vfx_studio import generate_flipbook


class VfxStudioTests(unittest.TestCase):
    def test_generates_transparent_flipbook_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("explosion", temp, frames=4, resolution=32, columns=2, seed=9)
            png = Path(result["png"]).read_bytes()
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual((result["width"], result["height"]), (64, 64))
            self.assertEqual(manifest["flipbook"]["frames"], 4)
            self.assertEqual(manifest["flipbook"]["rows"], 2)
            self.assertEqual(manifest["texture"]["channels"], "RGBA")
            self.assertGreater(len(png), 100)

    def test_roblox_engine_writes_config_scaffold(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("fire", temp, frames=4, resolution=32, columns=2, engine="roblox")
            config = Path(temp, "EffectConfig.lua")
            self.assertTrue(config.exists())
            self.assertIn("REPLACE_WITH_UPLOADED_ASSET_ID", config.read_text(encoding="utf-8"))
            self.assertEqual(result["engine"], "roblox")

    def test_invalid_resolution_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_flipbook("magic", temp, resolution=12)


if __name__ == "__main__":
    unittest.main()
