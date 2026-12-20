import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from studios.three_d.three_d_studio import generate_model


class ThreeDStudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media_policy_test_patch = patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 1)
        cls._media_policy_test_patch.start()

    @classmethod
    def tearDownClass(cls):
        cls._media_policy_test_patch.stop()
        super().tearDownClass()
    def test_saves_source_and_reports_source_only_without_binary(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = generate_model('units("m")\nbody = box(1, 2, 3)', temp)
            self.assertEqual(result["status"], "source_only")
            self.assertTrue(Path(temp, "model.sculta").is_file())
            self.assertTrue(Path(temp, "3d_manifest.json").is_file())

    def test_cli_success_requires_non_empty_glb(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                for filename in ("asset.glb", "preview.png", "blueprint.svg"):
                    (Path(cwd) / filename).write_bytes(b"test-asset")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run), \
                 patch("studios.three_d.three_d_studio.validate_final_media") as validate_media:
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))

            self.assertEqual(validate_media.call_count, 1)
            self.assertEqual(validate_media.call_args.args[0].name, "asset.glb")
            self.assertEqual(result["status"], "generated")
            self.assertEqual(len(result["outputs"]), 3)
            self.assertEqual(len(result["studioManifest"]["sha256"]), 64)

    def test_undersized_glb_is_removed_but_supporting_outputs_remain(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                for filename in ("asset.glb", "preview.png", "blueprint.svg"):
                    (Path(cwd) / filename).write_bytes(b"too-small")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run), \
                 patch("studios.three_d.three_d_studio.validate_final_media",
                       side_effect=ValueError("GLB below 50 MB")):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))

            output = root / "generated"
            self.assertEqual(result["status"], "incomplete")
            self.assertIn("GLB below 50 MB", result["warning"])
            self.assertFalse((output / "asset.glb").exists())
            self.assertTrue((output / "preview.png").is_file())
            self.assertTrue((output / "blueprint.svg").is_file())

    def test_cli_success_without_glb_is_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            with patch("studios.three_d.three_d_studio.subprocess.run",
                       return_value=SimpleNamespace(returncode=0, stdout="OK", stderr="")):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))

            self.assertEqual(result["status"], "incomplete")

    def test_invalid_source_and_timeout_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_model(" ", temp)
            with self.assertRaises(ValueError):
                generate_model("body = box(1,1,1)", temp, timeout=0)


if __name__ == "__main__":
    unittest.main()
