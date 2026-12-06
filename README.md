# No TV

Help prepare a UK TV Licensing **No Licence Needed** declaration in Claude Cowork, ChatGPT Work, Claude Code or Codex. Always reject optional cookies and leave the final Submit page for the user.

## Install

Claude Code and Codex (requires Node.js as required by the skills installer):

```sh
npx skills add MattLeho/notv-skill --skill notv -g
```

Choose either or both agents. Then ask: “Use No TV to prepare my No Licence Needed declaration and stop for my final review.”

Downloads:

- [Full distribution bundle](https://raw.githubusercontent.com/MattLeho/notv-skill/main/notv.zip): extract first. Contains `notv.skill`, the full `skills/notv/` source folder and this README, matching the original bundle layout.
- [Installable .skill file](https://raw.githubusercontent.com/MattLeho/notv-skill/main/notv.skill): use this when your importer expects a `.skill` file.
- [Direct skill-upload ZIP](https://raw.githubusercontent.com/MattLeho/notv-skill/main/notv-upload.zip): use this when your importer expects a ZIP containing `notv/SKILL.md`. Do not upload the outer distribution bundle to a direct skill-ZIP importer.

For Claude Cowork, use Customize > Skills > Upload a skill where available; choose the file extension accepted by your picker. Enable the built-in browser or Claude in Chrome. These are skill packages; they do not add a plugin manifest or install a cloud connector.

ChatGPT Work desktop: ask the skill installer/creator to install the skill folder at https://github.com/MattLeho/notv-skill/tree/main/skills/notv into your local skills. Local skills do not install a cloud plugin or automatically become available on web/mobile. Enable a browser tool in the chat.

## How it works

The skill checks the runtime's capabilities, confirms the declaration and details, rejects optional cookies, prepares the form in the connected browser, and leaves that same tab for you to review and submit. It does not need popup windows on your computer.

Hosted browser tools do not universally expose Python access. When a supported same-session Chromium connection exists, the included Python adapter fills the form deterministically on the agent's machine. Otherwise the skill explains that it must use the runtime's native browser tools. If you require script-only automation, it stops rather than pretending to support that environment.

Private API-key-style input boxes are not universally available. Ordinary chat prompts and masked fields do not guarantee secrecy. The skill explains available input options before collecting personal details. Direct browser entry may still be visible to the agent/provider. No details are intentionally saved in the repository or memory.

## Compatibility and verification

| Environment | Route | Verification |
|---|---|---|
| Claude Cowork | Connected browser; optional script bridge only if explicitly provided | Instructions based on official docs; not tested in Cowork |
| ChatGPT Work desktop | Connected browser; optional script bridge only if explicitly provided | Instructions based on official docs; not tested in Work |
| Claude Code | Chrome integration or configured browser; optional CDP adapter | Not tested in Claude Code |
| Codex | Desktop browser or configured CLI browser; optional CDP adapter | Python adapter tested independently; host flow not tested |

A headless live test on 6 December 2026 rejected optional cookies, filled test details, selected an address and reached final review without submitting. The current adapter additionally preserves the host-owned tab for handoff. Actual submission and receipt of a reference are untested. Browser handoff and private-input behavior require verification in each host before advertising full support.


A TV Licence is generally required to watch or record live TV or use BBC iPlayer, with limited exceptions. Check [TV Licensing's guidance](https://www.tvlicensing.co.uk/do-you-need-a-licence). You are responsible for the accuracy of the declaration. This project is independent of TV Licensing and the BBC.

Codex question prompts: the skill prefers the available interactive question tool, including asynchronous prompts, and waits for actual answers before advancing. Ordinary prompts are not secret-entry fields.

## Build the downloads

Run `python scripts/build_package.py` and `python -m unittest discover -s tests -v` before publishing. The `.skill` and direct upload ZIP contain identical skill files, including the Python helper and both reference guides. The outer distribution ZIP includes the `.skill`, README and source. Packaging tests compare every packaged file against its source.

The main SKILL.md includes the full eligibility statement, interactive question sequence, personal-details questions, browser fallback, cookie rejection, review/handoff, confirmation and reminder rules. Runtime-specific setup and verified selectors remain in supporting references.
