# Jacky's Config

```sh
git clone --recurse-submodules https://github.com/JackyLee3362/dotfiles.git
cd dotfiles
uv tool install dotbot

# 已有仓库先初始化雾凇子模块
git submodule update --init --recursive

# 按平台同步配置
dotbot -c dotbot.win.conf.yaml --exit-on-failure
dotbot -c dotbot.mac.conf.yaml --exit-on-failure
dotbot -c dotbot.linux.conf.yaml --exit-on-failure
```

只运行自己平台的一条命令。预览加 `--dry-run`。配置保存在 `config/`，任务顺序由 YAML 编排，不再使用 Python 入口。

## 软件

```sh
# Windows 安装清单
dotbot --plugin src/scoop.py -c packages/windows.conf.yaml --only scoop --exit-on-failure

# macOS 安装清单
dotbot --plugin src/brew.py -c packages/macos.conf.yaml --only brew cask tap brewfile --exit-on-failure
```

Scoop 插件只补齐未安装软件。macOS 的 brew/cask 跳过已安装软件，Brewfile 由 brew bundle 处理安装和升级。先安装对应包管理器；第三方插件的原生预演可能被跳过。

## 雾凇

雾凇源码由 `rime-ice/` 子模块管理，Dotbot 链接方案、词库和个人配置，不链接 `build/`。更新及备份说明见 [Rime 安装与更新](docs/rime.md)。

旧 Python 定时任务入口已移除，已注册的快照任务需要先停用或删除，避免继续调用不存在的文件。本次未更改系统中的任务。
