# Jacky's Config

## 项目结构

应用和 shell 配置统一存放在 `src/`，按原有分类组织：`home/`、`nvim/`、`shell/`、`rime-custom/`、`autohotkey/`、`karabiner/`、`iterm2/`、`windows/` 和 `conf/`（安装笔记）。

根目录的 `dotbot.*.conf.yaml` 保留为各平台部署入口，`scripts/` 存放维护脚本，`docs/` 存放说明与迁移计划，`backup/` 存放导出的软件清单。`src/` 用于配置源文件，uv 仅管理工具依赖，不构建 Python 包。

从旧目录结构升级后，需要重新执行对应平台的 Dotbot 命令，将已有符号链接更新到 `src/` 下的新位置。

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

## 雾凇拼音：使用 Plum 手动安装

### 已使用旧版链接的机器：先迁移

本项目已移除雾凇拼音子模块。手动移除用户目录中指向旧 `dotfiles/rime-ice` 的链接项，只移除链接本身。
保留指向 `src/rime-custom` 的个人配置链接，以及真实的 `build/`、用户词典等目录。确认没有遗留的雾凇源码链接后再安装。

### Windows 安装

打开 **Git Bash**，执行：

```bash
cd ~
git clone https://github.com/rime/plum.git plum
cd ~/plum
bash rime-install iDvel/rime-ice --deploy
```

如果已有 `~/plum`，跳过 clone，进入该目录后执行 `git pull --ff-only` 即可。

安装成功后，回到 **PowerShell**，进入本 dotfiles 仓库，应用个人配置：

```powershell
uv run dotbot -c dotbot.win.conf.yaml
```

Windows 创建符号链接需要启用开发者模式或使用管理员权限。若个人配置目标已是真实文件，先备份并移走冲突文件，再执行 Dotbot；不要启用强制覆盖。

最后在小狼毫托盘菜单中选择「重新部署」。

### macOS 安装

打开 **Terminal**，执行：

```bash
cd ~
git clone https://github.com/rime/plum.git plum
cd ~/plum
bash rime-install iDvel/rime-ice --deploy
```

如果已有 `~/plum`，跳过 clone，进入该目录后执行 `git pull --ff-only` 即可。

安装成功后进入本 dotfiles 仓库，应用个人配置：

```bash
uv run dotbot -c dotbot.mac.conf.yaml
```

若个人配置目标已是真实文件，先备份并移走冲突文件，再执行 Dotbot。最后在鼠须管菜单中选择「重新部署」。以上 Dotbot 命令也会应用该平台的其他配置。

### 更新与验证

Windows 在 Git Bash、macOS 在 Terminal 中执行同一组命令：

```bash
cd ~/plum
git pull --ff-only
bash rime-install iDvel/rime-ice --deploy
```

个人修改保存在 `src/rime-custom/` 的补丁和短语中，避免直接修改安装的方案和词库。安装或更新后检查个人配置链接是否仍指向本项目；若被替换为真实文件，先备份并移走该文件，再运行对应平台的 Dotbot 命令并重新部署。

本项目的 `default.custom.yaml` 已选择全拼方案 `rime_ice`。重新部署后，切换到 Rime 测试中文输入，按 `F3` 查看本项目配置的方案菜单；出现编译错误时检查用户目录中的部署日志。

以上命令参考[雾凇拼音安装说明](https://github.com/iDvel/rime-ice#安装)，通过 [Plum](https://github.com/rime/plum) 的 `rime-install` 入口执行。安装器会下载工具、方案和词库，需要网络访问。

## 参考资料

- [dotbot: A tool that bootstraps your dotfiles ⚡️](https://github.com/anishathalye/dotbot)
