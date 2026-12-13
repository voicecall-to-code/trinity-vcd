# Changelog

## 1.1.1 (2026-12-13)
- **License:** PolyForm Small Business 1.0.0 - free for individuals and small companies; larger companies get 5 months free, then a commercial license ([COMMERCIAL.md](COMMERCIAL.md)). Earlier versions stay MIT.
- Fix: Python 3.8-3.10 can read git's UTC ('Z') times.
- README: demo pictures (Korean / English); the earlier voice-call bridge lives in `bridge/`.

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

## 1.0.0 (2026-12-13)
First version (Windows PowerShell).
