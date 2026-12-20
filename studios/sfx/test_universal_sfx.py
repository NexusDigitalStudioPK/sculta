import json
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from studios.sfx.universal_sfx import DEFAULT_RECIPE, export_recipe, inspect_recipe, inspect_wav, synthesize_recipe, validate_recipe


class UniversalSfxTests(unittest.TestCase):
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

    def test_short_recipe_export_is_rejected_before_writing_under_50mb_policy(self):
        with patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 50_000_000):
            with self.assertRaisesRegex(ValueError, "50 MB final SFX masters"):
                export_recipe(DEFAULT_RECIPE, "sfx/too-short", ["wav", "json"])
        self.assertFalse(Path(self.temp.name, "sfx/too-short/sound.wav").exists())

    def test_recipe_synthesizes_and_exports_pcm_wav(self):
        result = export_recipe(DEFAULT_RECIPE, "sfx/test", ["wav", "json"])
        with wave.open(os.path.join(self.temp.name, "sfx/test/sound.wav"), "rb") as wav:
            self.assertEqual(wav.getnchannels(), 1)
            self.assertEqual(wav.getsampwidth(), 2)
            self.assertEqual(wav.getframerate(), 44100)
        self.assertIn("manifest", result["paths"])
        metrics = inspect_wav(result["paths"]["wavMaster"])
        self.assertGreater(metrics["frames"], 0)
        self.assertIn("clippingDetected", metrics)
        self.assertFalse(metrics["clippingDetected"])

    def test_deterministic_synthesis(self):
        a, ma = synthesize_recipe(DEFAULT_RECIPE)
        b, mb = synthesize_recipe(DEFAULT_RECIPE)
        self.assertEqual(a, b)
        self.assertEqual(ma["frames"], mb["frames"])

    def test_invalid_filter_is_rejected(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["layers"][0]["filter"] = {"type": "bandpass", "cutoff": 500}
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_sample_count_boundary_is_accepted_and_duration_is_bounded(self):
        max_recipe = json.loads(json.dumps(DEFAULT_RECIPE))
        max_recipe["duration"], max_recipe["sampleRate"] = 10, 48000
        normalized = validate_recipe(max_recipe)
        self.assertEqual(round(normalized["duration"] * normalized["sampleRate"]), 480000)
        max_recipe["duration"] = 10.01
        with self.assertRaises(ValueError):
            validate_recipe(max_recipe)

    def test_pitch_is_limited_by_sample_rate_nyquist(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["sampleRate"] = 8000
        bad["layers"][0]["frequency"]["start"] = 7000
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_low_sample_rate_uses_a_safe_default_filter_cutoff(self):
        low_rate = json.loads(json.dumps(DEFAULT_RECIPE))
        low_rate["sampleRate"] = 8000
        recipe = validate_recipe(low_rate)
        self.assertTrue(all(layer["filter"]["cutoff"] < 4000 for layer in recipe["layers"]))

    def test_inspection_returns_frequency_and_clipping_metrics(self):
        result = inspect_recipe(DEFAULT_RECIPE)
        self.assertTrue(result["valid"])
        self.assertIn("frequencySummary", result)
        self.assertIn("clippingDetected", result)
        self.assertIn("limiterEngaged", result)


    def test_recipe_supports_filter_sweep_and_reports_detailed_qa(self):
        recipe = json.loads(json.dumps(DEFAULT_RECIPE))
        recipe["layers"][0]["filter"]["cutoffEnd"] = 180
        pcm, metadata = synthesize_recipe(recipe)
        self.assertGreater(len(pcm), 0)
        for key in ("rmsDbfs", "dcOffset", "zeroCrossingRate", "silenceRatio", "bandEnergyShare", "quality"):
            self.assertIn(key, metadata)
        self.assertIn("polyBLEP", metadata["oscillatorBandlimiting"])

    def test_export_can_write_true_per_layer_stems(self):
        result = export_recipe(DEFAULT_RECIPE, "sfx/stem-test", ["wav", "json", "stems"])
        self.assertIn("stems", result["paths"])
        self.assertEqual(len(result["paths"]["stems"]), len(DEFAULT_RECIPE["layers"]))
        for stem in result["paths"]["stems"].values():
            self.assertTrue(Path(self.temp.name, stem["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
