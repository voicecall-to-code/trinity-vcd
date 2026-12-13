#!/bin/bash
# Trinity VCD - double-click setup for Mac (also works on Linux: bash setup-mac.command).
# Checks git and python3 (on a Mac both come with Apple's free Command Line Tools),
# then asks for your notes repo folder (drag it into this window) and runs the installer.
cd "$(dirname "$0")" || exit 1
echo
echo " Trinity VCD setup"
echo " -----------------"
if [ "$(uname)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1; then
  echo " git and Python 3 are not installed. macOS will now offer Apple's free Command Line Tools."
  echo " Click 'Install' in the window that opens, wait until it finishes, then double-click this file again."
  xcode-select --install
  read -r -p " Press Enter to close. " _
  exit 0
fi
for t in git python3; do
  if ! command -v "$t" >/dev/null 2>&1; then
    echo " [!!] $t is not installed. Mac: run 'xcode-select --install'. Linux: install $t with your package manager."
    read -r -p " Press Enter to close. " _
    exit 1
  fi
done
echo
echo " Drag your notes folder (the git repo your rooms write to) into this window, then press Enter:"
read -r -p " > " REPO
REPO="${REPO%"${REPO##*[![:space:]]}"}"          # trailing spaces
REPO=$(printf '%s' "$REPO" | sed 's/\\\(.\)/\1/g')     # Terminal escapes spaces ( ) ' & , when a folder is dragged in
REPO="${REPO#\'}"; REPO="${REPO%\'}"; REPO="${REPO#\"}"; REPO="${REPO%\"}"
[ -n "$REPO" ] && python3 "$(pwd)/trinity.py" install --repo "$REPO"
echo
read -r -p " Press Enter to close. " _
