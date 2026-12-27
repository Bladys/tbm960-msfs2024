@echo off
cd /d "%~dp0"
"%SystemRoot%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" -nologo -platform:x64 -optimize+ -warn:4 -out:EnregistreurVol.exe EnregistreurVol.cs
