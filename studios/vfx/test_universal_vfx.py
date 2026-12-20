import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios.vfx.universal_vfx import DEFAULT_RECIPE, _simulate, export_recipe, inspect_png, inspect_recipe, validate_recipe


class UniversalVfxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_policy_test_patch = patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 1)
        cls._media_policy_test_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls._media_policy_test_patch.stop()
        super().tearDownClass()
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("SCULTA_STUDIOS_OUTPUT")
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name

    def tearDown(self):
        if self.old is None:
            os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)
        else:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = self.old
        self.temp.cleanup()

    def test_recipe_validation_and_preview_exports(self):
        result = export_recipe(DEFAULT_RECIPE, "vfx/test")
        self.assertIn("flipbook", result["paths"])
        self.assertIn("preview4View", result["paths"])
        self.assertIn("manifest", result["paths"])
        self.assertTrue(Path(self.temp.name, result["paths"]["flipbook"]).is_file())
        preview = inspect_png(result["paths"]["preview4View"])
        self.assertEqual((preview["width"], preview["height"]), (192, 192))
        self.assertTrue(preview["hasAlpha"])
        self.assertEqual(json.loads(Path(self.temp.name, result["paths"]["manifest"]).read_text())["schema"], "sculta.vfx/1")

    def test_undersized_final_atlas_is_removed_after_size_gate_failure(self):
        with patch("studios.vfx.universal_vfx.validate_final_media",
                   side_effect=ValueError("below 50 MB")):
            with self.assertRaisesRegex(ValueError, "below 50 MB"):
                export_recipe(DEFAULT_RECIPE, "vfx/too-small", ["png"])
        self.assertFalse(Path(self.temp.name, "vfx/too-small/flipbook.png").exists())

    def test_curve_times_must_be_monotonic(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["appearance"]["sizeCurve"][1]["time"] = 0
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_emitter_count_is_bounded(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["emitter"]["burst"] = 1501
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_total_particle_budget_is_enforced(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["emitter"]["rate"] = 500
        bad["simulation"]["duration"] = 10
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_engine_adapters_are_optional_scaffolds(self):
        result = export_recipe(DEFAULT_RECIPE, "vfx/roblox", ["json"], "roblox")
        adapter = Path(self.temp.name, result["paths"]["adapter"]).read_text()
        self.assertIn("ParticleEmitter", adapter)
        self.assertIn("effect.json", adapter)

        unreal = export_recipe(DEFAULT_RECIPE, "vfx/unreal", ["json"], "unreal")
        config = json.loads(Path(self.temp.name, unreal["paths"]["adapter"]).read_text())
        self.assertEqual(config["type"], "unreal-niagara-sprite-config")
        self.assertIn("Niagara", config["module"])

    def test_inspection_reports_particle_and_frame_summary(self):
        result = inspect_recipe(DEFAULT_RECIPE)
        self.assertTrue(result["valid"])
        self.assertGreater(result["particlesSimulated"], 0)
        self.assertGreater(result["frameCount"], 1)


    def test_particle_renderer_shapes_are_selectable_and_report_quality(self):
        outputs = {}
        for shape in ("soft_disc", "streak", "diamond", "ring", "shard"):
            recipe = json.loads(json.dumps(DEFAULT_RECIPE))
            recipe["appearance"]["particleShape"] = shape
            recipe["appearance"]["stretch"] = 4.5
            frames, stats = _simulate(validate_recipe(recipe))
            outputs[shape] = bytes(frames[8])
            self.assertIn("maxEdgeCoverage", stats["quality"])
            self.assertIn("maxFrameDelta", stats["quality"])
            self.assertTrue(stats["quality"]["visualInspectionRequired"])
        self.assertEqual(len(set(outputs.values())), len(outputs))

    def test_invalid_particle_shape_is_rejected(self):
        recipe = json.loads(json.dumps(DEFAULT_RECIPE))
        recipe["appearance"]["particleShape"] = "blob"
        with self.assertRaises(ValueError):
            validate_recipe(recipe)


if __name__ == "__main__":
    unittest.main()
