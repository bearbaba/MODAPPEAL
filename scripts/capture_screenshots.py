"""Capture Studio Explorer screenshots for MODAPPEAL evidence (Playwright)."""
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
BASE = "https://explorer-studio.genlayer.com"
ADDR = "0x8f9F61D929d0fCC2EE0D0f2Fbe93D3C162c985f6"

PAGES = [
    ("01-deploy-tx", f"{BASE}/tx/0xc71a41a199b7180fdfdae33a6e7be10c2c255ff9c2fc1ddb0bd450a92646c5fb"),
    ("02-contract", f"{BASE}/address/{ADDR}"),
    ("03-adjudicate-restore", f"{BASE}/tx/0xd798320a04e793dcf3e2aacfcce97a55823ac6212f75a8db659325d96a2063bb"),
    ("04-execute-restore", f"{BASE}/tx/0x45137b8395a28878a1d358162be604eb0be33001ba8576a3ec48d6c71598c3a4"),
    ("05-readjudicate-revision", f"{BASE}/tx/0xf82eba01a6271397c256c63e91111ebd03d806baf94e86dd878b2dcaa1bcb9ed"),
    ("06-adjudicate-deny", f"{BASE}/tx/0x6a9d815cd41801c1290aa1c7fde3cb5323026f2a8af45eae37d0408ab5671452"),
    ("07-execute-deny-error", f"{BASE}/tx/0x80f94a20e419b156685bd1bd0289ef73ab6ef758d6bdc50772cde570cdb15a26"),
    ("08-execute-twice-error", f"{BASE}/tx/0xfa838b4645c286d4570aa8151e991a162a156392e6c55ea93731cf9a745233fa"),
]


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            proxy={"server": "http://127.0.0.1:8899"},
            args=["--ignore-certificate-errors"],
        )
        ctx = browser.new_context(ignore_https_errors=True, viewport={"width": 1400, "height": 1000})
        page = ctx.new_page()
        for name, url in PAGES:
            for attempt in range(3):
                try:
                    page.goto(url, wait_until="load", timeout=60000)
                    break
                except Exception as e:
                    print(f"{name}: goto retry {attempt+1}: {str(e)[:100]}", flush=True)
                    page.wait_for_timeout(5000)
            page.wait_for_timeout(8000)
            text = page.inner_text("body")
            markers = [m for m in ("FINALIZED", "Finalized", "ERROR", "Error", "SUCCESS", "Success") if m in text]
            path = os.path.join(OUT, f"{name}.png")
            page.screenshot(path=path, full_page=True)
            print(f"{name}: markers={markers} -> {path}", flush=True)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
