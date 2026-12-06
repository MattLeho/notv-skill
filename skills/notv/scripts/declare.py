#!/usr/bin/env python3

"""Complete a No Licence Needed form using a local dialog and Playwright."""

import re

import sys

import tkinter as tk

from tkinter import messagebox, ttk

URL = "https://www.tvlicensing.co.uk/make-declaration"

STATEMENT = ("No one at this address watches or records live TV on any channel or "

             "streaming service, or uses BBC iPlayer (except S4C on demand). "

             "I will obtain a licence before doing so. Is this true?")

def collect_details():

    root = tk.Tk()

    root.title("No TV - private details")

    root.resizable(False, False)

    result = {}

    frame = ttk.Frame(root, padding=18)

    frame.grid(sticky="nsew")

    ttk.Label(frame, text="Enter your details locally. They are not printed or saved by this script.", wraplength=450).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

    fields = [("title", "Title (as on the form)"), ("initials", "Initials"),

              ("last_name", "Last name"), ("email", "Email"),

              ("house", "House number or name"), ("postcode", "Postcode"),

              ("mobile", "Mobile (optional)")]

    variables = {}

    for row, (key, label) in enumerate(fields, 1):

        ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=3)

        var = tk.StringVar()

        variables[key] = var

        ttk.Entry(frame, textvariable=var, width=32).grid(row=row, column=1, sticky="ew", pady=3)

    address_type = tk.StringVar(value="Home")

    lives = tk.StringVar(value="Yes")

    expected = tk.StringVar(value="No")

    for row, (label, var, choices) in enumerate([

        ("Address type", address_type, ("Home", "Student", "Business")),

        ("Does anyone live there?", lives, ("Yes", "No")),

        ("Expect to start watching in 12 months?", expected, ("No", "Yes")),

    ], 8):

        ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=3)

        ttk.Combobox(frame, textvariable=var, values=choices, state="readonly").grid(row=row, column=1, sticky="ew", pady=3)

    ttk.Label(frame, text="Expected start date (DD/MM/YYYY, if yes)").grid(row=11, column=0, sticky="w", pady=3)

    start_date = tk.StringVar()

    ttk.Entry(frame, textvariable=start_date).grid(row=11, column=1, sticky="ew", pady=3)

    def proceed():

        data = {key: value.get().strip() for key, value in variables.items()}

        if any(not data[k] for k in ("title", "initials", "last_name", "email", "house", "postcode")):

            messagebox.showerror("Missing details", "Complete all fields except the optional mobile number.", parent=root)

            return

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["email"]):

            messagebox.showerror("Email", "Enter a valid email address.", parent=root)

            return

        if expected.get() == "Yes" and not re.fullmatch(r"\d{2}/\d{2}/\d{4}", start_date.get().strip()):

            messagebox.showerror("Start date", "Enter the expected date as DD/MM/YYYY.", parent=root)

            return

        if not messagebox.askyesno("Confirm declaration", STATEMENT, parent=root):

            return

        data.update(address_type=address_type.get(), lives_at_address=lives.get(),

                    expect_to_watch_within_year=expected.get(), expected_start_date=start_date.get().strip())

        result.update(data)

        root.destroy()

    ttk.Button(frame, text="Continue", command=proceed).grid(row=12, column=1, sticky="e", pady=(15, 0))

    root.mainloop()

    return result or None

def local_choice(title, text, options):

    root = tk.Tk()

    root.title(title)

    root.attributes("-topmost", True)

    result = []

    box = tk.Text(root, width=85, height=24, wrap="word")

    box.pack(padx=16, pady=16)

    box.insert("1.0", text)

    box.configure(state="disabled")

    for value in options:

        def choose(v=value):

            result.append(v)

            root.destroy()

        ttk.Button(root, text=value, command=choose).pack(fill="x", padx=16, pady=4)

    root.mainloop()

    return result[0] if result else None

