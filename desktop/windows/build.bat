@echo off
rem Builds ScrollOfWisdomReader.exe with the C# compiler that is part of Windows. Nothing needs to be installed.
cd /d "%~dp0"
set CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe
if not exist "%CSC%" set CSC=%WINDIR%\Microsoft.NET\Framework\v4.0.30319\csc.exe
if not exist "%CSC%" (
  echo The .NET Framework 4 compiler was not found on this PC.
  pause
  exit /b 1
)
"%CSC%" /nologo /codepage:65001 /target:winexe /optimize+ /win32icon:logo.ico /out:ScrollOfWisdomReader.exe /r:System.Windows.Forms.dll /r:System.Drawing.dll ScrollOfWisdomReader.cs
if errorlevel 1 (
  echo.
  echo The build failed. Please send the lines above back.
  pause
  exit /b 1
)
echo.
echo Done: ScrollOfWisdomReader.exe is in this folder. Double-click it to start.
pause
