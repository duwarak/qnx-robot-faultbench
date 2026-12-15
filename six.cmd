@echo off
setlocal
cd /d "%~dp0"
set "P=.venv\Scripts\python.exe"
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
if /i "%1"=="learn" goto learn
if /i "%1"=="mujoco" goto run
if /i "%1"=="webots" goto run
if /i "%1"=="report" goto report
if /i "%1"=="video" goto video
exit /b 2
:learn
"%P%" six\fetch.py || exit /b 1
"%P%" six\train.py
exit /b %errorlevel%
:run
"%P%" six\trial.py %1 %2
exit /b %errorlevel%
:report
"%P%" six\report.py
exit /b %errorlevel%
:video
"%P%" six\video.py
exit /b %errorlevel%
