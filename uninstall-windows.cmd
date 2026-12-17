@echo off
rem Trinity VCD - double-click REMOVE for Windows, for a person doing it by hand (no AI needed).
rem An AI may refuse to take out the "before a push" question hook (it is its own safety check) - this does it for you.
rem It runs: trinity.py uninstall --hooks  (small state files, the merge setting, and the Trinity hooks in
rem <notes folder>\.claude\settings.json). Your notes are kept. With no Python you can run, it takes out only the hooks
rem (with Windows PowerShell). Every other hook and setting stays; the file before is kept as settings.json.trinity-uninstall-bak.
setlocal
cd /d "%~dp0"
echo.
echo  Trinity VCD remove (Windows)
echo  ----------------------------
echo  This takes Trinity off this computer: its hooks in your notes folder's .claude\settings.json
echo  (room start, every turn, before a push, end of turn) and its small state files. Your notes are kept.
echo.
set "OK="
set /p "OK=Type Y and press Enter to go on (anything else stops): "
if /i not "%OK%"=="Y" goto :end

call :findpy
echo.
if defined PY (
  "%PY%" "%~dp0trinity.py" uninstall --hooks
) else (
  echo  No Python found that this window can run - taking out only the hooks, with Windows PowerShell.
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0trinity-unhook.ps1"
)
echo.
echo  Last steps (by hand): take the '## Trinity VCD' part out of CLAUDE.md, the room rules out of your Claude
echo  project's instructions, and move this folder to the Recycle Bin.

:end
echo.
pause
exit /b

:findpy
set "PY="
for %%P in (python.exe python3.exe) do (
  if not defined PY for /f "delims=" %%X in ('where %%P 2^>nul') do (
    if not defined PY "%%X" -c "import sys; sys.exit(0 if sys.version_info[:2]>=(3,8) else 1)" >nul 2>nul && set "PY=%%X"
  )
)
if not defined PY for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" "%%D\python.exe" -c "import sys" >nul 2>nul && set "PY=%%D\python.exe"
exit /b
