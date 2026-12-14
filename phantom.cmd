@echo off
setlocal
cd /d "%~dp0"
set "P=.venv\Scripts\python.exe"
if not exist build\phantom mkdir build\phantom
if /i "%1"=="qnx" goto qnx
if not defined VCENV set "VCENV=%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
call "%VCENV%" >nul || exit /b 1
cl /O2 /std:c11 /W4 /WX /DPHANTOM /Fo:build\marker.obj /Fe:build\marker.exe src\servo.c || exit /b 1
"%P%" phantom\stage.py || exit /b 1
if /i "%1"=="test" goto test
if /i not "%1"=="run" exit /b 2
"%P%" phantom\trial.py webots || exit /b 1
"%P%" phantom\trial.py mujoco || exit /b 1
"%P%" phantom\report.py || exit /b 1
"%P%" phantom\video.py
exit /b %errorlevel%
:test
"%P%" phantom\trial.py webots --test || exit /b 1
"%P%" phantom\trial.py mujoco --test
exit /b %errorlevel%
:qnx
if not defined SDP set "SDP=%USERPROFILE%\qnx800"
call "%SDP%\qnxsdp-env.bat" >nul || exit /b 1
qcc -Vgcc_ntox86_64 -DPHANTOM -O2 -Wall -Wextra -Werror -o build/marker.elf src/servo.c -lm || exit /b 1
ntox86_64-readelf -h -l build\marker.elf
