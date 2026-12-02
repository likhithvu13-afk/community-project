"""Capture screenshots of the running Streamlit app for the presentation."""

from __future__ import annotations

import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = "http://localhost:8501"


def settle(page, seconds: int = 3) -> None:
    page.wait_for_timeout(seconds * 1000)


def choose(page, label: str, option: str) -> None:
    page.get_by_label(label).click()
    page.get_by_role("option", name=option, exact=True).click()


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(
            viewport={"width": 1600, "height": 1000},
            device_scale_factor=2,
            color_scheme="dark",
        )
        page.goto(URL, wait_until="networkidle", timeout=120_000)
        page.wait_for_selector("text=Sustainable Energy Digital Twin", timeout=120_000)
        settle(page, 4)

        page.screenshot(path=str(ROOT / "dashboard.png"), timeout=60_000)

        # What-if simulation with a real savings scenario.
        page.get_by_role("tab", name=re.compile("What-If Simulation")).click()
        settle(page, 2)
        choose(page, "Simulated Action", "Enable Sleep Mode")
        settle(page, 3)
        page.locator('[role="tabpanel"]:visible').first.scroll_into_view_if_needed()
        settle(page, 1)
        page.screenshot(path=str(ROOT / "whatif.png"), timeout=60_000)

        # AI recommendation + human approval workflow.
        page.get_by_role("tab", name=re.compile("AI Recommendations")).click()
        settle(page, 2)
        page.get_by_role("button", name="Get AI Recommendation").first.click()
        settle(page, 3)
        page.get_by_text("Recommended Action:").first.evaluate(
            "el => el.scrollIntoView({block: 'center'})"
        )
        settle(page, 1)
        page.screenshot(path=str(ROOT / "ai_recommendation.png"), timeout=60_000)

        browser.close()


if __name__ == "__main__":
    main()
