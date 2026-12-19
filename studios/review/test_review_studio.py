from __future__ import annotations
import unittest
import tempfile
import wave
from pathlib import Path
import struct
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

    def test_audio_comparison_returns_metric_deltas(self):
        with tempfile.TemporaryDirectory(dir=review_studio.ROOT) as temp:
            paths = []
            for name, amplitude in (("a.wav", 4000), ("b.wav", 8000)):
                path = Path(temp) / name
                samples = [int(amplitude * ((-1) ** (i // 8))) for i in range(8000)]
                with wave.open(str(path), "wb") as wav:
                    wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(8000)
                    wav.writeframes(b"".join(struct.pack("<h", x) for x in samples))
                paths.append(str(path.relative_to(review_studio.ROOT)))
            result = review_studio.compare_audio(*paths)
            self.assertIn("rms_dbfs", result["delta"])
            self.assertTrue(result["listening_required"])

if __name__ == "__main__":
    unittest.main()
