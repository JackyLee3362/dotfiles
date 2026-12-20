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

# 当前没有 macOS 启动项。后续在这里定义函数并增加 run_startup_item 调用。

exit "$startup_failed"
