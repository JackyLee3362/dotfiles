"""Windows 启动项；新增程序时修改 STARTUP_COMMANDS。"""

import subprocess
import sys


STARTUP_COMMANDS = [
    ["syncthing.exe", "--no-console", "--no-browser"],
]


def main():
    failed = False
    for command in STARTUP_COMMANDS:
        program = command[0]
        try:
            processes = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {program}", "/FO", "CSV", "/NH"],
                capture_output=True,
                check=True,
            )
            if f'"{program}"'.lower().encode() in processes.stdout.lower():
                print(f"{program} 已在运行，跳过。")
                continue

            subprocess.Popen(command, creationflags=subprocess.CREATE_NO_WINDOW)
            print(f"{program} 已提交启动。")
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"{program} 启动失败：{error}", file=sys.stderr)
            failed = True

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
