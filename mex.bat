@echo off
setlocal EnableDelayedExpansion

set target=%1

set "UV_VERSION=0.13.15"

if "%target%"=="ensure-uv" goto ensure-uv
if "%target%"=="hooks" goto hooks
if "%target%"=="install" goto install
if "%target%"=="lint" goto lint
if "%target%"=="unit" goto unit
if "%target%"=="test" goto test
if "%target%"=="fuzzing" goto fuzzing
if "%target%"=="docs" goto docs
echo invalid argument %target%
exit /b 1


:ensure-uv
set "CURRENT_UV_VERSION="
where uv >nul 2>nul
if %errorlevel% equ 0 (
    for /f "tokens=2" %%v in ('uv --version 2^>nul') do set "CURRENT_UV_VERSION=%%v"
)
if not "%CURRENT_UV_VERSION%"=="%UV_VERSION%" (
    if "%CURRENT_UV_VERSION%"=="" (set "FOUND=none") else (set "FOUND=%CURRENT_UV_VERSION%")
    echo Installing uv %UV_VERSION% ^(found: !FOUND!^)...
    set "PSModulePath="
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/%UV_VERSION%/install.ps1 | iex"
    if !errorlevel! neq 0 exit /b !errorlevel!
    @REM Ensure uv's default Windows install directory is available in the current session
    set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)
exit /b 0


:hooks
@REM install pre-commit hooks when not in CI
if "%CI%"=="" (
    uv run pre-commit install
    if !errorlevel! neq 0 exit /b !errorlevel!
)
exit /b 0


:install
call :ensure-uv
if %errorlevel% neq 0 exit /b %errorlevel%

@REM install packages from lock file in local virtual environment
echo installing package
uv sync
if %errorlevel% neq 0 exit /b %errorlevel%

call :hooks
exit /b %errorlevel%


:lint
@REM run the linter hooks from pre-commit on all files
echo linting all files
uv run pre-commit run --all-files
exit /b %errorlevel%


:unit
@REM run the test suite with all unit tests
echo running unit tests
uv run pytest -m "not integration"
exit /b %errorlevel%


:test
@REM run the unit and integration test suites
echo running all tests
uv run pytest --numprocesses=auto --dist=worksteal
exit /b %errorlevel%


:fuzzing
@REM run the fuzzing test suite
echo running fuzzing tests
uv sync --group fuzzing
uv run pytest -m fuzzing --numprocesses=auto --dist=worksteal --no-cov
exit /b %errorlevel%


:docs
@REM use sphinx to auto-generate html docs from code
echo generating docs
uv run sphinx-apidoc -f -o docs/source mex
if %errorlevel% neq 0 exit /b %errorlevel%
uv run sphinx-build -aE -b dirhtml docs docs/dist
exit /b %errorlevel%
