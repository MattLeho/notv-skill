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
    root.title("No TV — private details")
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


def run_form(cfg):
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded")
        try:
            page.locator("#onetrust-reject-all-handler").click(timeout=4000)
        except PWTimeout:
            pass
        page.locator(f"#licenceAddressType-{cfg['address_type']}").check()
        page.locator(f"#livesLicence-{cfg['lives_at_address']}").check()
        page.locator("#title button[role=combobox]").click()
        page.get_by_role("option", name=cfg["title"], exact=True).click()
        for selector, key in [("#initials", "initials"), ("#lastName", "last_name"), ("#emailAddressInput", "email")]:
            page.locator(selector).fill(cfg[key])
        if cfg["mobile"]:
            page.locator("#telephone").fill(cfg["mobile"])
        if page.locator("#lastName").input_value() != cfg["last_name"]:
            raise RuntimeError("The surname did not match after entry.")
        def cont():
            page.get_by_role("button", name=re.compile(r"^\s*Continue", re.I)).first.click()
            page.wait_for_load_state("domcontentloaded")
        cont()
        page.get_by_label(re.compile("postcode", re.I)).first.fill(cfg["postcode"])
        page.get_by_role("button", name=re.compile("find|search|look ?up", re.I)).first.click()
        sel = page.locator("select").first
        sel.wait_for(state="visible")
        options = sel.locator("option").all_inner_texts()
        pattern = re.compile(r"^\s*" + re.escape(cfg["house"]) + r"(?:\s|,|$)", re.I)
        matches = [o for o in options if pattern.search(o)]
        if len(matches) != 1:
            raise RuntimeError("The address lookup did not return exactly one matching address. Please complete it manually.")
        sel.select_option(label=matches[0])
        cont()
        page.get_by_label(re.compile("I confirm I will never watch", re.I)).check()
        group = page.get_by_role("group", name=re.compile("expect to start watching", re.I))
        target = group if group.count() else page
        target.get_by_label(cfg["expect_to_watch_within_year"], exact=True).last.check()
        if cfg["expect_to_watch_within_year"] == "Yes":
            page.get_by_placeholder("DD/MM/YYYY").fill(cfg["expected_start_date"])
        cont()
        if not page.get_by_role("button", name=re.compile(r"^\s*(submit|submit declaration)\s*$", re.I)).count():
            raise RuntimeError("Could not identify the final submission button. Please complete the form manually.")
        root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
        approved = messagebox.askyesno("Review before submission", "Please review every detail and the declaration in the browser. Submit this declaration now?", parent=root)
        root.destroy()
        if not approved:
            browser.close()
            print("Not submitted.")
            return
        page.get_by_role("button", name=re.compile(r"^\s*(submit|submit declaration)\s*$", re.I)).click()
        page.wait_for_load_state("domcontentloaded")
        root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
        messagebox.showinfo("Check confirmation", "Check the browser for confirmation and your reference number. You can close the browser when finished.", parent=root)
        root.destroy()
        browser.close()
        print("Submission attempted. Check the confirmation page and email for your reference.")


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
