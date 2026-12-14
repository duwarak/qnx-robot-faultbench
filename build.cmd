@echo off
setlocal
if not exist build mkdir build
if /I "%1"=="qnx" goto qnx
if not defined VCENV set "VCENV=%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
call "%VCENV%" >nul || exit /b 1
cl /O2 /std:c11 /W4 /WX /Fo:build\servo.obj /Fe:build\servo.exe src\servo.c
exit /b %errorlevel%
:qnx
if not defined SDP set "SDP=%USERPROFILE%\qnx800"
call "%SDP%\qnxsdp-env.bat" >nul || exit /b 1
qcc -Vgcc_ntox86_64 -O2 -Wall -Wextra -Werror -o build/servo.elf src/servo.c -lm || exit /b 1
ntox86_64-readelf -h -l build\servo.elf
