@echo off
cd /d "%~dp0"
python brawl_arena.py
if errorlevel 1 (
    echo.
    echo The game did not start. Check that Python and Pygame are installed.
    pause
)
