import json
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

from studios.creative_studio import build_project


class CreativeStudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_policy_test_patch = patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 1)
        cls._media_policy_test_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls._media_policy_test_patch.stop()
        super().tearDownClass()
    def _brief(self, engine="generic"):
        return {
            "project": "Demo Game",
            "event_id": "heavy-impact",
            "engine": engine,
            "event": {"onsetSeconds": 0.0, "cooldownSeconds": 0.8},
            "geometry": {"code": 'units("m")\nbody = box(4, 2, 1)'},
            "vfx": [
                {"name": "shockwave", "preset": "impact", "frames": 4,
                 "resolution": 32, "columns": 2, "tint": [255, 170, 80]}
            ],
            "sfx": [
                {"name": "impact-boom", "preset": "impact", "duration": 0.12,
                 "sample_rate": 12000, "pitch": 0.8, "volume": 0.7}
            ],
        }

    def test_builds_three_studio_event_bundle_without_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = build_project(self._brief(), temp)
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(result["geometryStatus"], "source_only")
            self.assertEqual(manifest["studio"], "sculta-creative-studio")
            self.assertEqual(manifest["eventId"], "heavy-impact")
            self.assertEqual(len(manifest["vfx"]), 1)
            self.assertEqual(len(manifest["sfx"]), 1)
            self.assertEqual(manifest["quality"]["status"], "manual-review-required")
            self.assertTrue(manifest["quality"]["audioAuditionRequired"])
            self.assertTrue(manifest["vfx"][0]["qualityReport"]["path"].endswith("quality_report.json"))
            self.assertGreaterEqual(len(manifest["sfx"][0]["layerStems"]), 2)
            for layer in manifest["vfx"] + manifest["sfx"]:
                for receipt in (layer.get("png"), layer.get("manifest"), layer.get("wav"), layer.get("metadata")):
                    if receipt:
                        self.assertTrue((Path(temp) / receipt["path"]).is_file())
                        self.assertEqual(len(receipt["sha256"]), 64)
            self.assertTrue((Path(temp) / "geometry" / "model.sculta").is_file())

    def test_roblox_build_writes_shared_event_module(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = build_project(self._brief("roblox"), temp)
            module = Path(temp, "GameEvent.lua").read_text(encoding="utf-8")
            self.assertIn('EventId = "heavy-impact"', module)
            self.assertIn("REPLACE_WITH_UPLOADED_TEXTURE_ID", module)
            self.assertIn("REPLACE_WITH_UPLOADED_AUDIO_ID", module)
            self.assertIn("OnsetSeconds = 0.0", module)
            self.assertIn("CooldownSeconds = 0.8", module)
            self.assertIn("Volume = 0.7", module)
            self.assertEqual(result["engine"], "roblox")

    def test_sculta_cli_success_creates_verified_geometry_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            binary = Path(temp, "sculta")
            binary.write_text("test-double", encoding="utf-8")
            output = Path(temp, "bundle")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                for relative in ("asset.glb", "preview.png", "blueprint.svg"):
                    target = Path(cwd) / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(b"verified-test-output")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run):
                result = build_project(self._brief(), output, sculta_bin=str(binary))

            self.assertEqual(result["geometryStatus"], "generated")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertTrue(any(item["path"] == "geometry/asset.glb" for item in manifest["geometry"]["outputs"]))

    def test_duplicate_layer_names_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            brief = self._brief()
            brief["vfx"].append(dict(brief["vfx"][0]))
            with self.assertRaises(ValueError):
                build_project(brief, temp)

    def test_requires_geometry_and_both_effect_studios(self):
        with tempfile.TemporaryDirectory() as temp:
            brief = self._brief()
            brief.pop("geometry")
            with self.assertRaises(ValueError):
                build_project(brief, temp)
            brief = self._brief()
            brief["vfx"] = []
            with self.assertRaises(ValueError):
                build_project(brief, temp)
            brief = self._brief()
            brief["sfx"] = []
            with self.assertRaises(ValueError):
                build_project(brief, temp)

    def test_rejects_unknown_studio_presets(self):
        with tempfile.TemporaryDirectory() as temp:
            brief = self._brief()
            brief["vfx"][0]["preset"] = "not-a-preset"
            with self.assertRaises(ValueError):
                build_project(brief, temp)


    def test_builds_curated_template_with_engine_profiles_and_stems(self):
        from studios.template_catalog import load_template
        with tempfile.TemporaryDirectory() as temp:
            brief = load_template("lightning-strike")
            brief["engine"] = "godot"
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = build_project(brief, temp)
            self.assertEqual(result["engine"], "godot")
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(manifest["vfx"]), 3)
            self.assertTrue(manifest["integration"]["engineIntegrationProfiles"])
            self.assertTrue(all(layer["layerStems"] for layer in manifest["sfx"]))
            self.assertTrue(all(layer["flipbook"]["columns"] > 0 for layer in manifest["vfx"]))


if __name__ == "__main__":
    unittest.main()
