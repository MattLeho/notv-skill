---
name: notv
description: Help make a UK TV Licensing No Licence Needed declaration in Claude Cowork, ChatGPT Work, Claude Code or Codex, rejecting optional cookies and stopping for final review.
---

# No TV

Use the agent runtime and its connected browser. Do not require a GUI window on the user's desktop. Read [the runtime guide](references/runtimes.md) to select the route, then [the form guide](references/form.md).

## Interactive questions

Use the host's interactive question tool for eligibility, choices, personal details (if the user chooses to share them with the agent), address selection and review. In Codex/ChatGPT Work, prefer `request_user_input_async` when available. It returns immediately: the question is still pending. Wait for the user's actual reply; do not treat the tool return, a preselected option, silence or elapsed time as an answer. Do not advance dependent form steps, duplicate the questions in chat, or end the turn in a way that dismisses the pending prompt. You may do independent preparation while waiting. If no independent work remains, wait for new input using the runtime's available wait/yield mechanism.

If `request_user_input_async` is absent, use `request_user_input` only in a mode where it is available. In Claude, use `AskUserQuestion` or its documented equivalent. Inspect the tool schema and respect its question and option limits; split larger batches when required. Fall back to a short numbered chat question only when no interactive question tool is available or the tool explicitly fails. Do not switch modes just to obtain a question tool.

Start with an interactive eligibility confirmation (full statement below), then address type, occupancy and expected viewing within the next year. Ask the date only when needed. Include an input preference choice before collecting personal details: share through ordinary prompts, or enter directly in the browser. Explain that ordinary prompts are visible to the agent and are not secure secret boxes. For personal details, ask title/initials/surname, email, and house/postcode in a compact batch; leave mobile blank unless requested. Reuse only details supplied or confirmed in this run. Before final handoff, use an interactive review choice: continue to final page, change details, or cancel. The final Submit remains for the user.

Before collecting details, explain the available route. Prefer deterministic Python only when the host explicitly provides a supported connection to the same browser session the user can inspect. Never discover or enable browser debugging yourself, copy browser profiles, transfer cookies, or pretend a separately launched browser is the agent's connected tab. If no script connection is available, say that the supported route uses the host's browser tools. If the user requires script-only automation, stop and explain the missing capability.

Private input is capability-dependent. Use a host-provided private input tool only if its documentation says how values reach the script without entering model context. Ordinary chat questions, structured question boxes, masked text fields and stdin are not secret stores. If no such tool exists, explain this before asking for name, email or address; offer entering those fields directly into the connected website during user takeover, or sharing them in chat if the user prefers. Never promise that browser entry is invisible to the agent or provider. Keep mobile optional and blank by default. Do not save details in the skill, repository, memory, screenshots or reports.

Confirm this on each run before checking the declaration: no one at the address watches or records live TV on any channel or streaming service, or uses BBC iPlayer (except S4C on demand), and they will get a licence before doing so. Ask address type, whether anyone lives there, and whether they expect to start watching within the next year (and the date if yes). Someone who cannot confirm should check https://www.tvlicensing.co.uk/do-you-need-a-licence instead.

Always reject optional cookies using Essential cookies only. Verify the choice before entering personal details. Stop if rejection fails; never silently continue or accept all.

Prepare the form in the same connected browser session. Ask the user to resolve ambiguous addresses, review the complete details and approve continuation to the final page. Leave the final acknowledgement and Submit untouched for the user. Use the host's documented user-takeover mechanism, if available, to hand over that exact tab. Otherwise explain how the user can access the existing session; a fresh URL is not a handoff. If they cannot access it, stop and explain the limitation.

Do not report submission or a reference until the confirmation page or user establishes it. Do not auto-renew. Only create a renewal reminder if requested after a confirmed submission.