def run_form(cfg, *, choose=local_choice):

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:

        browser = pw.chromium.launch(headless=True)

        page = browser.new_page()

        page.goto(URL, wait_until="domcontentloaded")

        # A fresh browser must explicitly reject optional cookies before filling.

        page.locator("#onetrust-reject-all-handler").click(timeout=45000)

        page.locator("#onetrust-banner-sdk").wait_for(state="hidden")

        consent = next((c["value"] for c in page.context.cookies() if c["name"] == "OptanonConsent"), "")

        from urllib.parse import parse_qs

        groups = parse_qs(consent).get("groups", [""])[0].split(",")
        if "C0001:1" not in groups or any(g != "C0001:1" and not g.endswith(":0") for g in groups):

            raise RuntimeError("Optional-cookie rejection could not be confirmed.")

        page.locator(f"label[for=licenceAddressType-{cfg['address_type']}]").click()

        page.locator(f"label[for=livesLicence-{cfg['lives_at_address']}]").click()

        page.locator("#title button[role=combobox]").click()

        page.get_by_role("option", name=cfg["title"], exact=True).click()

        for selector, key in [("#initials", "initials"), ("#lastName", "last_name"), ("#emailAddressInput", "email")]:

            page.locator(selector).fill(cfg[key])

        if cfg["mobile"]:

            page.locator("#telephone").fill(cfg["mobile"])

        if page.locator("#lastName").input_value() != cfg["last_name"]:

            raise RuntimeError("Surname did not match.")

        def cont():

            page.get_by_role("button", name="Continue", exact=True).click()

        cont()

        page.locator("#propertyNameOrNumberTextInput").fill(cfg["house"])

        page.locator("#postcodeTextInput").fill(cfg["postcode"])

        page.get_by_role("button", name="Find address", exact=True).click()

        page.get_by_role("button", name="Select address", exact=True).wait_for()

        candidates = page.locator("main button").all_inner_texts()

        addresses = [x for x in candidates if cfg["postcode"].replace(" ", "").lower() in x.replace(" ", "").lower()]

        if not addresses:

            raise RuntimeError("No matching address results.")

        address = choose("Choose your address", "Select the exact address. Close this window to cancel.", addresses)

        if address not in addresses:

            print("Cancelled. Nothing submitted.")

            return

        page.get_by_role("button", name=address, exact=True).click()

        page.get_by_role("button", name="Select address", exact=True).click()

        cont()

        page.locator("label[for=goPaperless]").click()

        page.locator("label[for=licence-" + cfg["expect_to_watch_within_year"].lower() + "]").click()

        if cfg["expect_to_watch_within_year"] == "Yes":

            page.locator("#date-picker-licenceDate").fill(cfg["expected_start_date"])

        details = page.locator("main").inner_text()

        cont()

        page.get_by_role("button", name="Submit", exact=True).wait_for()

        final = page.locator("main").inner_text()

        approval = choose("Review your declaration", details + "\n\n" + final, ["Cancel", "I understand - submit declaration"])

        if approval != "I understand - submit declaration":

            print("Not submitted.")

            return

        page.locator("label[for=confirm-checkbox]").click()

        page.get_by_role("button", name="Submit", exact=True).click()

        page.get_by_text("You have made your declaration", exact=False).wait_for()

        choose("TV Licensing confirmation", page.locator("main").inner_text(), ["Close"])

        print("Declaration confirmation displayed locally.")

def main():

    try:

        import playwright.sync_api  # noqa: F401

    except ImportError:

        sys.exit("Playwright is required: pip install playwright && python -m playwright install chromium")

    try:

        cfg = collect_details()

        if cfg:

            run_form(cfg)

        else:

            print("Cancelled. Nothing submitted.")

    except Exception:

        # Do not leak page content or personal details into agent logs.

        try:

            root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)

            messagebox.showerror("No TV stopped", "The automation stopped. Check the website and your email for confirmation before retrying, as submission may already have occurred.", parent=root)

            root.destroy()

        except Exception:

            pass

        print("No TV stopped. Check the website manually; no further action was taken by the script.", file=sys.stderr)

        sys.exit(1)

if __name__ == "__main__":

    main()

