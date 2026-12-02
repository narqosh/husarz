@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "ERRORLEVEL="
set "PYTHONIOENCODING=utf-8:backslashreplace"
pushd "%~dp0" 2>nul || (
    >&2 echo Husarz could not open the launcher directory.
    exit /b 1
)
rem cmd reads this block before Python can replace the launcher.
"%SystemRoot%\System32\where.exe" py.exe >nul 2>nul
(
    if errorlevel 1 (
        "%SystemRoot%\System32\where.exe" python.exe >nul 2>nul
        if errorlevel 1 (
            >&2 echo Husarz requires Python 3.9 or newer.
            popd
            exit /b 1
        )
        python.exe "%~dp0husarz_installer.py" %*
    ) else (
        py.exe -3 "%~dp0husarz_installer.py" %*
    )
    call set "HUSARZ_STATUS=%%errorlevel%%"
    popd
    setlocal EnableDelayedExpansion
    exit /b !HUSARZ_STATUS!
)
