# Jacky's Config

```sh
git clone https://github.com/JackyLee3362/dotfiles.git
cd dotfiles
uv tool install dotbot

# 按平台同步配置，Windows / macOS 会先浅克隆雾凇
# 已有非空 Rime 用户目录请先备份并迁移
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

更新软件时，将 `--only` 后的指令改为 `shell`；会更新本机全部已安装的 Scoop / Homebrew 软件。先安装相应包管理器，清单在 `packages/`。第三方插件的原生预演可能被跳过。

## 雾凇

Windows 默认用户目录是 `%APPDATA%/Rime`，macOS 是 `~/Library/Rime`。自定义目录需要同时修改 YAML 中的 clone 路径与 Rime 链接目标。
Git 安装在个人配置链接之前执行，已有仓库会跳过。已有非空且不是 Git 仓库的目录会报错，不自动覆盖。

```powershell
# Windows 更新
git -C "$env:APPDATA/Rime" pull --ff-only
```

```sh
# macOS 更新
git -C "$HOME/Library/Rime" pull --ff-only
```

安装或更新后，在输入法菜单中「重新部署」。个人补丁在 `config/rime/`，独立短语文件为 `dotfiles_phrase.txt`。
Windows 符号链接需要开发者模式或相应权限；已有真实文件需先合并、备份并移走。

旧 Python 定时任务入口已移除，已注册的快照任务需要先停用或删除，避免继续调用不存在的文件。本次未更改系统中的任务。
