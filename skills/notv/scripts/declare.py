#!/usr/bin/env python3
"""Fill the UK TV Licensing 'No Licence Needed' declaration.

Starts directly at https://www.tvlicensing.co.uk/make-declaration and skips
the optional licence-check questionnaire.

Safety design:
  * Default is a DRY RUN that stops on the review page and submits nothing.
  * Ticking the legal statement needs --confirm-statement. Pass it only when
    the user has confirmed, for this run, that no one in the household
    watches live TV on any channel or service, or uses BBC iPlayer.
  * The final submit needs --submit.
  * Runs in a visible browser. If a page doesn't match what the script
    expects, it pauses so the user can finish that step by hand (or exits
    with a screenshot when --non-interactive is set).

Usage:
  pip install playwright && python -m playwright install chromium
  python declare.py --config my_details.json --confirm-statement # dry run
  python declare.py --config my_details.json --confirm-statement --submit
"""
import argparse
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

START_URL = "https://www.tvlicensing.co.uk/make-declaration"
REQUIRED = ["title", "initials", "last_name", "email", "postcode"]  # mobile is optional


def load_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if not str(cfg.get(k, "")).strip()]
    if missing:
        sys.exit(f"Config is missing: {', '.join(missing)}")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cfg["email"]):
        sys.exit("Config email doesn't look valid.")
    cfg.setdefault("address_type", "Home")
    cfg.setdefault("lives_at_address", "Yes")
    cfg.setdefault("expect_to_watch_within_year", "No")
    cfg.setdefault("house", "")
    cfg.setdefault("mobile", "")
    return cfg


class Runner:
    def __init__(self, page, interactive, shots):
        self.page = page
        self.interactive = interactive
        self.shots = Path(shots)
        self.shots.mkdir(parents=True, exist_ok=True)
        self.n = 0

    def shot(self, name):
        self.n += 1
        p = self.shots / f"{self.n:02d}_{name}.png"
        self.page.screenshot(path=str(p), full_page=True)
        return p

    def handoff(self, step, err):
        p = self.shot(f"stuck_{step}")
        msg = f"Couldn't complete '{step}' automatically ({err}). Screenshot: {p}"
        if not self.interactive:
            sys.exit(msg)
        input(msg + "\nFinish this step in the browser window, then press Enter here... ")

    def step(self, name, fn):
        try:
            fn()
        except (PWTimeout, AssertionError, Exception) as e:  # noqa: BLE001
            self.handoff(name, type(e).__name__ + ": " + str(e).splitlines()[0][:150])

    def cont(self):
        self.page.get_by_role("button", name=re.compile(r"^\s*Continue", re.I)).first.click()
        self.page.wait_for_load_state("networkidle")


def dismiss_cookies(page):
    try:
        page.locator("#onetrust-reject-all-handler").click(timeout=4000)  # essential only
    except PWTimeout:
        pass


def about_you(page, cfg):
    page.locator(f"#licenceAddressType-{cfg['address_type']}").check()
    page.locator(f"#livesLicence-{cfg['lives_at_address']}").check()
    page.locator("#title button[role=combobox]").click()
    page.get_by_role("option", name=cfg["title"], exact=True).click()
    page.locator("#initials").fill(cfg["initials"])
    page.locator("#lastName").fill(cfg["last_name"])
    page.locator("#emailAddressInput").fill(cfg["email"])
    if cfg["mobile"].strip():  # optional on the form
        page.locator("#telephone").fill(cfg["mobile"])
    assert page.locator("#lastName").input_value() == cfg["last_name"], "last name didn't stick"


def about_address(page, cfg):
    # Postcode lookup, then pick the matching address.
    page.get_by_label(re.compile("postcode", re.I)).first.fill(cfg["postcode"])
    page.get_by_role("button", name=re.compile("find|search|look ?up", re.I)).first.click()
    page.wait_for_load_state("networkidle")
    house = cfg["house"].strip()
    sel = page.locator("select").first
    if sel.count():
        opts = sel.locator("option").all_inner_texts()
        match = [o for o in opts if house and o.lower().startswith(house.lower())]
        assert match, f"no address starting with '{house}' in lookup results"
        sel.select_option(label=match[0])
    else:
        page.get_by_text(re.compile(r"^\s*" + re.escape(house), re.I)).first.click()


def declaration(page, cfg, confirm):
    if not confirm:
        raise AssertionError("--confirm-statement not given; leaving the legal statement unticked")
    page.get_by_label(re.compile("I confirm I will never watch", re.I)).check()
    ans = cfg["expect_to_watch_within_year"]
    group = page.get_by_role("group", name=re.compile("expect to start watching", re.I))
    target = group if group.count() else page
    target.get_by_label(ans, exact=True).last.check()
    if ans == "Yes" and cfg.get("expected_start_date"):
        page.get_by_placeholder("DD/MM/YYYY").fill(cfg["expected_start_date"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--confirm-statement", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--non-interactive", action="store_true")
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--screenshots", default="tvl_screenshots")
    a = ap.parse_args()
    if a.submit and not a.confirm_statement:
        sys.exit("--submit needs --confirm-statement.")
    if a.submit and (a.non_interactive or a.headless):
        sys.exit("Submission requires an interactive, visible browser for review.")
    cfg = load_config(a.config)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=a.headless)
        page = browser.new_page()
        page.goto(START_URL, wait_until="networkidle")
        dismiss_cookies(page)
        r = Runner(page, not a.non_interactive, a.screenshots)

        r.step("about_you", lambda: about_you(page, cfg)); r.shot("about_you"); r.step("continue_1", r.cont)
        r.step("about_address", lambda: about_address(page, cfg)); r.shot("address"); r.step("continue_2", r.cont)
        r.step("declaration", lambda: declaration(page, cfg, a.confirm_statement)); r.shot("declaration"); r.step("continue_3", r.cont)

        review = r.shot("review")
        print("\n--- REVIEW PAGE TEXT ---\n" + page.locator("main").inner_text()[:4000])
        print(f"\nReview screenshot: {review}")
        if not a.submit:
            print("\nDRY RUN: nothing submitted.")
            if r.interactive:
                input("Press Enter to close the browser... ")
            browser.close()
            return

        approval = input("\nReview the page above. Type SUBMIT to send this declaration: ").strip()
        if approval != "SUBMIT":
            print("Not submitted.")
            browser.close()
            return
        r.step("submit", lambda: page.get_by_role(
            "button", name=re.compile(r"submit|confirm|declare|continue", re.I)).last.click())
        page.wait_for_load_state("networkidle")
        done = r.shot("confirmation")
        text = page.locator("main").inner_text()
        ref = re.search(r"\b(?:reference|ref)[^\n:]*[:\s]+([A-Z0-9-]{6,})", text, re.I)
        print("\n--- CONFIRMATION ---\n" + text[:2000])
        print(f"\nReference: {ref.group(1) if ref else 'not found, see screenshot'}  |  {done}")
        browser.close()


if __name__ == "__main__":
    main()
