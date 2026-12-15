@echo off
setlocal
if not exist build mkdir build
if not defined SDP set "SDP=%USERPROFILE%\qnx800"
call "%SDP%\qnxsdp-env.bat" >nul || exit /b 1
@echo off
qcc -Vgcc_ntox86_64 -O2 -Wall -Wextra -Werror -o build/probe.elf src/probe.c -lm || exit /b 1
mkifs probe.build build/probe.ifs || exit /b 1
ntox86_64-readelf -h build/probe.elf
