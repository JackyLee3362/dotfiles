# Windows 启动入口，业务逻辑在 start_windows.py 中。
$python = Join-Path $PSScriptRoot '../.venv/Scripts/python.exe'
& $python (Join-Path $PSScriptRoot '../src/start_windows.py') @args
exit $LASTEXITCODE
