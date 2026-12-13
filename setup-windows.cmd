@echo off
rem Trinity VCD - double-click setup for Windows.
rem Checks Python 3 and git (installs them with winget, the official Windows installer, if missing),
rem then asks for your notes repo folder (drag it into this window) and runs the installer.
setlocal
cd /d "%~dp0"
echo.
echo  Trinity VCD setup (Windows)
echo  ---------------------------

set "WINGET=1"
where winget >nul 2>nul || set "WINGET="

call :findpy
if not defined PY if not defined WINGET (
  echo  [!!] Python 3.8+ is not installed, and this Windows has no winget ^(the official installer^) to add it.
  echo       Opening the official download page: install it ^(tick "Add python.exe to PATH"^), then run this file again.
  start "" https://www.python.org/downloads/
  goto :end
)
if not defined PY (
  echo  Python 3 is not installed. Installing it now - free, official ^(winget^).
  echo  If a window asks you to agree, read it and agree to continue.
  winget install -e --id Python.Python.3.12
  call :findpy
)
if not defined PY (
  echo  [!!] Could not install Python automatically.
  echo       Install it from https://www.python.org/downloads/ ^(tick "Add python.exe to PATH"^), then run this file again.
  goto :end
)

where git >nul 2>nul
if errorlevel 1 if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
where git >nul 2>nul
if errorlevel 1 if not defined WINGET (
  echo  [!!] git is not installed, and this Windows has no winget to add it.
  echo       Opening the official download page: install it, then run this file again.
  start "" https://git-scm.com/download/win
  goto :end
)
where git >nul 2>nul
if errorlevel 1 (
  echo  git is not installed. Installing it now - free, official ^(winget^).
  winget install -e --id Git.Git
  if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
)
where git >nul 2>nul
if errorlevel 1 (
  echo  [!!] Could not install git automatically.
  echo       Install it from https://git-scm.com/download/win, then run this file again.
  goto :end
)

echo.
echo  Drag your notes folder ^(the git repo your rooms write to^) into this window, then press Enter:
set "REPO="
set /p "REPO=> "
if not defined REPO goto :end
set "REPO=%REPO:"=%"
if not defined REPO goto :end
echo.
"%PY%" "%~dp0trinity.py" install --repo "%REPO%"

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
if not defined PY for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
exit /b
