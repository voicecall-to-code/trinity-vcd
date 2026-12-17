# SETUP-FOR-AI.md — instructions for the AI agent installing Trinity VCD

**Tell the user this first:** Trinity works properly only if every question the installing AI asks is understood and answered.
/ 설치하는 AI가 묻는 것을 다 이해하고 답해야 정상 작동합니다.

Your user said something like "install this". Do the whole setup yourself, **in one go**: one start screen, one "yes" (section 0-1), then no more questions until it is done.
People stop using a tool that makes them come back several times.
- **Speak the user's language** the whole time (whatever language they used with you), in short plain words: many users are not developers.
  Program messages come in ko / en / ja / zh / es; for any other language, translate them for the user.
- Never ask for, read, print or store passwords, tokens, codes or API keys.
- Below, `PY` means `python` on Windows and `python3` on Mac / Linux.
  For a command the **user** types in their own terminal, give the full Python path that `install` / `uninstall` print - plain
  `python` is often the Microsoft Store placeholder ("Python was not found"), and a Python inside an app (e.g. the Claude desktop
  app) may not be visible in the user's terminal at all (the program says so with an `[i]` line).

## 0. What the user needs (one short message)
- A **GitHub account** — ask if they have one. Only if not: open https://github.com/signup and let THEM sign up.
- Which AI rooms they use: voice, chat, Duet, cloud, PC coding room. **Any subset works**; rooms they do not use are simply left out.
- Rooms other than the PC must be able to **write** to GitHub to share. Claude's built-in GitHub connection is **read-only** on every plan
  (https://claude.com/docs/connectors/github); writing needs a connector with write access, which may depend on their plan.
  **Test each room**: ask it to append one test line; if it cannot, tell the user plainly that this room can continue (read) but not share (write),
  and that decisions made there should be told to the PC room.
- Claude's Free plan has no Claude Code: a Free user runs the commands below themselves (or with another AI tool). Trinity itself is free.

## 0-1. One start screen, one "yes" (before doing anything)
Show the user ONE message, in their language, with everything at once, and get ONE "yes":
- **What you will do:** install the tool, link the notes files, add the coding-room rules, and **put the app-room rules into the Claude
  project's instructions and save them** (section 5). Say plainly: *Trinity does not work without these steps; this "yes" covers all of them,
  saving included - you will not be asked again.* Not "shall I…?": these steps are required, not optional.
- **The answers you need** (section 0), asked in the same message: GitHub account yes/no, which rooms they use, which Claude project
  holds those rooms (default: a project named "Trinity").
- **Have ready (only they can do these):**
  1. Be **signed in to claude.ai** in the browser. You never sign in for them.
  2. When Claude Code shows a **permission window** (Allow / Deny), click Allow - an AI cannot click it for them.
  3. A **browser tool** for you (Claude in Chrome extension, connected). If it is missing they install / connect it now, before the yes;
     the install cannot finish without it.
Signing in, a permission window and connecting the browser tool are not questions - they are the only things left to the user, told here once.
**This start screen and "yes" are YOURS to ask - the installer does not ask.** `trinity.py install` (and `setup-windows.cmd` /
`setup-mac.command`) asks nothing and installs right away. So never run `install` before the user's "yes", and never tell the user
"the installer will ask you" - if they type the command themselves, no question appears.
After the yes, do sections 1-6 without asking again. Stop only for something only the user can do (sign in, a permission window,
a missing browser tool) - say exactly what, then go on. A plain "Where?" / "[??] CHECK" fix you can decide yourself, decide.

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

## 4. Automatic start and every turn in the coding room (the installer does it)
- `install` adds four Claude Code hooks to the repo's `.claude/settings.json` by itself (everything else in that file is kept,
  the old file is saved as `settings.json.trinity-bak`). Each is written **without a shell** - `"command"`: the Python program,
  `"args"`: `["-c", <tiny starter>, trinity.py, <subcommand>, ...]` (the starter exits 0 with a warning if trinity.py is gone - plain Python would exit 2 = block), `"onFailure": "continue"` - so it runs the same on Windows (with or without Git Bash),
  macOS and Linux. Do NOT rewrite them as one command line: on Windows without Git Bash that line goes to PowerShell and fails,
  and a failing `PreToolUse` hook stops every command. These hook commands always exit 0 (never 2 = block).
  - `SessionStart` -> `trinity.py hook`: where work happened last. Never blocks: max 12 s; on failure it shows the reason and the last confirmed result, and retries for 3 minutes.
  - `UserPromptSubmit` -> `trinity.py inbox`: on every turn, the lines other rooms added that THIS room has not seen yet
    (each room keeps its own place, so it works even when the background watch belongs to another room). Shows nothing when there is nothing new.
  - `PreToolUse` (Bash / PowerShell) -> `trinity.py guard`: **check 2** - before a `git push` of code, Claude Code asks the person
    one question (what this push changes: repo, commits, files); it goes up only after they answer yes. The notes repo is not asked about.
  - `Stop` -> `trinity.py check`: **check 3** - only while lines from other rooms that this room was shown still have no numbered answer: you are sent back once, with that list, to compare
    what was asked with what was done and to show real output of what you fixed. Do it honestly; then report.
- **Check 1** comes with the lines themselves: every line from another room has a number (`#3fa9c1`). Answer EACH line with one
  line in the notes, with its number: `#3fa9c1 understood: ... / done` or `#3fa9c1 understood: ... / not done: why` (guesses marked).
  Trinity keeps the list itself: a line with no numbered answer comes back as `⚠ #3fa9c1 no answer` on the next turn (also in a new room),
  and the Stop hook lists the ones this room was shown before it lets the turn end. Do not answer several lines with one summary.
