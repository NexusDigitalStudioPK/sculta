import unittest
from studios.template_catalog import load_template, template_ids

class TemplateCatalogTests(unittest.TestCase):
    def test_all_templates_reference_existing_presets(self):
        from studios.vfx.vfx_studio import PRESETS as VFX
        from studios.sfx.sfx_studio import PRESETS as SFX
        self.assertGreaterEqual(len(template_ids()), 12)
        for name in template_ids():
            brief = load_template(name)
            self.assertTrue(brief["vfx"])
            self.assertTrue(brief["sfx"])
            self.assertTrue(all(layer["preset"] in VFX for layer in brief["vfx"]))
            self.assertTrue(all(layer["preset"] in SFX for layer in brief["sfx"]))

    def test_unknown_or_unsafe_template_is_rejected(self):
        with self.assertRaises(ValueError):
            load_template("../heavy-impact")
        with self.assertRaises(ValueError):
            load_template("not-a-template")

if __name__ == "__main__":
    unittest.main()
