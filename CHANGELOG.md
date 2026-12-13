# Changelog
Every version ends with **You do** - the only thing left to the person (the AI does the rest). / 판마다 맨 끝 **You do** = 사람이 할 일(나머지는 AI가 함).
Update: tell your AI **"update Trinity"** / AI에게 **"Trinity 업데이트해"**.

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
