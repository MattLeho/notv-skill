---
name: notv
description: Help someone complete a UK TV Licensing No Licence Needed declaration using a local Python form and browser automation.
---

# No TV

Run the bundled Python script locally. It asks for personal details in a local window, confirms the declaration, fills the TV Licensing site using Playwright, and asks the user to review and approve in the same run. Do not ask the user to put their personal details in chat, command arguments, or a file. Do not read or capture the form, screenshots, or browser contents. Do not fill the site yourself using an LLM browser. The script does not save details or print them, but the browser, operating system and TV Licensing website may handle them according to their own settings and policies.

Install Python Playwright and Chromium if needed, with the user's normal package management tools:

```sh
python -m pip install playwright
python -m playwright install chromium
```

Run `python <installed-skill-directory>/scripts/declare.py` locally with a desktop for the local dialogs. Tell the user to complete the local window, review the local review window and approve or cancel when prompted. The process must be allowed to remain running while the user interacts; do not terminate it merely because it waits for input. If local GUI interaction is unavailable, explain that limitation and stop. Never submit without the user's explicit approval in this run.

The website can change. If automation fails, tell the user to check the form manually at https://www.tvlicensing.co.uk/make-declaration. Do not claim success unless the user confirms that TV Licensing displayed a confirmation. A submission attempt may have succeeded even if the script reports an error afterwards: check for confirmation before retrying.

Only if the user requests a reminder after a confirmed submission, offer a reminder for renewal; never auto-submit a future declaration.

The browser runs headlessly. Personal details, address selection, final review and confirmation appear in local windows. Optional cookies are always rejected; automation stops if rejection cannot be verified.
