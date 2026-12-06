---
name: notv
description: Submit (or renew) a UK TV Licensing "No Licence Needed" declaration for anyone, going straight to the declaration form and skipping the licence-check questionnaire.
---

# TV Licence: No Licence Needed declaration

Works for any user. Goes straight to https://www.tvlicensing.co.uk/make-declaration.
The licence-check quiz at /licence-check is optional and gets skipped.

The declaration is a legal statement. A user who watches live TV on any
channel or service, or uses BBC iPlayer, needs a licence, and the fine for
watching without one is up to £1,000. So the declaration statement is
**confirmed by the user on every run** and is never stored as a standing answer.
Everything else can be saved as a setup default.

## 1. How to ask the questions

The same rule covers all three question points: the statement, the personal
details and the final review.

- **Clickable prompts only when the client can wait for the answer.** Use the
  structured-question tool (`AskUserQuestion` in Claude, `request_user_input` in
  Codex, or the equivalent) only if that tool blocks until the user answers.
  Default option first; the user can always type their own answer.
- **Otherwise, put the questions directly in chat** as a short numbered list with
  the defaults in bold, and end the turn. They stay visible after the turn ends,
  so the user can answer whenever they like. Never send a prompt that might
  vanish or auto-dismiss while the user isn't looking.

**Statement and choices** (one prompt, or one numbered block in chat)
1. The statement in step 2: "Yes, I confirm" / "No, someone watches live TV or
   iPlayer". If No, stop and point to "Buy a licence".
2. Address type: **Home** / Student / Business
3. Does anyone live at the address? **Yes** / No
4. Expect to watch live TV or iPlayer in the next 12 months? **No** / Yes (then ask the date)

**Personal details** (one prompt, or one numbered block in chat)
1. Name as "Title Initials Lastname", e.g. "Mr M Smith". The site asks for initials, not a first name.
2. Email (required, valid). The reference number gets sent there.
3. House number or name, and postcode
4. Mobile: optional, **leave blank** by default

Offer answers you already know (from an earlier run or a saved details.json) as
the default, so a repeat run is quick.

Save the answers to a `details.json` shaped like `scripts/details.example.json`.
Keep it on the user's machine or in the working folder only. Never put it in
the skill, in memory or in a shared artifact.

## 2. The statement (confirmed on every run, never saved)

> No one in my household ever watches: any TV channel live (BBC, ITV,
> Channel 4, U&Dave, international channels); programmes as they're
> broadcast on any TV service (Freeview, Sky, Virgin Media, EE TV); live TV on
> any streaming service (Prime Video, ITVX, NOW, Netflix, YouTube); or
> anything on BBC iPlayer (apart from S4C on demand). This covers every
> device. I'll buy a licence before I watch any of these.

"Household" means everyone at the address. A user who can't confirm this needs
a licence, and the fine for watching without one is up to £1,000.

## 3. Run it

**Option A: script on the user's computer** (needs Python):
```
pip install playwright && python -m playwright install chromium
python scripts/declare.py --config details.json --confirm-statement      # dry run, stops at review
python scripts/declare.py --config details.json --confirm-statement --submit
```
Do the dry run first and show the user the review text it prints. Only after
they say yes, run with `--submit`. Review the page again in that run; the script
requires the user to type SUBMIT before sending. The browser stays visible. If a page has
changed, the script pauses so the user can finish that step by hand.
Run it on the user’s computer using an available terminal. If interactive
review is unavailable, use the built-in browser or stop.

**Option B: the built-in browser** (no install). Open the URL above, then:
1. About you: `#licenceAddressType-Home`, `#livesLicence-Yes`, Title dropdown
   (`#title` combobox, then the option), `#initials`, `#lastName`, `#emailAddressInput`,
   `#telephone` (optional, so skip it unless the user gave a number). Re-read `#lastName` afterwards, because browser autofill can mangle it. Continue.
2. About the address: postcode lookup, then pick the house. Continue.
3. Your declaration: tick "I confirm I will never watch…" only after step 2's
   yes, and answer the 12-month question. Continue.
4. Review: show every field back to the user under the rule in step 1
   ("Submit" / "Change something"). Submit only on an explicit "Submit" or "yes".

Choose "Essential cookies only" on the cookie banner.

## 4. Approval, submitting and reminders

- Submitting always needs the user's explicit approval of the review, given in
  this run. Answers to earlier questions don't count as approval.
- Report the reference number. The confirmation says how long the declaration
  lasts (in practice about 2 years).
- **A demo or dry run creates no reminder and submits nothing.**
- Only after a real submission, and only if the user asks, set up a *reminder*
  scheduled task about 22 months out that re-runs this skill, including the
  statement. Never auto-submit on a schedule: the statement has to be true when
  it's made.

To fix a submitted declaration (a typo in the name, a new email), use
https://www.tvlicensing.co.uk/faqs/FAQ7 with the reference number.
