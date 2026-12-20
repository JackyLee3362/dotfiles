# 软件安装与 Dotbot 插件方案

当前状态：调研方案，尚未下载插件、启用软件安装任务或安装软件。现有根目录 YAML 只负责配置链接。

## 职责与目录

采用每平台一份安装清单，避免把所有电脑当前装的软件直接变成必装项。

```text
config/<软件>/                       # 自己维护的配置
packages/windows.conf.yaml         # 计划：Scoop 清单
packages/macos.conf.yaml           # 计划：brew / cask 清单
packages/linux-apt.conf.yaml       # 计划：Debian/Ubuntu 清单
vendor/dotbot-scoop/               # 计划：固定版本的第三方插件
vendor/dotbot-brew/
scripts/                          # 计划：统一入口和环境检查
docs/install-notes/                # 现有安装笔记，不是有效的安装清单
```

`backup/windows-scoop-list.txt` 是快照；`docs/install-notes/` 中旧的 `dotbot.*.shell.yaml` 实际只有注释。
其中 linux 文件主要记录 Brew 命令，不能按文件名直接视为 Linux APT 清单。

## 已确认的插件

| 场景 | 插件 | 已公开的接口 | 建议 |
| --- | --- | --- | --- |
| Windows | [JamJar00/dotbot-scoop](https://github.com/JamJar00/dotbot-scoop) | scoop 下的 buckets 和 apps | 优先试点，先检查本机 Scoop 兼容性 |
| macOS | [d12frosted/dotbot-brew](https://github.com/d12frosted/dotbot-brew) | brew、cask、tap、brewfile、services | 先用 brew/cask 列表；不在首批管理服务 |
| Debian/Ubuntu | [bryant1410/dotbot-apt](https://github.com/bryant1410/dotbot-apt) | APT 软件安装 | 确认发行版后再接入，不套用于所有 Linux |

这些是 [Dotbot 官方目录](https://github.com/anishathalye/dotbot/wiki/Plugins) 收录的第三方插件，不是 Dotbot 核心内置的软件包管理器。
存在多个同名 Brew 插件，必须固定具体仓库，不能混用它们的配置选项。

## Windows 示例

以下只是未来 `packages/windows.conf.yaml` 的示例，不会由当前链接入口运行：

```yaml
- scoop:
    buckets:
      - main
      - extras
    apps:
      - git
      - neovim
      - ripgrep
      - lazygit
```

插件就绪后，从仓库根目录显式加载：

```powershell
uv run dotbot --plugin-dir vendor/dotbot-scoop -c packages/windows.conf.yaml
```

Scoop 是否已安装、bucket 是否可用、失败是否正确返回非零状态，需要在接入试点中核实。
安装不了的 GUI 应用可以后续补 WinGet；同一软件指定一个管理器，避免重复安装。

## macOS 示例

未来 `packages/macos.conf.yaml`：

```yaml
- brew:
    - git
    - neovim
    - ripgrep
    - lazygit
- cask:
    - visual-studio-code
```

```bash
uv run dotbot --plugin-dir vendor/dotbot-brew -c packages/macos.conf.yaml
```

若更喜欢 Homebrew 原生清单，可改为一个 Brewfile 配合插件的 brewfile 指令；两种形式二选一，避免维护重复清单。
所调研的 Brew 插件会尝试引导安装 Homebrew，这应在接入时作为明确步骤检查，不能将所有插件假定为只安装清单中的应用。

## 插件如何保存

建议将审查过的插件源码快照保存到 `vendor/` 并纳入当前 Git 仓库，记录上游地址、提交 SHA、许可证和本地改动。
这样不依赖每次启动联网下载插件，也不会在主项目增加子模块初始化步骤。
目前不下载，实施时再选择提交并审查；`uv add dotbot` 不会自动安装这些插件。

## 执行顺序和策略

1. 引导：准备 Git、uv、平台包管理器；检查网络、平台、权限。
2. 安装软件：运行独立 packages YAML，失败时停止统一入口。
3. 应用配置：运行原有根目录 Dotbot YAML。
4. 验证：确认关键程序可执行、链接指向正确。Rime 的 Git 克隆和重新部署先保持显式手动步骤。

根目录配置同步继续保持轻量。软件安装显式触发，后续统一入口可以默认只同步配置，使用选项才安装软件。
默认策略：补齐缺失项；升级、卸载和后台服务另作显式操作。接入前必须检查插件的实际行为是否符合策略，不能只看指令名。
软件清单不固定版本就不意味着能精确重建历史版本；首阶段目标是恢复常用工具集合。

## 实施顺序与验证

1. 从 Windows 的 git、neovim、ripgrep、lazygit 开始，确认哪些是你每台机器都需要的软件。
2. 审查 Scoop 插件源码，测试当前 Python / Dotbot / Scoop 版本及 PowerShell 调用方式。
3. 先用模拟包管理器验证参数、已安装跳过、错误传播，随后在测试环境实际安装，执行两次检查是否重复操作。
4. 对齐 macOS 清单，确认 ARM/Intel、Brew 路径、cask 名称与应用许可提示。
5. 需要时增加工作机专属清单与 Linux 发行版清单。

不要把 Dotbot 的 `--dry-run` 成功等同于第三方插件已验证：未声明支持预演的插件会被跳过。
插件加载成功、预演支持、重复安装行为和失败退出码都要分别检查。

本次只完成方案梳理，不把安装任务并入日常配置同步，也不从安装笔记自动启用整套软件。
