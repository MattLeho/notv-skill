#!/usr/bin/env python3
"""Prepare a declaration in a runtime-provided Chromium session. Never submits."""
import argparse
from datetime import datetime, date, timedelta
import json
import re
import sys
from urllib.parse import parse_qs, urlparse

URL = "https://www.tvlicensing.co.uk/make-declaration"


def validate(data):
    if data.get("confirmed_statement") is not True:
        raise ValueError("Confirm the declaration in this run first.")
    for key in ("title", "initials", "last_name", "email", "house", "postcode"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError("Missing required field: " + key)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):
        raise ValueError("Invalid email.")
    for key, default, allowed in [("address_type", "Home", ("Home", "Student", "Business")),
                                  ("lives_at_address", "Yes", ("Yes", "No")),
                                  ("expect_to_watch_within_year", "No", ("Yes", "No"))]:
        data.setdefault(key, default)
        if data[key] not in allowed:
            raise ValueError("Invalid choice: " + key)
    if data["expect_to_watch_within_year"] == "Yes":
        expected = datetime.strptime(data.get("expected_start_date", ""), "%d/%m/%Y").date()
        if not date.today() <= expected <= date.today() + timedelta(days=366):
            raise ValueError("Expected start date must be within the next year.")
    return data


def reject_cookies(page):
    page.locator("#onetrust-reject-all-handler").click(timeout=45000)
    page.locator("#onetrust-banner-sdk").wait_for(state="hidden")
    page.wait_for_function("document.cookie.includes('OptanonConsent=')")
    consent = page.evaluate("document.cookie.split('; ').find(c => c.startsWith('OptanonConsent='))?.slice('OptanonConsent='.length) || ''")
    groups = parse_qs(consent).get("groups", [""])[0].split(",")
    if "C0001:1" not in groups or any(g != "C0001:1" and not g.endswith(":0") for g in groups):
        raise RuntimeError("Optional-cookie rejection could not be verified.")


def continue_form(page):
    page.get_by_role("button", name="Continue", exact=True).click()


def fill_about(page, cfg):
    reject_cookies(page)
    page.locator(f"label[for=licenceAddressType-{cfg['address_type']}]").click()
    page.locator(f"label[for=livesLicence-{cfg['lives_at_address']}]").click()
    page.locator("#title button[role=combobox]").click()
    page.get_by_role("option", name=cfg["title"], exact=True).click()
    for selector, key in [("#initials", "initials"), ("#lastName", "last_name"), ("#emailAddressInput", "email")]:
        page.locator(selector).fill(cfg[key])
    if cfg.get("mobile"):
        page.locator("#telephone").fill(cfg["mobile"])
    if page.locator("#lastName").input_value() != cfg["last_name"]:
        raise RuntimeError("Name verification failed.")
    continue_form(page)
    page.locator("#propertyNameOrNumberTextInput").fill(cfg["house"])
    page.locator("#postcodeTextInput").fill(cfg["postcode"])
    page.get_by_role("button", name="Find address", exact=True).click()
    page.get_by_role("button", name="Select address", exact=True).wait_for()
    candidates = page.locator("main button").all_inner_texts()
    postcode = cfg["postcode"].replace(" ", "").lower()
    addresses = [x for x in candidates if postcode in x.replace(" ", "").lower()]
    if not addresses:
        raise RuntimeError("No address results; check the existing tab manually.")
    return addresses


def fill_declaration(page, cfg, address, addresses):
    if address not in addresses:
        raise ValueError("Choose an exact address from the lookup results.")
    page.get_by_role("button", name=address, exact=True).click()
    page.get_by_role("button", name="Select address", exact=True).click()
    continue_form(page)
    page.locator("label[for=goPaperless]").click()
    page.locator("label[for=licence-" + cfg["expect_to_watch_within_year"].lower() + "]").click()
    if cfg["expect_to_watch_within_year"] == "Yes":
        page.locator("#date-picker-licenceDate").fill(cfg["expected_start_date"])
    # Pause here if the user needs to inspect the complete details on the website.
    # The final page contains the enforcement acknowledgement and Submit.


def final_review(page):
    continue_form(page)
    page.get_by_role("button", name="Submit", exact=True).wait_for()
    # Never tick the final acknowledgement or click Submit. The connected browser
    # remains owned by the host so the user can review and submit in that session.


def emit(value):
    print(json.dumps(value), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cdp", required=True, help="Host-provided loopback CDP endpoint")
    ap.add_argument("--tab-url", default=URL)
    args = ap.parse_args()
    endpoint = urlparse(args.cdp)
    if endpoint.scheme not in ("http", "ws") or endpoint.hostname not in ("localhost", "127.0.0.1", "::1"):
        ap.error("Use an explicitly provided loopback browser endpoint.")
    if args.tab_url != URL:
        ap.error("Only the declaration form URL is supported.")
    try:
        cfg = validate(json.loads(sys.stdin.readline()))
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(args.cdp)
            pages = [p for ctx in browser.contexts for p in ctx.pages if p.url == args.tab_url]
            if len(pages) != 1:
                raise RuntimeError("Open exactly one fresh declaration tab in the connected browser.")
            page = pages[0]
            addresses = fill_about(page, cfg)
            emit({"status": "choose_address", "addresses": addresses})
            address = json.loads(sys.stdin.readline())["address"]
            fill_declaration(page, cfg, address, addresses)
            emit({"status": "review_details", "url": page.url})
            if json.loads(sys.stdin.readline()).get("details_reviewed") is not True:
                emit({"status": "cancelled", "submitted": False})
                return
            final_review(page)
            emit({"status": "ready_for_user", "submitted": False, "url": page.url})
            # Exiting Playwright disconnects; do not browser.close() an owned session.
    except Exception:
        emit({"status": "stopped", "submitted": False,
              "message": "Check the existing browser tab. No submission was attempted. Do not restart blindly."})
        sys.exit(1)


if __name__ == "__main__":
    main()
