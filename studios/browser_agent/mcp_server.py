#!/usr/bin/env python3
"""Isolated, headed Chrome session for agents; never drives the desktop mouse."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from studios.mcp_stdio import run_stdio

INSTRUCTIONS = """Use this browser only for agent web work. It launches a dedicated Chrome/Chromium process with a separate persistent profile at SCULTA_AGENT_CHROME_PROFILE (default ~/.sculta/chrome-agent-profile). It does not attach to the user's normal Chrome and uses Playwright/CDP browser APIs, never OS mouse/keyboard automation. The window starts minimized by default so it can work in the background; browser actions do not move or capture the user's physical pointer. The user can restore the separate Chrome window when manual sign-in or consent is needed. Do not attempt to read saved passwords, browser secrets, or unrelated profile data. Ask before submitting purchases, sending messages, deleting data, or other consequential actions."""

BROWSER: Any = None
PAGE: Any = None
CONTEXT: Any = None


def _profile() -> Path:
    raw = os.environ.get("SCULTA_AGENT_CHROME_PROFILE", "~/.sculta/chrome-agent-profile")
    path = Path(raw).expanduser().resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


def _require_page() -> Any:
    if PAGE is None:
        raise RuntimeError("Agent Chrome is not running; call browser_start first")
    return PAGE


def _start(args: dict[str, Any]) -> dict[str, Any]:
    global BROWSER, PAGE, CONTEXT
    if PAGE is not None:
        return _status()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Install browser extra: python -m pip install -e '.[browser]'") from exc
    # Keep the Playwright driver alive for the lifetime of this MCP process.
    driver = sync_playwright().start()
    profile = _profile()
    launch_args = [
        "--disable-background-timer-throttling",
        "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows",
    ]
    if args.get("minimized", True):
        launch_args.append("--start-minimized")
    channel = os.environ.get("SCULTA_AGENT_CHROME_CHANNEL", "chrome")
    try:
        CONTEXT = driver.chromium.launch_persistent_context(
            user_data_dir=str(profile), channel=channel, headless=False,
            args=launch_args, viewport={"width": 1440, "height": 900},
            accept_downloads=True,
        )
    except Exception:
        # Playwright's bundled Chromium is a fallback if branded Chrome is absent.
        CONTEXT = driver.chromium.launch_persistent_context(
            user_data_dir=str(profile), headless=False, args=launch_args,
            viewport={"width": 1440, "height": 900}, accept_downloads=True,
        )
    BROWSER = driver
    PAGE = CONTEXT.pages[0] if CONTEXT.pages else CONTEXT.new_page()
    url = args.get("url")
    if url:
        parsed = urlparse(str(url))
        if parsed.scheme not in {"http", "https"}:
            CONTEXT.close()
            driver.stop()
            CONTEXT = PAGE = BROWSER = None
            raise ValueError("url must use http or https")
        PAGE.goto(str(url), wait_until="domcontentloaded", timeout=45000)
    return {"running": True, "url": PAGE.url, "title": PAGE.title(),
            "profile": str(profile), "window_minimized": bool(args.get("minimized", True)),
            "mouse_isolation": "Playwright browser protocol; no OS pointer injection"}


def _status() -> dict[str, Any]:
    page = _require_page()
    return {"running": True, "url": page.url, "title": page.title(),
            "pages": len(CONTEXT.pages), "profile": str(_profile())}


def _navigate(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    url = str(args.get("url", "")).strip()
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("url must use http or https")
    response = page.goto(url, wait_until=args.get("wait_until", "domcontentloaded"), timeout=45000)
    return {"url": page.url, "title": page.title(),
            "status": response.status if response else None}


def _inspect(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    limit = max(1000, min(int(args.get("max_chars", 12000)), 40000))
    return page.evaluate("""(limit) => ({
      url: location.href, title: document.title,
      text: (document.body?.innerText || '').slice(0, limit),
      links: Array.from(document.querySelectorAll('a[href]')).slice(0,100).map(a => ({
        text: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0,160),
        href: a.href
      })),
      controls: Array.from(document.querySelectorAll('input,button,textarea,select,[role=button]'))
        .slice(0,100).map(e => ({
          tag:e.tagName.toLowerCase(), type:e.type || '', name:e.name || '',
          label:e.getAttribute('aria-label') || e.innerText || e.placeholder || '',
          placeholder:e.placeholder || '', disabled:!!e.disabled
        }))
    })""", limit)


def _click(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    selector = str(args.get("selector", "")).strip()
    if not selector:
        raise ValueError("selector is required")
    locator = page.locator(selector).first
    locator.click(timeout=int(args.get("timeout_ms", 10000)))
    return {"clicked": selector, "url": page.url, "title": page.title()}


def _fill(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    selector = str(args.get("selector", "")).strip()
    if not selector:
        raise ValueError("selector is required")
    page.locator(selector).first.fill(str(args.get("value", "")),
                                      timeout=int(args.get("timeout_ms", 10000)))
    return {"filled": selector}


def _press(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    selector = str(args.get("selector", "body")).strip() or "body"
    key = str(args.get("key", "")).strip()
    if key not in {"Enter", "Tab", "Escape", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight",
                   "Control+A", "Control+L", "Backspace", "Space"}:
        raise ValueError("unsupported key")
    page.locator(selector).first.press(key)
    return {"pressed": key, "selector": selector}


def _screenshot(args: dict[str, Any]) -> dict[str, Any]:
    page = _require_page()
    path = Path(args.get("path", "agent-chrome.png")).expanduser()
    if not path.is_absolute():
        path = Path(os.environ.get("SCULTA_STUDIOS_OUTPUT", "sculta-output")) / path
    root = Path(os.environ.get("SCULTA_STUDIOS_OUTPUT", "sculta-output")).expanduser().resolve()
    path = path.resolve()
    if not path.is_relative_to(root):
        raise ValueError("screenshot path must stay inside SCULTA_STUDIOS_OUTPUT")
    path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(path), full_page=bool(args.get("full_page", False)))
    return {"path": str(path), "bytes": path.stat().st_size, "url": page.url}


def _close() -> dict[str, Any]:
    global BROWSER, PAGE, CONTEXT
    if CONTEXT is not None:
        CONTEXT.close()
    if BROWSER is not None:
        BROWSER.stop()
    CONTEXT = PAGE = BROWSER = None
    return {"running": False, "profile_preserved": True}


def _obj(properties: dict[str, Any], required: list[str] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": required or [],
            "additionalProperties": False}


TOOLS = [
    {"name": "browser_start", "description": "Launch a separate headed Chrome window and persistent agent-only profile; minimized by default. Does not attach to normal Chrome or move the desktop mouse.",
     "inputSchema": _obj({"url": {"type": "string"}, "minimized": {"type": "boolean"}})},
    {"name": "browser_status", "description": "Get current agent Chrome tab, title, page count and profile location.", "inputSchema": _obj({})},
    {"name": "browser_navigate", "description": "Navigate the isolated agent tab to an HTTP(S) URL.", "inputSchema": _obj({"url": {"type": "string"}, "wait_until": {"type": "string", "enum": ["commit", "domcontentloaded", "load", "networkidle"]}}, ["url"])},
    {"name": "browser_inspect", "description": "Read page text, links and form controls from the isolated agent tab.", "inputSchema": _obj({"max_chars": {"type": "integer", "minimum": 1000, "maximum": 40000}})},
    {"name": "browser_click", "description": "Click a CSS selector in the isolated tab; ask for confirmation before consequential submissions.", "inputSchema": _obj({"selector": {"type": "string"}, "timeout_ms": {"type": "integer"}}, ["selector"])},
    {"name": "browser_fill", "description": "Fill a form control in the isolated tab.", "inputSchema": _obj({"selector": {"type": "string"}, "value": {"type": "string"}, "timeout_ms": {"type": "integer"}}, ["selector", "value"])},
    {"name": "browser_press", "description": "Press a limited safe key set in the isolated tab.", "inputSchema": _obj({"selector": {"type": "string"}, "key": {"type": "string"}}, ["key"])},
    {"name": "browser_screenshot", "description": "Save a screenshot inside the configured Sculta output directory.", "inputSchema": _obj({"path": {"type": "string"}, "full_page": {"type": "boolean"}})},
    {"name": "browser_close", "description": "Close the agent's Chrome process but preserve its separate profile for next time.", "inputSchema": _obj({})},
]


def handle(name: str, args: dict[str, Any]) -> dict[str, Any]:
    actions = {
        "browser_start": _start, "browser_status": lambda _: _status(),
        "browser_navigate": _navigate, "browser_inspect": _inspect,
        "browser_click": _click, "browser_fill": _fill, "browser_press": _press,
        "browser_screenshot": _screenshot, "browser_close": lambda _: _close(),
    }
    if name not in actions:
        raise ValueError(f"unknown browser tool: {name}")
    return actions[name](args)


def main() -> int:
    run_stdio("sculta-agent-chrome", TOOLS, handle, INSTRUCTIONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
