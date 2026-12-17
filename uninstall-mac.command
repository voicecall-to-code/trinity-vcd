#!/bin/bash
# Trinity VCD - double-click REMOVE for Mac (also Linux: bash uninstall-mac.command), for a person doing it by hand.
# An AI may refuse to take out the "before a push" question hook (it is its own safety check) - this does it for you.
# It runs: trinity.py uninstall --hooks  (small state files, the merge setting, and the Trinity hooks in
# <notes folder>/.claude/settings.json). Your notes are kept; every other hook and setting stays.
cd "$(dirname "$0")" || exit 1
echo
echo " Trinity VCD remove"
echo " ------------------"
echo " This takes Trinity off this computer: its hooks in your notes folder's .claude/settings.json"
echo " (room start, every turn, before a push, end of turn) and its small state files. Your notes are kept."
echo
read -r -p " Type Y and press Enter to go on (anything else stops): " OK
if [ "$OK" = "Y" ] || [ "$OK" = "y" ]; then
  if command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    python3 "$(pwd)/trinity.py" uninstall --hooks
  elif command -v python3 >/dev/null 2>&1; then
    echo " [!!] python3 is older than 3.8 ($(python3 -V 2>&1)). Install Python 3.8 or newer from https://www.python.org/downloads/ and run this again."
  else
    echo " [!!] python3 is not installed. Mac: run 'xcode-select --install'. Linux: install python3."
  fi
  echo
  echo " Last steps (by hand): take the '## Trinity VCD' part out of CLAUDE.md, the room rules out of your Claude"
  echo " project's instructions, and move this folder to the Trash."
fi
echo
read -r -p " Press Enter to close. " _
