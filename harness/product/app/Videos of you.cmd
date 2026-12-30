@echo off
rem Double-click me. Opens the app in a window of its own.
set PYTHONUTF8=1
set P=pythonw
if exist C:\Python314\pythonw.exe set P=C:\Python314\pythonw.exe
start "" "%P%" "%~dp0app.py" %*
