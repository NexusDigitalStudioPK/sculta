import json
import struct
import tempfile
import unittest
from pathlib import Path

from studios.three_d.glb_inspector import inspect_glb


def make_glb(document, binary=b""):
    json_bytes = json.dumps(document, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * ((-len(json_bytes)) % 4)
    binary += b"\x00" * ((-len(binary)) % 4)
    chunks = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    if binary:
        chunks += struct.pack("<II", len(binary), 0x004E4942) + binary
    total = 12 + len(chunks)
    return struct.pack("<III", 0x46546C67, 2, total) + chunks


class GLBInspectorTests(unittest.TestCase):
    def write_asset(self, raw):
        temp = tempfile.TemporaryDirectory()
        path = Path(temp.name) / "asset.glb"
        path.write_bytes(raw)
        self.addCleanup(temp.cleanup)
        return path

    def test_valid_triangle_mesh_reports_counts_and_optional_warnings(self):
        doc = {
            "asset": {"version": "2.0"},
            "buffers": [{"byteLength": 36}],
            "bufferViews": [{"buffer": 0, "byteLength": 36}],
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3"},
                {"bufferView": 0, "componentType": 5123, "count": 3, "type": "SCALAR"},
            ],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
        }
        report = inspect_glb(self.write_asset(make_glb(doc, b"x" * 36)))
        self.assertEqual(report["status"], "valid")
        self.assertEqual(report["vertices"], 3)
        self.assertEqual(report["triangles"], 1)
        self.assertTrue(any("NORMAL" in item for item in report["warnings"]))

    def test_rejects_bad_magic_and_declared_length(self):
        raw = bytearray(make_glb({"asset": {"version": "2.0"}}))
        raw[0:4] = struct.pack("<I", 0)
        raw[8:12] = struct.pack("<I", len(raw) + 1)
        report = inspect_glb(self.write_asset(raw))
        self.assertEqual(report["status"], "invalid")
        self.assertGreaterEqual(len(report["errors"]), 2)

    def test_rejects_malformed_json_chunk(self):
        payload = b"{bad"
        payload += b" " * ((-len(payload)) % 4)
        chunk = struct.pack("<II", len(payload), 0x4E4F534A) + payload
        raw = struct.pack("<III", 0x46546C67, 2, 12 + len(chunk)) + chunk
        report = inspect_glb(self.write_asset(raw))
        self.assertEqual(report["status"], "invalid")

    def test_rejects_invalid_triangle_index_count(self):
        doc = {"asset": {"version": "2.0"}, "accessors": [
            {"count": 4}, {"count": 4}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}]}
        report = inspect_glb(self.write_asset(make_glb(doc)))
        self.assertEqual(report["status"], "invalid")
        self.assertTrue(any("divisible by 3" in item for item in report["errors"]))

    def test_malformed_asset_and_accessor_objects_return_validation_errors(self):
        doc = {"asset": [], "accessors": ["bad"],
               "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 0}]}]}
        report = inspect_glb(self.write_asset(make_glb(doc)))
        self.assertEqual(report["status"], "invalid")
        self.assertTrue(any("asset object" in item for item in report["errors"]))
        self.assertTrue(any("accessor is not an object" in item for item in report["errors"]))

    def test_warns_when_external_buffer_uri_is_present(self):
        doc = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": 4, "uri": "mesh.bin"}]}
        report = inspect_glb(self.write_asset(make_glb(doc)))
        self.assertEqual(report["status"], "valid")
        self.assertTrue(any("external/data URI" in item for item in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
