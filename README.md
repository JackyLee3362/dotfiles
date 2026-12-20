# Jacky's Config

## 项目结构

配置按软件放在 `config/<软件>/`，例如 `config/uv/uv.toml`、`config/maven/settings.xml`、`config/idea/ideavimrc` 和 `config/rime/`。Shell、iTerm2、tmux 的少量配置统一平铺在 `config/shell/`，例如 `profile.ps1`、`iterm2-trigger.json` 和 `tmux.conf`，不设子目录；不再使用 `home/`、`windows/` 目录。

根目录的 `dotbot.*.conf.yaml` 是各平台链接入口；`src/` 集中存放 Python 脚本；`scripts/` 存放 PowerShell、Bash 入口和使用说明，见 [脚本说明](scripts/README.md)；`docs/install-notes/` 保留安装笔记；`backup/` 是软件清单快照。uv 只管理工具依赖，不构建 Python 包。

从旧结构升级后，重新执行对应平台的 Dotbot 命令，修复指向旧源路径的链接。软件安装方案与插件示例见 [软件管理方案](docs/software-management.md)，当前未接入安装插件。

## 前置条件

```sh
# 下载
git clone https://github.com/JackyLee3362/dotfiles.git
## 或者
git clone git@github.com:JackyLee3362/dotfiles.git

# 进入项目
cd dotfiles

# 同步uv
uv sync

# 激活
## windows激活
.venv\Scripts\activate
## mac激活
source .venv/bin/activate

# 执行对应的配置文件
dotbot -c dotbot.win.conf.yaml
dotbot -c dotbot.mac.conf.yaml
dotbot -c dotbot.linux.conf.yaml

# 详细输出 and Dry-Run
dotbot -c xxx.yaml -v --dry-run
```

## 雾凇拼音：使用 Git 浅克隆

先安装 Rime 客户端（Windows 小狼毫、macOS 鼠须管）及 Git。雾凇源码独立安装在 Rime **用户目录**，不作为本项目子模块，不使用 Plum；个人补丁由 Dotbot 链接。

### 旧机器迁移

先退出输入法，备份用户目录的实际内容，尤其是用户词典和个人补丁。若已有 Rime 用户目录，先将整个目录改名备份，再向原位置 clone；不要直接 clone 到已有的非空目录。之后按需恢复用户词典等数据，不要把旧的上游方案文件和源码链接整体复制回去。

旧版 Dotbot 链接的目标可能是 `dotfiles/rime-ice`、`src/rime-custom` 或其他旧位置。移除旧链接时只移除链接本身，不删除其指向的源文件。新配置不再链接 `custom_phrase.txt`，而是通过 `rime_ice.custom.yaml` 让全拼读取 `dotfiles_phrase.txt`，保留上游跟踪的 `custom_phrase.txt` 不变。

若已经有自定义的 `rime_ice.custom.yaml`，先把需要的选项合并到 `config/rime/rime_ice.custom.yaml`，再备份并移走冲突文件。其他个人配置目标存在真实文件时同样先合并、备份，避免强制覆盖。

### Windows / PowerShell

以下示例使用默认用户目录；若你在小狼毫中自定义了目录，将变量改为实际路径，并同步调整 `dotbot.win.conf.yaml` 中 Rime 的目标路径。程序安装目录和用户目录不同。

```powershell
$rimeUserDir = Join-Path $env:APPDATA 'Rime'
# 确认该路径不存在，或是空目录；已有数据请先改名备份
git clone --depth 1 https://github.com/iDvel/rime-ice.git "$rimeUserDir"
```

克隆成功后，在本 dotfiles 仓库执行：

```powershell
uv run dotbot -c dotbot.win.conf.yaml
```

创建符号链接需要开发者模式或管理员权限。最后在小狼毫菜单中「重新部署」。该 Dotbot 命令也会应用其他 Windows 配置。

### macOS / Terminal

同样先备份已有目录；若使用自定义用户目录，修改变量及 `dotbot.mac.conf.yaml` 的 Rime 目标路径。

```bash
rime_user_dir="$HOME/Library/Rime"
git clone --depth 1 https://github.com/iDvel/rime-ice.git "$rime_user_dir"
```

克隆成功后，在本 dotfiles 仓库执行：

```bash
uv run dotbot -c dotbot.mac.conf.yaml
```

最后在鼠须管菜单中「重新部署」。该 Dotbot 命令也会应用其他 macOS 配置。

### 更新

Windows / PowerShell：

```powershell
$rimeUserDir = Join-Path $env:APPDATA 'Rime'
git -C "$rimeUserDir" status --short
git -C "$rimeUserDir" pull --ff-only
```

macOS / Terminal：

```bash
rime_user_dir="$HOME/Library/Rime"
git -C "$rime_user_dir" status --short
git -C "$rime_user_dir" pull --ff-only
```

自定义路径需要同步替换上面的变量。遇到本地修改或冲突先停下处理，不执行强制 reset；更新后重新部署。

自己的配置保存在 `config/rime/`，不要直接修改上游方案。`dotfiles_phrase.txt` 是个人额外文件，Git 可能将它显示为未跟踪文件；可在该 Rime 仓库的 `.git/info/exclude` 中加入 `/dotfiles_phrase.txt`，无需修改上游 `.gitignore`。

当前使用全拼 `rime_ice`，按 `F3` 查看个人方案菜单；重新部署后检查短语和候选数量是否生效。新短语文件的表名已调整，旧用户目录里的 `custom_phrase.txt` 链接需要按前述迁移步骤处理。

- [雾凇拼音上游](https://github.com/iDvel/rime-ice)
- [软件安装与 Dotbot 插件方案](docs/software-management.md)

## 参考资料

- [dotbot: A tool that bootstraps your dotfiles ⚡️](https://github.com/anishathalye/dotbot)