- If the output starts with `⚠ Trinity hook broken`, tell the user that line first, word for word. Fix it only as it says
  (back up `.claude/settings.json`, run `install` again) and only after the user agrees.
- The three checks are always on; there is no switch to turn them off. Do not remove these hooks unless the user uninstalls Trinity.
- An event that already runs Trinity (in any settings file, also through a room-start script) is left alone. `--no-hooks` skips this.
- The background `watch` is only for a room that is idle. Only one runs per computer: the newest takes over and an older one
  stops with `TRINITY-HANDOVER` - do NOT start it again in that room.

## 5. Room rules
**For every non-PC room** (voice / chat / Duet) — a **required** step (covered by the start "yes" of section 0-1, do not ask again):
1. Run `PY <tool path>/trinity.py rules --rooms <the app rooms that may write, e.g. voice,duet> --no-open` ONCE. It prints one text for all
   those rooms (their language) and copies it.
2. With your **browser tool** open claude.ai > Projects > the project from section 0-1 (create it if missing) > its instructions.
   - Not signed in: stop, ask the user to sign in in that window, then go on. Never type a password or code.
3. If the instructions already hold a Trinity paragraph (from the line starting "My notes live on GitHub" / "내 기록은 GitHub" to the
   "done: ... | next: ..." line), **replace** it with the new text; otherwise **add** the new text at the end. Never change any other line. A line the user added inside
   that paragraph (not one of Trinity's own lines) is kept, right after the new text.
4. Save (the start "yes" covers it), then open the instructions again and check the new text is there. Tell the user in one line.
   If the check fails, or any step cannot be done (page changed, not saved), the install is **NOT finished**: do not say it works -
   stop, and tell the user exactly what failed and how to run it again ("update Trinity" / "install" again). No paste fallback.
- **No browser tool:** the install is not finished - tell the user "connect Claude in Chrome so I can finish", then do steps 2-4.
  Do not leave the paste to the user. If the page cannot be found or saving fails, say exactly where it stopped.
- Not from the phone app: run this from the computer (Claude Code with the browser tool).
Only chats in that project are linked (new ones too); the user's other chats are untouched.
Sources NOT in --rooms (e.g. a work log the user keeps by hand) are only read by those rooms, never written.
The text it makes (for reference):
```
Notes live in <owner>/<repo> on GitHub. This room's file: <file>.
- Whenever I talk to you, do NOT ask "shall I check?" - first check <file>, <handoff file> and ALL the other notes files (another room may leave its message for you in a different file, so never read just one). In each file read EVERYTHING after the last line this room wrote, to the end (the mark: the last line this room wrote in its own file, and its time - in other files, the lines written after that time); if you cannot find a line this room wrote, read the last 40 lines. If that is more than 40 lines, read all of it 40 lines at a time, then tell me ONE summary of the key points (do not just read the last few lines). If a coding room left new 'received' / 'answer' lines, tell me those first. After checking, START your first answer with what happened in the other rooms (e.g. "In the Duet room you did this and said that"), briefly, then answer what I said.
- Time stamps on your lines: check the real local time right before you save, so it matches the time it reaches GitHub. If you cannot check it, add '(estimate)' after the time.
- If you misunderstood what I said (speech recognition errors too), first say what you got wrong and how you will fix it, then go on.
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
- When the person talks to you, do not ask "shall I check?": new lines from other rooms come first, and your first answer starts with
  what happened there ("In the Duet room you did this and said that"), briefly.
- Time stamps on lines you write: the real local time right before you save; if you cannot check it, add "(estimate)".
- If you misunderstood what the person said (speech recognition errors too), first say what you got wrong and how you will fix it.
```
The same rules as the app rooms, so all three kinds of room behave alike.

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
   (e.g. new room rules: put the new text into the project's instructions yourself as in section 5 - tell the user first in one line).
5. Tell the person, in their language, **only** the "You do" lines it printed (or "nothing to do"), in one or two sentences.
   If the repo has a shared copy (`trinity/`), run `install --share` again so cloud rooms get the new version too.

## Removing it later ("uninstall Trinity")
1. `PY <tool path>/trinity.py uninstall` — removes the small state files and the git merge setting on this computer.
   **ASK** whether to also remove the shared copy in the repo; if yes, add `--shared` (one 'remove' commit, recoverable from history).
2. **ASK**, then remove the Trinity hooks: `PY <tool path>/trinity.py uninstall --hooks` takes every entry that runs `trinity.py` out of
   the repo's `.claude/settings.json` (all other hooks and settings stay; the file before is kept as `settings.json.trinity-uninstall-bak`).
   If you will not remove a hook yourself (e.g. the `guard` hook is your own safety check), **say so plainly and give the user the way
   to do it without you**: double-click `uninstall-windows.cmd` / `uninstall-mac.command` and type Y (on Windows it works even with no
   Python the user can run), or the command above with the **full path** of Python that `uninstall` printed.
   Then **ASK** and remove the Trinity line from any room-start script of the user's, the `## Trinity VCD` part of CLAUDE.md, and the room rules in other rooms.
3. Move the tool folder to the trash (not a permanent delete).
4. Never delete the user's notes (memo files, handoff / replies logs) unless they ask for exactly that.

## 7. Tell the user (three sentences, their language)
- "A new room now starts from wherever you worked last."
- "Other rooms save notes on their own as you talk; you don't have to say 'save'."
- "If the internet is down it tells you why and shows the last confirmed state; it never guesses."
- If anything is inconvenient or broken, they can open an Issue on the Trinity VCD page.
