@echo off
echo Starting MyLang Compiler Frontend...
echo.

REM Check if a simple HTTP server is available
where python >nul 2>&1
if not errorlevel 1 (
    echo Using Python's built-in HTTP server...
    cd /d "%~dp0frontend\src"
    echo.
    echo Frontend available at: http://localhost:8000
    echo Press Ctrl+C to stop the server
    echo.
    python -m http.server 8000
) else (
    REM Check for Node.js
    where node >nul 2>&1
    if not errorlevel 1 (
        echo Using Node.js HTTP server...
        cd /d "%~dp0frontend\src"
        npx http-server -p 8000 -c-1
    ) else (
        echo Error: Neither Python nor Node.js found
        echo Please install Python or Node.js to serve the frontend
        echo.
        echo Alternatively, you can:
        echo 1. Open frontend\src\index.html directly in a browser
        echo 2. Use any other HTTP server to serve the frontend\src directory
        pause
        exit /b 1
    )
)

pause
