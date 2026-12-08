@echo off
if exist quickbms.exe goto work
echo QuickBMS.exe not found - get it here:
echo http://aluigi.altervista.org/quickbms.htm
goto quit
:work
if _%1 == _ goto help
quickbms.exe -d %~n0.bms %1 .
goto quit
:help
echo Usage: %~nx0 filename.pak
:quit
echo.
pause
