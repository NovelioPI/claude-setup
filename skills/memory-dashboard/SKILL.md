---
name: memory-dashboard
description: Open a local browser page to read, edit, and delete auto-memory files from every project. Use on /memory-dashboard, or /memory-dashboard stop to turn it off.
disable-model-invocation: true
argument-hint: stop
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/server.py *)
---

# Memory dashboard

Run one command, then reply with its output only.

| Argument | Command |
|---|---|
| none | `python3 ${CLAUDE_SKILL_DIR}/scripts/server.py start` |
| `stop` | `python3 ${CLAUDE_SKILL_DIR}/scripts/server.py stop` |

`start` reuses a running server, or starts one, and opens the page in the browser. It prints the page URL; give it to the user so they can open it by hand.

The server stops by itself about 2 minutes after the last tab closes. The page's Stop button and `/memory-dashboard stop` stop it at once.
