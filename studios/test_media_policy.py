import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios import media_policy


class FinalMediaPolicyTests(unittest.TestCase):
    def test_default_floor_is_exactly_50_decimal_megabytes(self):
        self.assertEqual(media_policy.MIN_FINAL_MEDIA_BYTES, 50_000_000)

    def test_generated_media_below_floor_is_rejected_without_padding(self):
        with tempfile.TemporaryDirectory() as temp:
            asset = Path(temp) / "texture.png"
            original = b"real-pixel-data"
            asset.write_bytes(original)
            with patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 50):
                with self.assertRaisesRegex(ValueError, "below the required minimum"):
                    media_policy.validate_final_media(asset, "test texture")
            self.assertEqual(asset.read_bytes(), original)

    def test_previews_and_manifests_are_not_final_media(self):
        for name in ("preview.png", "preview_4view.png", "effect.json", "preview.html"):
            self.assertFalse(media_policy.is_final_media(name))
        for name in ("flipbook.png", "master.wav", "asset.glb", "render.mp4"):
            self.assertTrue(media_policy.is_final_media(name))


if __name__ == "__main__":
    unittest.main()
