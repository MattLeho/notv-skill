# No TV

A skill for Claude Code and Codex that helps complete a UK TV Licensing No Licence Needed declaration. A local Python program collects your details in a window and uses Playwright to fill the website. You confirm the statement, then review the site and approve the final submission yourself.

## Install

Requires Node.js 22.20 or later. Repository: `github.com/MattLeho/notv-skill`:

```sh
npx skills add MattLeho/notv-skill --skill notv -g
```

Choose Claude Code, Codex or both. Restart the agent if necessary. Ask it: “Use No TV to help me make a No Licence Needed declaration.”

Python, Tkinter, Playwright and the Playwright Chromium browser are required. The skill can guide the setup. The program requires an interactive desktop; remote or sandboxed agents may not be able to open its windows.

## Privacy and eligibility

Enter details directly into the local window, not the chat. The script holds them in memory and does not intentionally save or print them. They are sent to TV Licensing's website and may be handled by the browser or operating system; the input window is not an encrypted secret store. Avoid screen sharing if necessary.

A TV Licence is generally needed to watch or record live TV, or use BBC iPlayer, with limited exceptions. Check [TV Licensing's guidance](https://www.tvlicensing.co.uk/do-you-need-a-licence) for your circumstances. You are responsible for your declaration. This project is independent and not affiliated with TV Licensing or the BBC. Site changes can break automation; check the confirmation and email before retrying.

The browser runs headlessly. Personal details, address selection, final review and confirmation appear in local windows. Optional cookies are always rejected; automation stops if rejection cannot be verified.

Verified live on 6 December 2026 through final review and cancellation, with optional cookies rejected. Actual submission and confirmation are untested. Review happens in a local window, not the agent connected browser.
