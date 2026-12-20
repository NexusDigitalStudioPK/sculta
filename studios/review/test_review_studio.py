from __future__ import annotations
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from studios.review import review_studio

class ReviewSafetyTests(unittest.TestCase):
    def test_workspace_path_escape_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio._path("../outside.mp4", must_exist=False)

    def test_absolute_path_outside_workspace_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio._path("/tmp/outside.mp4", must_exist=False)

    def test_non_object_plan_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio.plan_lint(["not", "an", "object"])

    def test_revision_limit_is_five(self):
        self.assertEqual(review_studio.MAX_ITERATIONS, 5)

    def test_inspect_texture_reports_png_metadata(self):
        from studios.vfx.vfx_studio import encode_rgba_png
        with tempfile.TemporaryDirectory(dir=review_studio.ROOT) as temp:
            path = Path(temp) / "test.png"
            path.write_bytes(encode_rgba_png(2, 2, bytearray([255, 0, 0, 255] * 4)))
            result = review_studio.inspect_texture(str(path.relative_to(review_studio.ROOT)))
            self.assertEqual((result["width"], result["height"]), (2, 2))
            self.assertTrue(result["alpha_channel_present"])
            self.assertEqual(result["preview"]["mimeType"], "image/png")

    def test_undersized_final_video_is_removed_before_revision(self):
        with tempfile.TemporaryDirectory(dir=review_studio.ROOT) as temp:
            output = Path(temp) / "too-small.mp4"

            def fake_render(script, destination, fast):
                Path(destination).write_bytes(b"small")
                return {"path": str(Path(destination).relative_to(review_studio.ROOT)), "fast": fast}

            with patch.object(review_studio, "plan_lint"), \
                 patch.object(review_studio, "_render", side_effect=fake_render), \
                 patch.object(review_studio, "validate_final_media",
                       side_effect=ValueError("below 50 MB")) as validate, \
                 patch.object(review_studio, "record_revision") as record:
                with self.assertRaisesRegex(ValueError, "below 50 MB"):
                    review_studio.render_final({}, str(output))

            validate.assert_called_once()
            record.assert_not_called()
            self.assertFalse(output.exists())

    def test_audio_comparison_returns_metric_deltas(self):
        with tempfile.TemporaryDirectory(dir=review_studio.ROOT) as temp:
            before = Path(temp) / "before.wav"
            after = Path(temp) / "after.wav"
            before.write_bytes(b"unit-test-placeholder")
            after.write_bytes(b"unit-test-placeholder")
            metrics = {
                "before.wav": {"integrated_lufs": -24.0, "true_peak_dbfs": -8.0,
                    "sample_peak_dbfs": -8.2, "rms_dbfs": -27.0, "duration_seconds": 1.0},
                "after.wav": {"integrated_lufs": -20.0, "true_peak_dbfs": -6.0,
                    "sample_peak_dbfs": -6.2, "rms_dbfs": -23.0, "duration_seconds": 1.2},
            }
            def fake_inspect(file):
                return metrics[Path(file).name]
            paths = [str(p.relative_to(review_studio.ROOT)) for p in (before, after)]
            with patch.object(review_studio, "inspect_audio", side_effect=fake_inspect):
                result = review_studio.compare_audio(*paths)
            self.assertEqual(result["delta"]["integrated_lufs"], 4.0)
            self.assertEqual(result["delta"]["rms_dbfs"], 4.0)
            self.assertEqual(result["delta"]["duration_seconds"], 0.2)
            self.assertTrue(result["listening_required"])

if __name__ == "__main__":
    unittest.main()
