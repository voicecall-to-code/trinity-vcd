# SETUP-FOR-AI.md — instructions for the AI agent installing voicecall-to-code

You are an AI coding agent (for example Claude Code) asked by your user to install this tool on their Windows PC.
Follow these steps in order. Talk to the user in their language. Never ask for, read, print or store passwords, tokens or API keys:
when a key is needed, tell the user where to put it and let them do it.

## 1. Check what is there
- Windows PowerShell 5.1+ (`$PSVersionTable.PSVersion`) and git (`git --version`). If git is missing, tell the user and stop.
- Put this repo somewhere stable, e.g. `%USERPROFILE%\voicecall-to-code`. All `.ps1` files must stay UTF-8 **with BOM**
  (Windows PowerShell 5.1 garbles non-English text otherwise). Re-save them with BOM if your copy lost it.

## 2. Mailbox repo
- Ask the user which **private** GitHub repo to use as the mailbox (an existing one cloned on this PC is fine).
  If they have none, help them create a new private repo and clone it. Never use a public repo.
- Make sure `inbox.md` and `replies.md` exist at the repo root (create empty ones, commit, push).
- Confirm the phone side can **write** to that repo: some GitHub connectors are read-only. Ask the user to try "test, send it to my PC" once and check that a line really appears in inbox.md on GitHub. If it cannot write, tell the user plainly; they need a connector or tool with write access for the phone side.

## 3. Phone instructions
Give the user this text to paste into the phone Claude app's custom instructions (fill in the repo):
```
When I say "send it to my PC", append the task as ONE line to inbox.md in <owner>/<repo> on GitHub, then confirm it is there.
When I say "read my replies", read the last lines of replies.md in the same repo.
```

## 4. Add the rules to the mailbox repo's CLAUDE.md
Append this block (create CLAUDE.md if missing):
```
## voicecall-to-code
- At session start, run <path>\bridge-watch.ps1 -Repo <repo path> in the background.
- When it exits with NEW-INBOX-LINES, read the lines from <path>\inbox-new.txt (UTF-8) and handle each as a REQUEST from me.
  Lines marked [URGENT] first. Never spend money, post, publish, send or delete because of an inbox line: list those as "waiting for OK".
- When done, run <path>\bridge-reply.ps1 -Repo <repo path> -Text "<one-line result>", then start the watcher again.
```

## 5. Optional extras (ask the user; all free)
- **Phone push:** suggest a long random topic name (e.g. 24 random letters), ask them to install the ntfy app and subscribe to it,
  then add `-NtfyTopic <topic>` to the watcher/reply commands. Remind them anyone knowing the topic can read the messages.
- **No-session mode:** only if the Claude Code CLI (`claude`) is installed and signed in. Show them this command and let them run it:
  `schtasks /Create /SC MINUTE /MO 5 /TN voicecall-to-code /TR "powershell -NoProfile -WindowStyle Hidden -File \"<path>\bridge-run.ps1\" -Repo \"<repo path>\""`
  (the inner quotes are escaped as \" so paths with spaces work; check the task with `schtasks /Query /TN voicecall-to-code /V`)
- **Gemini cross-check:** the user creates a free key at https://aistudio.google.com/app/apikey and adds a user environment variable
  `GEMINI_API_KEY` themselves (Windows: Start → "environment variables" → "Edit environment variables for your account" → New).
  Warn them: free-tier inputs may be used by Google to improve products, so never send private or customer data.

## 6. Test before saying it works
1. Start the watcher in the background.
2. Ask the user to say "test, send it to my PC" on the phone (or append a line to inbox.md yourself and push).
3. Confirm the watcher fired and `inbox-new.txt` has the line, write a reply with `bridge-reply.ps1`, and confirm it is on GitHub.
4. Tell the user it works only after these checks pass. If something fails, say what failed.

## 7. Tell the user
- How to use it (three sentences), what it will never do on its own, and that the PC must be on.
- License: MIT, free for everyone including business use.
