@echo off
title RampDoor MMU ship client test
cd /d "%~dp0RampDoor"
for /d %%J in (".tools\jdk*") do set "JAVA_HOME=%CD%\%%J"
set "GRADLE_USER_HOME=%CD%\.gradle-home"
set "JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir=Z:/rampdoor-no-such-dir"
echo RampDoor client test is running. A Minecraft window will open and close by itself - please do not touch it.
echo Log: %~dp0_claude_transfer\ship-client-tests.log
call gradlew.bat -PclientTests runClientGameTest --offline --console=plain > "%~dp0_claude_transfer\ship-client-tests.log" 2>&1
echo EXIT %ERRORLEVEL%>> "%~dp0_claude_transfer\ship-client-tests.log"
echo Done. You can close this window.
pause
