---
name: notv
description: Prepare or renew a UK TV Licensing No Licence Needed declaration using interactive questions, Python where supported, and connected-browser fallback in Claude Cowork, ChatGPT Work, Claude Code or Codex.
---

# No TV: No Licence Needed declaration

Go straight to https://www.tvlicensing.co.uk/make-declaration. Skip the optional licence-check questionnaire. Confirm the statement and details, reject optional cookies, fill the form and leave the final Submit page for the user. A demo or paused run submits nothing and creates no reminder.

## 1. Ask using interactive prompts

Use the host's interactive question tool for the statement, choices, personal details (if shared with the agent), address selection and final review.

- **Codex / ChatGPT Work:** prefer `request_user_input_async` when available. It returns immediately while the question remains pending. Wait for the actual user response. A preselected option, silence, elapsed time and the tool returning are not answers. Do not advance dependent steps or duplicate pending questions in chat. Do independent preparation if useful, then use the host's wait/yield mechanism. Do not end the turn in a way that dismisses a pending prompt.
- If that tool is absent, use `request_user_input` only when available in the current mode. Do not switch modes just to obtain it.
- **Claude:** use `AskUserQuestion` or the documented interactive equivalent.
- Respect the tool's question/option limits; split larger batches. Suggested choices are not approval until the user submits them. The user can enter a different answer.
- Only if no interactive tool exists or it explicitly fails, ask a short numbered list in chat and wait. Do not skip questions because a structured tool is asynchronous.
- A request to pause, stop or fix something pauses the declaration immediately. Never interpret it as confirmation.

## 2. Confirm the statement on every run

Show this statement and ask **Yes, I confirm / No, I cannot confirm**:

> No one in my household ever watches: any TV channel live (BBC, ITV,
> Channel 4, U&Dave, international channels); programmes as they are
> broadcast on any TV service (Freeview, Sky, Virgin Media, EE TV); live TV on
> any streaming service (Prime Video, ITVX, NOW, Netflix, YouTube); or
> anything on BBC iPlayer (apart from S4C on demand). This covers watching,
> recording and downloading on every device. I will buy a licence before
> watching in any of these ways.

Household means everyone at the address. Never store this confirmation as a standing answer. If they cannot confirm, stop and point them to https://www.tvlicensing.co.uk/do-you-need-a-licence to check their circumstances. Read the site's actual declaration before checking it; ask again if it materially differs from what the user confirmed.

Ask these choices, in batches supported by the interactive tool:

1. Address type: **Home** / Student / Business.
2. Does anyone live at the address? **Yes** / No.
3. Expect to start watching live TV or using BBC iPlayer within the next 12 months? **No** / Yes.
4. If Yes, ask the expected date (DD/MM/YYYY) and validate a real date in that period.

## 3. Confirm personal details

Before collecting them, explain which input route is available. Ordinary interactive question boxes, chat, masked fields and stdin are not secret stores. Use a host-provided private-input tool only if its documentation explains how values reach the automation without entering model context. Never promise browser entry is invisible to the agent/provider.

Offer **Share details through the prompts / Enter directly in the connected browser**. For direct entry, use the host's documented takeover mechanism and wait for control to return. For prompts, ask:

1. Name as **Title Initials Lastname**, e.g. Mr A Example. The site asks for initials, not a full first name.
2. Email address (required; the reference is sent there).
3. House number or name, and postcode.
4. Mobile is optional: **leave blank** unless the user requests it.

Use details already supplied in this run as proposed defaults and ask only for what is missing or needs confirmation. Do not retrieve personal details from old demos or recordings. If the user explicitly supplies a local defaults file, read only that named file and ask them to verify it. Never persist statement confirmation. Save personal defaults only if explicitly requested, outside the skill/repository and shared artifacts; never put them in memory, screenshots or reports.

## 4. Choose the execution route

Read [runtime setup](references/runtimes.md). Run automation on the agent's available computer/runtime. Do not require desktop popups or Tkinter windows on the user's PC.

**Python preferred when supported:** if the host explicitly exposes a supported connection to the same Chromium browser session the user can inspect, run `scripts/declare.py` as described in the runtime guide. It takes newline-delimited JSON on stdin, asks for exact address selection, and stops at final review without submitting. Keep its process alive for each response. It does not accept the old `--config` / `--submit` commands.

**Connected-browser fallback:** when that Python connection is unavailable, say so briefly and use the agent's connected-browser tools to do the same steps. Browser use is the normal fallback; do not stop just because Python cannot attach. Stop only if no browser is available, or if the user explicitly insists on script-only execution. Read [the verified form guide](references/form.md) for current labels, selectors and page transitions.

Never discover or enable browser debugging yourself, copy profiles or cookies, or launch a separate browser and claim it is the connected session. Only use APIs exposed and permitted by the host.

## 5. Always reject optional cookies

Choose **Essential cookies only** (`#onetrust-reject-all-handler`) before entering personal details. Verify the banner disappears and the choice is retained. Where cookies are inspectable, validate OptanonConsent: C0001 enabled and all other listed categories disabled. A fresh session must explicitly reject; an existing session may retain a verified prior rejection. If rejection cannot be verified, stop. Never accept all or silently continue after a timeout.

## 6. Fill and review

Follow the form guide in the same connected tab:

1. About you: address type and occupancy reveal further fields. Select Title, fill initials, surname and email. Leave mobile blank unless provided. Re-read surname to catch autofill changes. Continue.
2. Address: enter house/name and postcode, Find address, then choose the exact result. Ask the user if ambiguous; never guess. Results are buttons, not a dropdown. Select address, verify it and Continue.
3. Declaration: check only after the current-run statement confirmation. Answer the next-year question and date if needed.
4. Show every completed field and the declaration to the user in the current session. Use an interactive review choice: **Continue to final page / Change details / Cancel**. Do not treat a vague acknowledgement as approval.
5. After approval, Continue to the final enforcement notice. Leave its final acknowledgement and Submit untouched. Hand over that exact tab with the host's documented takeover tool. A fresh link does not transfer a filled session. If the user cannot access the session, explain the limitation and stop.

If the form changes or automation fails, stop at the current tab. Do not retry from the start blindly. Report what remains unfinished without exposing personal details in logs.

## 7. Confirmation and renewal reminders

Report successful submission and a reference only after the confirmation page or user establishes them. Read the validity from the actual confirmation rather than promising a fixed duration. An attempted submission is not proof of success; check the existing page/email before retrying.

Only after a confirmed real submission, and only if requested, create a renewal reminder using the host's scheduling tool. Around 22 months is an example for a two-year declaration; use the actual validity and user preference. Verify scheduling succeeded. A reminder must recheck circumstances and the statement, never auto-submit. Do not promise proactive renewal unless the reminder actually exists.

For a submitted declaration needing correction, use TV Licensing's current update/contact guidance and the reference number; never create a duplicate declaration to correct a typo.
