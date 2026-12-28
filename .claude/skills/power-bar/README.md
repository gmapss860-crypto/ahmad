# power-bar

One bar above the Claude Code prompt: rings for context, 5-hour and 7-day usage, the prompt cache (warm with minutes left, or cold), and a **Master prompt** button that rewrites your draft in the prompt box without sending it.

Install: put this folder at `~/.claude/skills/power-bar` and start a new Claude Code session. That covers the terminal and local sessions in the Desktop app's Code tab. Needs Claude Code 2.1.323 or later.

In the terminal, press Ctrl+X, then Tab, then `m` to use the button. In the Desktop app, click it.

The bar only reads Claude Code's own figures. A press of Master prompt makes one call to your session's model, which counts toward your usage.

Test: run `claude plugin test` in this folder. Remove: delete the folder.
