"""注册每日 Scoop 快照任务；只使用 Python 标准库和 Windows schtasks。"""

import argparse
import os
import subprocess
from datetime import datetime
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="注册或更新 Scoop 快照定时任务")
    parser.add_argument("--time", default="20:00", help="每日时间，默认 20:00")
    parser.add_argument("--dry-run", action="store_true", help="只显示命令，不注册")
    args = parser.parse_args()

    try:
        daily_time = datetime.strptime(args.time, "%H:%M").strftime("%H:%M")
    except ValueError:
        parser.error("时间格式应为 HH:MM，例如 09:30")

    if os.name != "nt":
        parser.error("此脚本仅支持 Windows")

    project = Path(__file__).resolve().parents[1]
    python = project / ".venv/Scripts/pythonw.exe"
    script = project / "src/windows_scoop_snapshot.py"
    if not python.is_file() or not script.is_file():
        parser.error("找不到 Python 或快照脚本，请先执行 uv sync 并确认仓库完整")

    # 修改任务名、脚本路径或时间即可调整任务；/IT 表示仅当前用户登录时运行。
    command = [
        "schtasks", "/Create",
        "/TN", "Dotfiles-ScoopSnapshot",
        "/TR", subprocess.list2cmdline([str(python), str(script)]),
        "/SC", "DAILY", "/ST", daily_time,
        "/IT", "/F",  # /F：更新已有的同名任务
    ]
    if args.dry_run:
        print(subprocess.list2cmdline(command))
    else:
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
