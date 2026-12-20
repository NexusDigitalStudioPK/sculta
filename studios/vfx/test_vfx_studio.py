import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios.vfx.vfx_studio import PRESETS, generate_flipbook


class VfxStudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_policy_test_patch = patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 1)
        cls._media_policy_test_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls._media_policy_test_patch.stop()
        super().tearDownClass()
    def test_generates_transparent_flipbook_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("explosion", temp, frames=4, resolution=32, columns=2, seed=9, tint=(255, 160, 80))
            png = Path(result["png"]).read_bytes()
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual((result["width"], result["height"]), (80, 80))
            self.assertEqual(manifest["flipbook"]["frames"], 4)
            self.assertEqual(manifest["flipbook"]["rows"], 2)
            self.assertEqual(manifest["flipbook"]["paddingPixels"], 4)
            self.assertEqual(manifest["flipbook"]["frameWidth"], 40)
            self.assertEqual(manifest["texture"]["channels"], "RGBA")
            self.assertEqual(manifest["tint"], [255, 160, 80])
            self.assertFalse(manifest["flipbook"]["loop"])
            self.assertGreater(len(png), 100)

    def test_undersized_final_atlas_is_removed_after_size_gate_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.vfx.vfx_studio.validate_final_media",
                       side_effect=ValueError("below 50 MB")):
                with self.assertRaisesRegex(ValueError, "below 50 MB"):
                    generate_flipbook("explosion", temp, frames=4, resolution=32, columns=2)
            self.assertFalse(Path(temp, "explosion_flipbook.png").exists())
            self.assertFalse(Path(temp, "effect.json").exists())

    def test_roblox_engine_writes_config_scaffold(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("fire", temp, frames=4, resolution=32, columns=2, engine="roblox")
            config = Path(temp, "EffectConfig.lua")
            self.assertTrue(config.exists())
            self.assertIn("REPLACE_WITH_UPLOADED_ASSET_ID", config.read_text(encoding="utf-8"))
            self.assertEqual(result["engine"], "roblox")

    def test_only_periodic_effects_are_marked_loopable(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("energy", temp, frames=4, resolution=32, columns=2)
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertTrue(manifest["flipbook"]["loop"])

    def test_invalid_tint_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_flipbook("magic", temp, tint=(300, 0, 0))

    def test_invalid_resolution_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_flipbook("magic", temp, resolution=12)


    def test_every_effect_preset_renders_with_engine_profiles(self):
        for preset in PRESETS:
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(preset, temp, frames=4, resolution=32, columns=2, seed=17)
                manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
                self.assertIn(manifest["quality"]["status"], {"pass", "review"})
                self.assertGreater(manifest["quality"]["changedFrameTransitions"], 0)
                self.assertEqual(set(manifest["engineProfiles"]), {"generic", "roblox", "unity", "unreal", "godot", "web"})
                self.assertTrue(Path(result["quality"]).is_file())
                self.assertTrue(Path(result["preview"]).is_file())

    def test_seed_is_deterministic(self):
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            a = Path(generate_flipbook("lightning", one, frames=6, resolution=32, columns=3, seed=42)["png"]).read_bytes()
            b = Path(generate_flipbook("lightning", two, frames=6, resolution=32, columns=3, seed=42)["png"]).read_bytes()
            self.assertEqual(a, b)

    def test_roblox_profile_contains_flipbook_grid(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("explosion", temp, frames=24, resolution=32, columns=4, engine="roblox")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["engineProfiles"]["roblox"]["flipbook"]["sizeY"], 6)
            self.assertEqual(manifest["engineProfiles"]["roblox"]["flipbook"]["mode"], "OneShot")

    def test_atlas_padding_is_transparent(self):
        import struct
        import zlib
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("explosion", temp, frames=4, resolution=32, columns=2, padding=4)
            data = Path(result["png"]).read_bytes()
            width, height = struct.unpack(">II", data[16:24])
            pos = 8
            compressed = bytearray()
            while pos < len(data):
                size = struct.unpack(">I", data[pos:pos+4])[0]
                kind = data[pos+4:pos+8]
                payload = data[pos+8:pos+8+size]
                if kind == b"IDAT":
                    compressed.extend(payload)
                pos += 12 + size
            raw = zlib.decompress(bytes(compressed))
            stride = width * 4
            # All gutter pixels in the first row and column must remain transparent.
            self.assertEqual(raw[0], 0)  # PNG filter type None
            self.assertEqual(raw[1+3], 0)
            self.assertEqual(raw[1+(width-1)*4+3], 0)
            self.assertEqual(raw[(height-1)*(stride+1)+1+3], 0)

    def test_roblox_one_shot_sets_particle_lifetime_from_frame_count(self):
        with tempfile.TemporaryDirectory() as temp:
            generate_flipbook("explosion", temp, frames=24, resolution=32, columns=4, fps=24, engine="roblox")
            config = Path(temp, "EffectConfig.lua").read_text(encoding="utf-8")
            self.assertIn('FlipbookMode = "OneShot"', config)
            self.assertIn("LifetimeMin = 1.0, LifetimeMax = 1.0", config)

    def test_water_splash_keeps_a_readable_visible_footprint(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("water_splash", temp, frames=8, resolution=64, columns=4, seed=19)
            report = json.loads(Path(result["quality"]).read_text(encoding="utf-8"))
            self.assertGreater(report["summary"]["coverage"]["mean"], 0.08)
            self.assertGreater(report["summary"]["changedFrameTransitions"], 0)


    def test_loop_flags_match_actual_motion_and_seams_are_bounded(self):
        for preset in ("energy", "magic", "portal", "shield"):
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(preset, temp, frames=8, resolution=32, columns=4, seed=11)
                manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
                self.assertTrue(manifest["flipbook"]["loop"])
                self.assertIsNotNone(manifest["temporalQA"]["loopSeamMeanAbs"])
                self.assertLess(manifest["temporalQA"]["loopSeamMeanAbs"], 0.12)
        for preset in ("poison", "projectile_trail"):
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(preset, temp, frames=8, resolution=32, columns=4, seed=11)
                manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
                self.assertFalse(manifest["flipbook"]["loop"])
                self.assertIsNone(manifest["temporalQA"]["loopSeamMeanAbs"])

    def test_turbulent_field_effects_have_volume_and_temporal_metrics(self):
        for preset in ("fire", "smoke", "dust", "poison"):
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(preset, temp, frames=8, resolution=40, columns=4, seed=23)
                manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
                self.assertGreater(manifest["quality"]["coverage"]["mean"], 0.005)
                self.assertIn("maxFrameDelta", manifest["quality"])
                self.assertIn("edgeCoverage", json.loads(Path(result["quality"]).read_text())["frameReports"][0])

    def test_lightning_animation_does_not_randomly_reseed_its_bolt_each_frame(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("lightning", temp, frames=12, resolution=48, columns=4, seed=37)
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertLess(manifest["temporalQA"]["maxFrameDelta"], 0.2)


if __name__ == "__main__":
    unittest.main()
