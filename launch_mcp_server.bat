@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
set "MODE=%~1"
set "HOST=%~2"
set "PORT=%~3"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python 3.10+ was not found in PATH.
    exit /b 1
)

if "!MODE!"=="" (
    echo Select transport mode:
    echo   1^) stdio ^(launched by an MCP client^)
    echo   2^) http ^(Streamable HTTP^)
    echo   3^) sse ^(legacy HTTP SSE^)
    set /p "CHOICE=Mode [1-3] (default 1): "
    if "!CHOICE!"=="" set "CHOICE=1"
    if /i "!CHOICE!"=="1" set "MODE=stdio"
    if /i "!CHOICE!"=="2" set "MODE=http"
    if /i "!CHOICE!"=="3" set "MODE=sse"
    if /i "!CHOICE!"=="stdio" set "MODE=stdio"
    if /i "!CHOICE!"=="http" set "MODE=http"
    if /i "!CHOICE!"=="sse" set "MODE=sse"
)

if /i not "!MODE!"=="stdio" if /i not "!MODE!"=="http" if /i not "!MODE!"=="sse" (
    echo [ERROR] Invalid mode: !MODE! ^(expected stdio, http, or sse^).
    exit /b 1
)

if /i "!MODE!"=="stdio" goto run

if "!HOST!"=="" (
    set /p "HOST=Listen host (default 127.0.0.1): "
    if "!HOST!"=="" set "HOST=127.0.0.1"
)
if "!PORT!"=="" set /p "PORT=Listen port (default 8000): "
if "!PORT!"=="" set "PORT=8000"

:port_loop
echo !PORT!| findstr /r "^[0-9][0-9]*$" >nul
if errorlevel 1 goto port_invalid
if !PORT! LSS 1 goto port_invalid
if !PORT! GTR 65535 goto port_invalid
goto run

:port_invalid
echo Invalid port, please enter a number between 1 and 65535.
set /p "PORT=Listen port (default 8000): "
if "!PORT!"=="" set "PORT=8000"
goto port_loop

:run
echo Starting DynaChartView MCP Server
echo   Transport: !MODE!
if /i "!MODE!"=="http" echo   Endpoint:  http://!HOST!:!PORT!/mcp
if /i "!MODE!"=="sse" echo   Endpoint:  http://!HOST!:!PORT!/sse
echo Press Ctrl+C to stop.

if /i "!MODE!"=="stdio" (
    python "%SCRIPT_DIR%dynachartview_mcp_server.py" --transport stdio
) else (
    python "%SCRIPT_DIR%dynachartview_mcp_server.py" --transport !MODE! --host !HOST! --port !PORT!
)
exit /b !errorlevel!
