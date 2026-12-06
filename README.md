# No TV

An agent skill that helps eligible households complete a UK TV Licensing **No Licence Needed** declaration. It goes straight to the declaration, asks for your details, and shows you the information to review before submission.

You must confirm the declaration is true each time, and approve the final submission. A dry run does not submit anything.

## Install

For Claude Code or Codex, run in a terminal (requires Node.js 22.20 or later):

```sh
npx skills add MattLeho/notv --skill notv -g
```

Choose Claude Code, Codex, or both when prompted. Restart the agent if it does not pick up the new skill. This command assumes the repository is published at `github.com/MattLeho/notv`.

## Use

Ask your agent: “Use No TV to help me make a No Licence Needed declaration.”

The skill uses your agent's browser where available. It also includes an optional Python and Playwright script. The script saves screenshots, which may contain personal information; keep them private. For a script dry run, first confirm the statement is true, then run:

```sh
pip install playwright
python -m playwright install chromium
python skills/notv/scripts/declare.py --config details.json --confirm-statement
```

Copy `skills/notv/scripts/details.example.json` to a private `details.json` and fill in your details first. A run with `--submit` requires an interactive, visible browser and a separate `SUBMIT` confirmation at the review page.

## Eligibility and privacy

A TV Licence is generally needed to watch or record live TV on any channel or streaming service, or use BBC iPlayer, with limited exceptions. Check [TV Licensing's guidance](https://www.tvlicensing.co.uk/do-you-need-a-licence) for your circumstances. You are responsible for the accuracy of your declaration.

The skill sends your answers to TV Licensing when you submit. Depending on your agent and setup, information you provide may also be processed by your AI provider. Keep your details file and screenshots private. This project is independent and is not affiliated with TV Licensing or the BBC.
