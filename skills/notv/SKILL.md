---
name: notv
description: Help make a UK TV Licensing No Licence Needed declaration in Claude Cowork, ChatGPT Work, Claude Code or Codex, rejecting optional cookies and stopping for final review.
---

# No TV

Use the agent runtime and its connected browser. Do not require a GUI window on the user's desktop. Read [the runtime guide](references/runtimes.md) to select the route, then [the form guide](references/form.md).

Before collecting details, explain the available route. Prefer deterministic Python only when the host explicitly provides a supported connection to the same browser session the user can inspect. Never discover or enable browser debugging yourself, copy browser profiles, transfer cookies, or pretend a separately launched browser is the agent's connected tab. If no script connection is available, say that the supported route uses the host's browser tools. If the user requires script-only automation, stop and explain the missing capability.

Private input is capability-dependent. Use a host-provided private input tool only if its documentation says how values reach the script without entering model context. Ordinary chat questions, structured question boxes, masked text fields and stdin are not secret stores. If no such tool exists, explain this before asking for name, email or address; offer entering those fields directly into the connected website during user takeover, or sharing them in chat if the user prefers. Never promise that browser entry is invisible to the agent or provider. Keep mobile optional and blank by default. Do not save details in the skill, repository, memory, screenshots or reports.

Confirm this on each run before checking the declaration: no one at the address watches or records live TV on any channel or streaming service, or uses BBC iPlayer (except S4C on demand), and they will get a licence before doing so. Ask address type, whether anyone lives there, and whether they expect to start watching within the next year (and the date if yes). Someone who cannot confirm should check https://www.tvlicensing.co.uk/do-you-need-a-licence instead.

Always reject optional cookies using Essential cookies only. Verify the choice before entering personal details. Stop if rejection fails; never silently continue or accept all.

Prepare the form in the same connected browser session. Ask the user to resolve ambiguous addresses, review the complete details and approve continuation to the final page. Leave the final acknowledgement and Submit untouched for the user. Use the host's documented user-takeover mechanism, if available, to hand over that exact tab. Otherwise explain how the user can access the existing session; a fresh URL is not a handoff. If they cannot access it, stop and explain the limitation.

Do not report submission or a reference until the confirmation page or user establishes it. Do not auto-renew. Only create a renewal reminder if requested after a confirmed submission.
