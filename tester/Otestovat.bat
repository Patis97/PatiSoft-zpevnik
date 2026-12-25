@echo off
rem Spusti robota zpevniku (Python + Playwright + Pillow). Parametry: --rychle  --vse  --okno  --bez-reportu
cd /d "%~dp0\.."
python tester\otestuj.py %*
pause
