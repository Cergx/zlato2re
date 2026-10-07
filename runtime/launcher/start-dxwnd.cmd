@echo off
setlocal
for %%I in ("%~dp0..\..") do set "PROJECT_ROOT=%%~fI"
pushd "%PROJECT_ROOT%" || exit /b 1
set "DXWND_EXE="
set "DXWND_WORK="
for /f "delims=" %%I in ('python -m automation.host_paths --get runtime_dxwnd_executable') do set "DXWND_EXE=%%I"
for /f "delims=" %%I in ('python -m automation.host_paths --get runtime_dxwnd_work') do set "DXWND_WORK=%%I"
if not defined DXWND_EXE (
  echo Host path resolution failed. See local/host.json.
  popd
  exit /b 2
)
if not exist "%DXWND_EXE%" (
  echo Disposable DXWnd is missing. Run: python -m automation.disposable prepare
  popd
  exit /b 2
)
if not exist "%DXWND_WORK%\dxwnd.ini" (
  echo Disposable DXWnd profile is missing. Run: python -m automation.disposable prepare
  popd
  exit /b 2
)
pushd "%DXWND_WORK%" || (popd & exit /b 1)
start "zlato2-dxwnd" "%DXWND_EXE%" /C:dxwnd.ini /R:1
set "LAUNCH_STATUS=%ERRORLEVEL%"
popd
popd
exit /b %LAUNCH_STATUS%
