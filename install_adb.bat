@echo off
:: 1. Check for Administrator privileges and self-elevate if needed
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Requesting Administrator privileges...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

echo Downloading Android Platform Tools (ADB)...
powershell -Command "Invoke-WebRequest -Uri 'https://dl.google.com/android/repository/platform-tools-latest-windows.zip' -OutFile '%TEMP%\adb.zip'"

echo Extracting to C:\adb...
if not exist "C:\adb" mkdir "C:\adb"
powershell -Command "Expand-Archive -Path '%TEMP%\adb.zip' -DestinationPath '%TEMP%\adb_extract' -Force"
xcopy /s /y /q "%TEMP%\adb_extract\platform-tools\*" "C:\adb\" >nul

:: Clean up temp files
del "%TEMP%\adb.zip"
rmdir /s /q "%TEMP%\adb_extract"

echo Adding C:\adb to System PATH...
powershell -Command "$p = [Environment]::GetEnvironmentVariable('Path', 'Machine'); if ($p -notlike '*C:\adb*') { [Environment]::SetEnvironmentVariable('Path', $p + ';C:\adb', 'Machine') }"

echo.
if exist "C:\adb\adb.exe" (
    echo ADB installed successfully! You can close this window.
) else (
    echo Installation FAILED. ADB was not found in C:\adb.
)
pause
