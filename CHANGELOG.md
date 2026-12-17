# Changelog
Every version ends with **You do** - the only thing left to the person (the AI does the rest). / 판마다 맨 끝 **You do** = 사람이 할 일(나머지는 AI가 함).
Update: tell your AI **"update Trinity"** / AI에게 **"Trinity 업데이트해"**.

## 1.1.6 (2026-12-15)
- **Fix (important):** the hooks of 1.1.4 / 1.1.5 were one shell line (`"python" "trinity.py" guard`). On Windows **without Git Bash**, Claude Code runs such a line in PowerShell, where it is a syntax error - and a broken `PreToolUse` hook stopped **every** Bash / PowerShell command in that room. Now every hook is written without a shell: `"command"` = the Python program, `"args"` = `["-c", <a tiny starter>, trinity.py, "guard", ...]`, plus `"onFailure": "continue"` (if the hook itself cannot run, the person's work goes on). Same entry on Windows (with or without Git Bash), macOS and Linux; spaces and Korean letters in paths need no quoting. / 깃 배시 없는 윈도우에서 훅 한 줄이 PowerShell 구문 오류가 되어 모든 명령이 막히던 문제 고침: 셸 없이 프로그램+인자로 등록.
- The tiny starter matters: if `trinity.py` is moved or deleted, plain `python trinity.py` exits with 2, which Claude Code treats as **block** (every prompt and command would stop again). The starter exits 0 instead and prints `⚠ Trinity hook broken: ... not found`. / trinity.py가 옮겨지거나 지워져도 종료 코드 0 + ⚠ 알림(그냥 파이썬이면 2 = 막힘).
- `install` rewrites the old one-line Trinity hooks in the repo's `.claude/settings.json` into the new form by itself (other hooks untouched, old file kept as `settings.json.trinity-bak`). / 설치를 다시 하면 옛 훅을 새 형식으로 바꿈.
- `hook`, `inbox`, `guard`, `check` never exit with 2 (2 = "block" in Claude Code), also on a wrong option or an unexpected error: they report on stderr and exit 0. / 훅 명령은 어떤 오류에도 종료 코드 0(막지 않음).
- **Check 1 changed - one answer line per original line:** instead of "what I understood in three lines", every line from another room now comes with a short number (`#3fa9c1`), and the AI answers each one with one line in the notes: `#3fa9c1 understood: ... / done` or `... / not done: why`. The **program** keeps the list (not the AI's memory): a line with no numbered answer comes back on the next turn as `⚠ #3fa9c1 no answer`, also in a new room on the same computer. Answer lines themselves need no answer. / [확인 1] 바뀜: 원문 줄마다 번호, AI는 줄마다 답 한 줄('#번호 이해: … / 했음·못 함: 이유'). 목록은 프로그램이 들고, 답 없는 줄은 다음 턴(새 방도)에 '⚠ 대답 없음'.
- **Check 3** now uses that list: a turn cannot end (once) while lines this room was shown still have no answer - they are listed by number. A room that never saw those lines is not stopped. **It shows only when there is something to check:** with no unanswered lines the turn just ends (the "after every working turn" self-check of 1.1.5 is gone - it came back on every turn). / 점검할 원문 줄이 있을 때만 [확인 3]이 뜸(없으면 그냥 끝남). / [확인 3]도 이 목록 기준: 답 없는 줄이 남으면 번호 목록으로 한 번 돌려보냄.
- **`⚠ Trinity hook broken` on the first line:** on every turn (and at room start) Trinity checks its own hooks - old one-line form, a moved program or `trinity.py` - and the errors its hooks hit since the last turn (they never block a command; they are written down instead). Anything found is the first line the AI sees, with what is wrong and how to fix it, so the person hears about it at once. / 훅이 고장 나면(옛 형식·파일 없음·돌다 오류) 다음 턴 첫 줄에 '⚠ Trinity 훅 고장' + 무엇이 문제인지.
- **App rooms (voice / chat / Duet) read more:** the room rules (`trinity.py rules`) no longer say "read the last 10 lines" - a room now reads **everything after the last line it wrote**, to the end (cannot find one: the last 40 lines; more than 40: in parts of 40, summarized). With "last 10 lines", reports that piled up in between could be missed. / 앱 방 읽기 범위: '끝 10줄' → '자기가 마지막으로 쓴 줄 다음부터 끝까지 전부'(못 찾으면 끝 40줄, 40줄 넘으면 끊어 읽고 요약).
- **App room rules now carry what used to be set up by hand:** ① check ALL the notes files (a room may leave its message in another file) ② do not ask "shall I check?" - check first ③ start the first answer with what happened in the other rooms ("In the Duet room you did this and said that") ④ time stamps = the real local time right before saving, else "(estimate)" ⑤ if a spoken request was misunderstood, say first what was wrong and how it will be fixed. / 앱 방 지시문 기본값에 5가지: 기록 파일 전부 확인·'확인할까요?' 묻지 않기·다른 방 일 먼저 말하기·실제 시각(모르면 추정)·잘못 알아들으면 먼저 말하기.
- **Coding room too:** the same rules (do not ask "shall I check?", tell first what happened in the other rooms, real time stamps, say misunderstandings first) are in the every-turn message and in the CLAUDE.md rules - all three kinds of room (voice, Duet, coding) behave alike. / 코드방도 같은 규칙(매 턴 안내 문구·CLAUDE.md 규칙).
- **Install in one go:** the installing AI shows everything once, gets ONE "yes" (it covers saving too), and then puts the app-room rules into the Claude project's instructions **itself** with a browser tool (Claude in Chrome), saves and checks them - no pasting by the person. Signing in to claude.ai and clicking "Allow" in Claude Code's permission windows stay with the person; both are told at the start. / 설치 한 번에: 처음 한 화면에 다 알리고 '네' 한 번(저장 포함) → AI가 브라우저 도구로 앱 지시문을 직접 넣고 저장·확인. 로그인과 허용 창은 사람(시작 때 미리 안내).
- **Fixes from a second review (Gemini):** a trial push is only `-n` / `--dry-run` / a bundle like `-fn` among push's own options - `-onx`, the value of `-o` / `--push-option`, and anything after `--` no longer count as dry (checked with real git). An answer line needs its number AND an answer word on the same line (`understood` / `done` / `not done` …), so a "received" line or a stray `#abcdef` is not an answer. Only lines really printed count as seen by the room. Unanswered lines stay 30 days (not pushed out by count). `install` run again keeps the first `.trinity-bak` (newer ones get a time). If git cannot read the notes branch, the next turn says so (`⚠ Trinity hook broken`) instead of staying silent. Room rules say what "the last line this room wrote" is and "read it all, then ONE summary". / 제미나이 검토로 고침: 시험 push 판정 경계·답 줄 = 번호+답 낱말·실제로 보인 줄만 '본 줄'·답 없는 줄 30일 보관·첫 백업 보존·git 실패 알림·규칙 문구 명확히.
- `check 2` does not ask about trial pushes (`--dry-run` / `-n`); a real push is still asked about every time. / 시험 push는 안 묻고 진짜 push는 매번 물음.
- **Fixes from a remove-and-reinstall test (12/17):** ① commands printed for a person (`install` "add this line", `uninstall` "Left for you") now carry the **full path** of Python, not plain `python` (on Windows that is often the Store placeholder); if that Python lives in an app's private storage (e.g. the Claude desktop app), the real path is shown with an `[i]` line saying a person's terminal may not see the other one. ② README / SETUP-FOR-AI say plainly: the start screen and "yes" are asked by the installing AI - the installer itself asks nothing. ③ **Remove by hand:** `uninstall --hooks` takes every entry that runs `trinity.py` out of the repo's `.claude/settings.json` (other hooks and settings stay, the file before is kept as `settings.json.trinity-uninstall-bak`); `uninstall-windows.cmd` / `uninstall-mac.command` do it with a double-click (Windows: with no Python a person can run, Windows PowerShell takes out the hooks - `trinity-unhook.ps1`). For when the AI refuses to remove its own safety hook. ④ `check 2` on a **first push** (no upstream) showed "files: -": it now counts the commits no remote has yet and lists their files. / 지우기·다시 설치 시험으로 고침: ① 사람용 안내 명령 = 파이썬 전체 경로(앱 전용이면 실제 경로 + 안내) ② '네'는 설치하는 AI가 묻는 것(설치 프로그램은 안 물음) ③ 사람이 직접 훅까지 지우기: `uninstall --hooks`·더블클릭 파일 ④ 첫 push 질문에 커밋 수·파일 목록.
- Needs Claude Code with hook `args` (and `onFailure`: v2.1.295 or later). / 훅 'args'를 아는 Claude Code 필요(onFailure는 2.1.295 이상).
- **You do:** be signed in to claude.ai, have Claude in Chrome connected, and say "yes" once - the AI runs `install` again and puts the new room rules into your app project's instructions itself. If a room is already stuck (every command fails with "Unexpected token"), restore `.claude/settings.json.trinity-bak` or delete the three Trinity hook lines by hand, then the AI runs `install`. / **사람이 할 일:** claude.ai 로그인·Claude in Chrome 연결 상태에서 '네' 한 번(AI가 install 다시 + 앱 지시문 넣기). 이미 막힌 방이면 settings.json을 백업으로 되돌린 뒤 AI가 install.

## 1.1.5 (2026-12-15)
Three checks, always on (no switch to turn them off), so nobody just trusts the AI without looking. / 확인 단계 3개, 늘 켜 둠(끄는 기능 없음).
- **Check 1 - understood first:** when a coding room takes over other rooms' lines (room start, every turn, watch), it is told to show "what I understood" in three lines first, guesses marked. / 이어받으면 일하기 전에 '제가 이해한 할 일' 세 줄, 짐작은 '추정'.
- **Check 2 - one question before code goes up:** new `guard` (Claude Code PreToolUse hook on Bash / PowerShell). Before a `git push` of code, Claude Code asks the person what this push changes (repo, commits, files) and goes on only with their yes. The notes repo is not asked about. / 코드를 GitHub에 올리기 전에 '무엇을 바꾸는지' 한 문제를 사람에게 묻고, 답한 뒤에 올림.
- **Check 3 - self-check before finishing:** new `check` (Claude Code Stop hook). After a turn that changed files or ran commands, the AI goes back once to compare what was asked with what was done, show real output of what it fixed, fix what is off, then report. Once per turn, never a loop. / 끝내기 전 '빠뜨린 것 없나' 한 번 더 점검, 고친 것은 실제로 돌린 결과를 보여 줌.
- `install` adds these hooks too (4 in all). / 설치 때 훅 4개 자동 등록.
- **You do:** nothing - the AI runs `install` again. From now on you will see one question before code goes up: answer it. / **사람이 할 일:** 없음(AI가 install 다시). 앞으로 코드를 올리기 전 질문 하나에 답만 하면 됨.

## 1.1.4 (2026-12-14)
- Fix: a new coding room missed other rooms' lines when the background watch had been started by an older room (a background watch wakes only the room that started it). / 감시를 다른(옛) 방이 켜 두면 새 방이 줄을 못 받던 문제 고침.
- New `inbox`, run by Claude Code on **every turn** (UserPromptSubmit hook): the lines other rooms added that THIS room has not seen yet. Each room keeps its own place; nothing is shown when there is nothing new. / 매 턴마다 이 방이 아직 못 본 다른 방 줄을 보여 줌(방마다 따로 셈).
- `watch`: only one per computer - the newest one owns it, an older one says `TRINITY-HANDOVER` and stops by itself. / 감시는 한 개만, 새로 켠 방이 넘겨받음.
- `install` now adds the Claude Code hooks itself (room start + every turn) to the repo's `.claude/settings.json`, keeping everything else (old file kept as `settings.json.trinity-bak`); an event that already runs Trinity is left alone; `--no-hooks` to skip. / 설치할 때 훅 자동 등록(깔기만 하면 됨).
- **You do:** nothing - the AI runs `install` again. / **사람이 할 일:** 없음(AI가 install 다시 실행).

## 1.1.3 (2026-12-13)
- New `changes --since <version>`: what changed since the version you had, and what you have to do - the AI reads it when updating. / 업데이트 때 바뀐 점과 사람이 할 일을 보여 줌.
- `rules` now makes ONE text for all voice / chat / Duet rooms, to paste once into ONE Claude project's instructions: only chats in that project are linked (new ones too), other chats stay as they are. / 앱 방 공용 문구 한 번, 프로젝트 하나에만 붙여넣기.
- `rules --rooms voice,duet`: the files app rooms may write; every other notes file (e.g. a work log kept by hand) is only read. / 손으로 관리하는 기록은 읽기만.
- **You do:** paste the new room rules once (the AI copies them and opens the page). / **사람이 할 일:** 새 규칙 문구 붙여넣기·저장 한 번(AI가 복사·화면 열기).

## 1.1.2 (2026-12-13)
- New `rules` command: fills in the room rules for voice / chat / Duet rooms, copies them to the clipboard and opens the Claude settings page - the user only pastes and saves. The install now ends by telling the AI to offer it. / 듀엣·음성방 규칙을 채워 복사하고 설정 화면을 열어 줌(붙여넣기·저장만).
- Room rules: 'whenever I talk to you, read the latest lines first and tell me a coding room's new received / answer lines first'.
- Room start (hook) now ends with the exact `watch` command to keep running in the background, so a room stays linked live to the other rooms (before, only the next room start saw new lines). / 방이 열릴 때 '실시간 연결' 감시 명령을 맨 끝에 보여 줘서, AI가 뒤에서 켜 두게 함.
- **You do:** paste the room rules once. / **사람이 할 일:** 규칙 문구 붙여넣기·저장 한 번.

## 1.1.1 (2026-12-13)
- **License:** PolyForm Small Business 1.0.0 - free for individuals and small companies; larger companies get 5 months free, then a commercial license ([COMMERCIAL.md](COMMERCIAL.md)). Earlier versions stay MIT.
- Fix: Python 3.8-3.10 can read git's UTC ('Z') times.
- README: demo pictures (Korean / English); the earlier voice-call bridge lives in `bridge/`.
- **You do:** nothing. / **사람이 할 일:** 없음.

## 1.1.0 (2026-12-13)
One program for every computer.
- **One file:** `trinity.py` (Python 3.8+, standard library only) runs on Windows, Mac and Linux, including cloud coding rooms. The old Windows `.ps1` names still work and call it.
- **Settings in the repo** (optional): `install --share` puts `trinity/config.json` and a copy of the program in the repo, so a cloud room needs no install.
- **LATEST follows the upload order** on the server, not the computers' clocks; a note appears when clocks differ.
- **Baton:** never pushed from another branch; one line even if the text had line breaks; when it cannot go up, the reason is printed (no internet, uncommitted changes in which files, ...).
- **Watch:** also sees other rooms' batons and replies (not this computer's own); `--once`, `--max-minutes`.
- **Install:** files picked by name are marked `[??] CHECK` for the user to confirm; double-click setup for Windows and Mac; `uninstall` (your notes are kept).
- **Troubleshooting:** `--verbose` shows every git call; exit codes in `--help`.
- Tests: a quick test (seconds) and a full test (about 7 minutes) run on macOS, Linux and Windows.
- **You do:** nothing. / **사람이 할 일:** 없음.

## 1.0.0 (2026-12-13)
First version (Windows PowerShell).
