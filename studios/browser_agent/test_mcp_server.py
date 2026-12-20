"""Tests for the isolated browser MCP contract; no browser binary required."""
from __future__ import annotations

import unittest

from studios.browser_agent import mcp_server


class BrowserMcpTests(unittest.TestCase):
    def test_tools_have_unique_names_and_expected_browser_lifecycle(self):
        names = [tool["name"] for tool in mcp_server.TOOLS]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(names), 9)
        self.assertIn("browser_start", names)
        self.assertIn("browser_close", names)
        self.assertIn("browser_screenshot", names)

    def test_press_rejects_arbitrary_key_sequences(self):
        class Locator:
            def press(self, key):
                raise AssertionError("unsafe key should not reach browser")
        class Page:
            def locator(self, selector):
                return Locator()
        original = mcp_server.PAGE
        try:
            mcp_server.PAGE = Page()
            with self.assertRaisesRegex(ValueError, "unsupported key"):
                mcp_server._press({"key": "Alt+F4"})
        finally:
            mcp_server.PAGE = original

    def test_navigation_rejects_non_http_schemes(self):
        class Page:
            def goto(self, *args, **kwargs):
                raise AssertionError("unsafe URL should not be navigated")
        original = mcp_server.PAGE
        try:
            mcp_server.PAGE = Page()
            with self.assertRaisesRegex(ValueError, "http or https"):
                mcp_server._navigate({"url": "file:///C:/Users/example/.ssh/id_rsa"})
        finally:
            mcp_server.PAGE = original

    def test_instructions_explain_profile_and_mouse_isolation(self):
        self.assertIn("separate persistent profile", mcp_server.INSTRUCTIONS)
        self.assertIn("never OS mouse/keyboard automation", mcp_server.INSTRUCTIONS)


if __name__ == "__main__":
    unittest.main()
