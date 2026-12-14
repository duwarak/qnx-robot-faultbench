@echo off
setlocal
cd /d "%~dp0"
set "P=.venv\Scripts\python.exe"
if /i "%1"=="qnx" goto qnx
if not exist "%P%" (
  echo Create the virtual environment and install requirements.txt as described in README.md
  exit /b 1
)
if /i "%1"=="score" goto score
call build.cmd || exit /b 1
if /i "%1"=="experiment" goto experiment
if /i not "%1"=="test" exit /b 2
"%P%" tests\protocol.py || exit /b 1
"%P%" bench.py webots --smoke || exit /b 1
"%P%" bench.py mujoco --smoke || exit /b 1
"%P%" tests\integration.py || exit /b 1
echo PASS - paired Windows integration and protocol tests
exit /b 0
:qnx
call build.cmd qnx
exit /b %errorlevel%
:experiment
"%P%" bench.py webots --record || exit /b 1
"%P%" bench.py mujoco || exit /b 1
"%P%" score.py || exit /b 1
"%P%" film.py
exit /b %errorlevel%
:score
"%P%" score.py
exit /b %errorlevel%
