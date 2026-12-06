# Runtime routes

## Claude Cowork

Install the ZIP containing the notv folder under Customize > Skills > Upload a skill, where available. Enable its built-in browser or Claude in Chrome. Use that browser's documented tools and leave the final tab open for review. The browser can be on the desktop while code runs in a cloud session: do not assume Python can attach to it. No Tkinter windows. If a supported same-session script bridge is explicitly exposed, the Python route below is available; it is not assumed or bundled as a Cowork integration.

## ChatGPT Work

On desktop, install the filesystem skill into ~/.agents/skills/notv using the supported skill installer, or ask @skill-creator to install the supplied skill folder. Use the connected browser tools available in the chat. Follow their documented takeover flow at the end. Web/mobile deployment and workspace skill distribution are separate from local filesystem installation; this repository does not install a cloud plugin or publish to the plugin directory. Do not claim a terminal install adds the skill to every Work surface.

No direct Python access to the built-in browser is assumed. No universal secure-input tool is assumed. Use the native route unless the runtime explicitly supports script attachment.

## Claude Code

Install with `npx skills add MattLeho/notv-skill --skill notv -a claude-code -g`.
Use Claude in Chrome if enabled (`claude --chrome`, subject to its prerequisites), or an explicitly configured browser tool. A normal terminal session has no browser tools by default. If none is present, ask the user to enable a browser integration, rather than launch an inaccessible form and call it a handoff.

## Codex

Use `request_user_input_async` for interactive questions when it is available, and wait for the actual response. A tool that returns immediately is supported; it does not need to block. Use `request_user_input` only when that tool is available in the current mode. This applies in both desktop and CLI environments according to their exposed tools.

Install with `npx skills add MattLeho/notv-skill --skill notv -a codex -g`.
The desktop app can use available browser tools. CLI/IDE sessions need an explicitly configured browser integration; a Python installation alone does not provide user-visible browser handoff.

## Optional deterministic Python bridge

Only when the runtime already supplies a loopback Chromium CDP endpoint for its connected browser, open one fresh `https://www.tvlicensing.co.uk/make-declaration` tab there and run:

```sh
python -m pip install playwright
python <skill-dir>/scripts/declare.py --cdp <host-provided-loopback-endpoint>
```

Keep the terminal process open. Exchange newline-delimited JSON using the terminal's stdin/session tools (not shell interpolation). First send the details object with `confirmed_statement: true`, `title`, `initials`, `last_name`, `email`, `house`, `postcode`, and optional `mobile`, `address_type`, `lives_at_address`, `expect_to_watch_within_year`, `expected_start_date` (DD/MM/YYYY). This confirms a statement already given by the user in this run; the agent must not manufacture it.

The script returns `choose_address` and exact candidates. Ask the user, then send `{"address":"the exact selected candidate"}`. It returns `review_details`; the complete details are now visible in the connected tab. After user review, send `{"details_reviewed":true}` to advance, or false to cancel. It returns `ready_for_user`, disconnects, and leaves the tab at the final Submit page. It never submits or closes the host browser.

This is an opt-in adapter, not an integration that unlocks hidden browser access. It works with a headless host browser only when the host also provides a way for the user to view/take over that session. Stdin avoids command-line arguments and files, but the tool payload can still be part of the agent transcript. Address candidates are returned to the agent. Respect that disclosure.


Sources checked 6 December 2026:
- https://support.claude.com/en/articles/16607400-use-the-built-in-browser-in-claude-cowork
- https://code.claude.com/docs/en/chrome
- https://support.claude.com/en/articles/12512180-use-skills-in-claude
- https://learn.chatgpt.com/docs/get-started-with-work
- https://learn.chatgpt.com/docs/build-skills
