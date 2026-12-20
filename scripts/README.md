# 脚本

在仓库根目录运行。

先执行 `uv sync`。`start.windows.ps1` 只调用 Python；Windows 启动项维护在 `src/start_windows.py` 的 `STARTUP_COMMANDS` 中。

```powershell
# Windows 启动项：Syncthing
.\scripts\start.windows.ps1

# 注册 Scoop 快照任务：默认每天 20:00，当前用户登录时执行
uv run python src/register_tasks_windows.py

# 自定义时间；预览可加 --dry-run
uv run python src/register_tasks_windows.py --time 09:30
```

已有快照任务需重新运行注册脚本，更新执行路径。

定时任务需要先执行 `uv sync` 并安装 Scoop，输出为 `backup/windows-scoop-list.txt`。

```bash
# macOS 启动入口，暂无启动项
bash scripts/start.mac.sh
```
