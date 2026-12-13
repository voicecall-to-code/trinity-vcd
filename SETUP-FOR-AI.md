# SETUP-FOR-AI.md — instructions for the AI agent installing Trinity VCD

Your user said something like "install this". Do the whole setup yourself and ask only the questions marked **ASK**.
- **Speak the user's language** the whole time (whatever language they used with you), in short plain words: many users are not developers.
  Program messages come in ko / en / ja / zh / es; for any other language, translate them for the user.
- Never ask for, read, print or store passwords, tokens, codes or API keys.
- Below, `PY` means `python` on Windows and `python3` on Mac / Linux.

## 0. What the user needs (one short message)
- A **GitHub account** — ask if they have one. Only if not: open https://github.com/signup and let THEM sign up.
- Which AI rooms they use: voice, chat, Duet, cloud, PC coding room. **Any subset works**; rooms they do not use are simply left out.
- Rooms other than the PC must be able to **write** to GitHub to share. Claude's built-in GitHub connection is **read-only** on every plan
  (https://claude.com/docs/connectors/github); writing needs a connector with write access, which may depend on their plan.
  **Test each room**: ask it to append one test line; if it cannot, tell the user plainly that this room can continue (read) but not share (write),
  and that decisions made there should be told to the PC room.
- Claude's Free plan has no Claude Code: a Free user runs the commands below themselves (or with another AI tool). Trinity itself is free.

## 1. Put the tool in place
Keep this folder somewhere stable (e.g. `~/trinity-vcd` or `%USERPROFILE%\trinity-vcd`). Needs **Python 3.8+ and git** (free), nothing else.
- Check: `PY --version` and `git --version`.
- **If one is missing, install it yourself** from the official source (tell the user in one line first: "installing Python / git, free, official"):
  - Windows: `winget install -e --id Python.Python.3.12` and/or `winget install -e --id Git.Git`
    (no winget: https://www.python.org/downloads/ with "Add python.exe to PATH" ticked, https://git-scm.com/download/win).
    Then open a new terminal so the new PATH is seen.
  - Mac: `xcode-select --install` (installs git and python3 together; the user clicks "Install" in the window macOS shows).
  - Linux: the package manager (e.g. `sudo apt-get install -y python3 git`); cloud coding rooms usually have both already.
- Check again, then continue. If installing is not possible (no permission, company PC), say so plainly and give the user the links.

## 2. Repo and files
- Use the git repo the rooms already write to. If there is none, help them create a **private** GitHub repo and clone it (never public).
- Each room writes to ONE file in that repo (e.g. `notes/voice.md`, `notes/cloud.md`). Create the files for rooms that have none yet.
  A new room of the same kind (opened because the old one got full) uses the same file.
- Existing files are only READ by Trinity, never changed.

## 3. Run the installer (safe to run again)
```
PY <this folder>/trinity.py install --repo "<repo path>" --sources "voice=<file>,cloud=<file>" --share
```
`--sources` is ONE string, comma-separated, only the rooms they use. Omit it to let the installer find memo files itself; then it prints `[??] CHECK` — show the user the files it picked and ask if they are right (re-run with `--force --sources ...` if not).
`--share` also puts the settings and `trinity.py` in the repo's `trinity/` folder, so a cloud coding room can run it with no install
(`python3 trinity/trinity.py resume`). Leave it out if they use no cloud coding room.
Every line is `[OK]` or `[!!]`. Fix each `[!!]` (it says why) and run again. Do not say it works until all are `[OK]`.

## 4. Automatic start in the coding room
- If a session-start hook exists, **ASK** first, then add ONLY the line the installer printed, at the END. Change nothing else.
- If none exists, add a Claude Code `SessionStart` hook (repo `.claude/settings.json`) running that line.
- It never blocks: max 12 s; on failure it shows the reason and the last confirmed result, and retries for 3 minutes.

## 5. Room rules
**For every non-PC room** (voice / chat / Duet): **ASK** the user "Shall I also set up the rules for your voice / chat / Duet rooms?".
If yes, run `PY <tool path>/trinity.py rules --rooms <the app rooms that may write, e.g. voice,duet>` ONCE. It fills in one text
for all those rooms (their language), copies it and opens the Claude projects page; the user pastes it (Ctrl+V / Cmd+V) into ONE
project's instructions and saves. Only chats in that project are linked (new ones too); the user's other chats are untouched.
Sources NOT in --rooms (e.g. a work log the user keeps by hand) are only read by those rooms, never written.
No program can change the Claude app's instructions by itself - the paste is the one step left to the user.
The text it makes (for reference):
```
Notes live in <owner>/<repo> on GitHub. This room's file: <file>.
- Whenever I talk to you, first read the last 10 lines of <handoff file> and of the other notes files. If a coding room left new 'received' / 'answer' lines, tell me those first.
- Do NOT ask "shall I save it?". Whenever a decision, number or to-do comes up, append it right away as short lines to <file>.
  (Ask first only for things that leave the notes: sending mail, posting, paying.)
- When the conversation is getting long, or before I move to a new room, add one line "done: ... | next: ..." to <handoff file>.
```
**For coding rooms (PC, Mac, cloud)** — append to the repo's CLAUDE.md:
```
## Trinity VCD
- At session start the hook shows where work happened last (LATEST). Reference only: if I bring up something new, that comes first.
- After each piece of work, and before this room gets too long, run:
  PY <tool path>/trinity.py handoff --room code --done "<what>" --next "<next>"
  (cloud room: python3 trinity/trinity.py handoff --room cloud ...)
- To wait for new lines from other rooms: PY <tool path>/trinity.py watch (in the background).
```

## 6. Test before saying it works
1. Have the user say one test line in one of their other rooms (or append one yourself and push).
2. Run `PY <tool path>/trinity.py resume`: that file must be `<== LATEST` and the line must be shown.
3. Only then say it works. If something failed, say what and why in one sentence.

## Updating ("update Trinity")
1. Note the old version: `PY <tool path>/trinity.py --version`.
2. Get the new files: if the tool folder is a git clone, `git -C <tool path> pull`; otherwise download
   https://github.com/voicecall-to-code/trinity-vcd/archive/refs/heads/main.zip and replace the program files.
   **Keep `trinity.json`** (the user's settings) - never overwrite it.
3. Run `PY <tool path>/test/test_quick.py` - every line must be PASS.
4. Run `PY <tool path>/trinity.py changes --since <old version>` and do every change yourself
   (e.g. new room rules: run `rules --rooms ...` again so the text is copied and the page is open).
5. Tell the person, in their language, **only** the "You do" lines it printed (or "nothing to do"), in one or two sentences.
   If the repo has a shared copy (`trinity/`), run `install --share` again so cloud rooms get the new version too.

## Removing it later ("uninstall Trinity")
1. `PY <tool path>/trinity.py uninstall` — removes the small state files and the git merge setting on this computer.
   **ASK** whether to also remove the shared copy in the repo; if yes, add `--shared` (one 'remove' commit, recoverable from history).
2. **ASK**, then remove the Trinity line from the room-start hook, the `## Trinity VCD` part of CLAUDE.md, and the room rules in other rooms.
3. Move the tool folder to the trash (not a permanent delete).
4. Never delete the user's notes (memo files, handoff / replies logs) unless they ask for exactly that.

## 7. Tell the user (three sentences, their language)
- "A new room now starts from wherever you worked last."
- "Other rooms save notes on their own as you talk; you don't have to say 'save'."
- "If the internet is down it tells you why and shows the last confirmed state; it never guesses."
- If anything is inconvenient or broken, they can open an Issue on the Trinity VCD page.
