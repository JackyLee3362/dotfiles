# 通用启动入口

```text
src/system/
  start.windows.ps1
  start.mac.sh
  README.md
```

按平台集中维护启动项，当前只有 Syncthing，后续程序追加到同一个平台入口。这里不存放应用本身的配置。
入口手动运行；Dotbot 不会自动执行，也不会注册开机任务。不安装软件。

## Windows

从仓库根目录执行：

```powershell
.\src\system\start.windows.ps1
```

Syncthing 已在运行则跳过；否则通过 PATH 查找 syncthing.exe。兼容原来的 SYNCTHING 环境变量（填写安装目录）。
使用隐藏窗口启动，不打开浏览器。

添加其他启动项时，在脚本末尾增加：

```powershell
Invoke-StartupItem -Name '程序名' -Action {
    # 在这里启动该程序，必要时用 Start-Process -WindowStyle Hidden
}
```

## macOS

```bash
bash src/system/start.mac.sh
```

Syncthing 已在运行则跳过；否则检查 SYNCTHING_BIN（可执行文件路径）、PATH、Homebrew 默认路径。
程序后台运行，入口可继续处理其他启动项。Syncthing 日志位于 ~/Library/Logs/dotfiles/syncthing.log。
后台启动成功只表示已提交启动，不代表程序已就绪；异常退出请查看日志。

添加新程序时，定义启动函数并在末尾增加 `run_startup_item '程序名' 启动函数名`；长期运行的程序需要后台启动，避免阻塞后续启动项。

## 行为与迁移

- 单个启动项失败时继续执行其余项；发现启动失败时，入口最终返回非零状态。
- 已有指向 system/windows/start-syncthing.ps1、system/mac/start-syncthing.sh 或 src/syncthing/start.ps1 的快捷方式、任务需要更新到新入口。
- 本次未注册任务、未启动程序，也未更改已有后台服务。
- Windows 登录任务可调用通用入口；macOS 若需要常驻进程监控，应由 launchd 或 brew services 分别托管程序，而非依赖批量启动脚本的进程生命周期。

参考：[Syncthing 自动启动](https://docs.syncthing.net/users/autostart.html)。
