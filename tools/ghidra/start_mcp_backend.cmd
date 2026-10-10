@echo off
setlocal
for %%I in ("%~dp0..\..") do set "REPO_ROOT=%%~fI"
pushd "%REPO_ROOT%" || exit /b 1
for /f "usebackq delims=" %%I in (`python -m automation.host_paths --get project_root`) do set "PROJECT_ROOT=%%I"
for /f "usebackq delims=" %%I in (`python -m automation.host_paths --get ghidra_home`) do set "GHIDRA_HOME=%%I"
if not defined PROJECT_ROOT (
  >&2 echo Could not resolve project_root through automation.host_paths.
  popd
  exit /b 2
)
if not defined GHIDRA_HOME (
  >&2 echo Could not resolve ghidra_home through automation.host_paths.
  popd
  exit /b 2
)
if not exist "%GHIDRA_HOME%\support\launch.bat" (
  >&2 echo Ghidra launch.bat is missing under the configured ghidra_home.
  popd
  exit /b 2
)
if not exist "%PROJECT_ROOT%\runtime\ghidra_proj\cli_p.gpr" (
  >&2 echo Existing Client.dll Ghidra project is missing: runtime\ghidra_proj\cli_p.gpr
  popd
  exit /b 2
)
set "GHIDRA_MCP_ALLOW_SCRIPTS=0"
set "GHIDRA_MCP_AUTH_TOKEN="
set "GHIDRA_MCP_FILE_ROOT=%PROJECT_ROOT%"
call "%GHIDRA_HOME%\support\launch.bat" fg jdk GhidraMCP 4G "" com.xebyte.headless.GhidraMCPHeadlessServer --bind 127.0.0.1 --port 8089 --project "%PROJECT_ROOT%\runtime\ghidra_proj\cli_p.gpr" --program /Client.dll
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
