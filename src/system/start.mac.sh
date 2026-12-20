#!/bin/bash
# macOS 通用启动入口。启动项在后台运行，失败后继续处理其他项。
set -euo pipefail

startup_failed=0

run_startup_item() {
    local name="$1"
    shift
    if ( set -e; "$@" ); then
        printf '[启动完成] %s\n' "$name"
    else
        startup_failed=1
        printf '[启动失败] %s\n' "$name" >&2
    fi
}

start_syncthing() {
    local syncthing_executable log_dir
    if pgrep -x syncthing >/dev/null 2>&1; then
        printf '%s\n' 'Syncthing 已在运行，跳过。'
        return 0
    fi

    if [[ -n "${SYNCTHING_BIN:-}" ]]; then
        syncthing_executable="$SYNCTHING_BIN"
    elif command -v syncthing >/dev/null 2>&1; then
        syncthing_executable="$(command -v syncthing)"
    elif [[ -x /opt/homebrew/bin/syncthing ]]; then
        syncthing_executable=/opt/homebrew/bin/syncthing
    elif [[ -x /usr/local/bin/syncthing ]]; then
        syncthing_executable=/usr/local/bin/syncthing
    else
        printf '%s\n' '请先安装 Syncthing，或将 SYNCTHING_BIN 设置为可执行文件的绝对路径。' >&2
        return 1
    fi

    if [[ ! -x "$syncthing_executable" ]]; then
        printf 'Syncthing 不可执行：%s\n' "$syncthing_executable" >&2
        return 1
    fi

    log_dir="$HOME/Library/Logs/dotfiles"
    mkdir -p "$log_dir" || return 1
    nohup "$syncthing_executable" --no-browser >>"$log_dir/syncthing.log" 2>&1 < /dev/null &
    printf 'Syncthing 已提交后台启动，日志：%s/syncthing.log\n' "$log_dir"
}

run_startup_item 'Syncthing' start_syncthing

# 后续程序在这里增加独立的 run_startup_item 调用。

exit "$startup_failed"
