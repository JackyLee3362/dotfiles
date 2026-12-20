# Windows 通用启动入口。每个程序作为独立启动项，失败后继续处理其他项。
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

$startupFailed = $false

function Invoke-StartupItem {
    param([string]$Name, [scriptblock]$Action)

    try {
        & $Action
        Write-Host "[启动完成] $Name"
    } catch {
        $script:startupFailed = $true
        Write-Warning "[启动失败] ${Name}: $($_.Exception.Message)"
    }
}

Invoke-StartupItem -Name 'Syncthing' -Action {
    if (Get-Process -Name syncthing -ErrorAction SilentlyContinue) {
        Write-Host 'Syncthing 已在运行，跳过。'
        return
    }

    if ($env:SYNCTHING) {
        # 兼容原脚本：SYNCTHING 是包含 syncthing.exe 的目录。
        $syncthingExecutable = Join-Path $env:SYNCTHING 'syncthing.exe'
        if (-not (Test-Path -LiteralPath $syncthingExecutable -PathType Leaf)) {
            throw "找不到 Syncthing：$syncthingExecutable"
        }
    } else {
        $syncthingCommand = Get-Command syncthing.exe -CommandType Application -ErrorAction SilentlyContinue
        if ($null -eq $syncthingCommand) {
            throw '请先安装 Syncthing 并加入 PATH，或将 SYNCTHING 设置为安装目录。'
        }
        $syncthingExecutable = $syncthingCommand.Source
    }

    Start-Process -FilePath $syncthingExecutable -ArgumentList '--no-console', '--no-browser' -WindowStyle Hidden
}

# 后续程序在这里增加独立的 Invoke-StartupItem 调用。

if ($startupFailed) {
    exit 1
}
