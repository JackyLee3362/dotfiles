# Dotbot → chezmoi 迁移计划

状态：计划，尚未执行迁移。适用本仓库的 Windows、macOS 和 Linux 配置。

当前配置已统一放在 `src/`。下文的 `chezmoi/` 是未来迁移的建议布局，本次目录整理没有启用 chezmoi。

## 目标与边界

- 继续使用现有 Git 仓库和提交历史。
- 默认部署真实配置文件，减少 Windows 符号链接权限要求。
- 通用内容复用，平台差异通过条件和模板表达；工作机差异通过本地数据表达。
- 每迁移一组文件，就从 Dotbot 中移除对应映射，避免两个工具重复管理。
- 第一阶段保留 Dotbot 和 uv；不同时引入软件安装自动化。
- Rime 只管理个人补丁和短语，不接管整个用户目录、词库、build、sync 或用户词典。

## 1. 安装与日常使用

Windows（已安装 Scoop）：

```powershell
scoop install chezmoi
chezmoi --version
```

macOS（已安装 Homebrew）：

```bash
brew install chezmoi
chezmoi --version
```

配置迁移完成后的典型操作如下；不要在当前尚未建立 chezmoi 源布局的仓库上直接执行全量 apply。

```bash
# 编辑配置源；目标路径按当前平台调整
chezmoi edit ~/.ideavimrc

# 查看差异和预演，再应用单个文件
chezmoi diff ~/.ideavimrc
chezmoi apply --dry-run --verbose ~/.ideavimrc
chezmoi apply ~/.ideavimrc

# 查看配置源与实际文件之间的差异
chezmoi status

# 如果直接修改了目标文件，将其重新收回配置源
# 模板文件要人工合并，避免用单机渲染结果覆盖通用模板
chezmoi add ~/.ideavimrc

# 查看实际源目录，在其中正常使用 Git 提交和推送
chezmoi source-path
```

Git 的提交/推送与 chezmoi 的 apply 是两件事。apply 不会自动把修改上传 GitHub。
可以通过 `chezmoi cd` 进入源工作副本后使用 Git；先审查差异再选择要提交的文件。

其他机器上，先拉取和检查，再应用：

```bash
chezmoi git pull -- --ff-only
chezmoi diff
chezmoi apply --dry-run --verbose
chezmoi apply
```

熟悉后可用 `chezmoi update` 合并拉取和应用两个步骤，但它会直接应用，并可能运行配置中的脚本。

## 2. 建议的仓库布局

下面是迁移后的示意，不是本次已经创建的目录：

```text
dotfiles/
  .chezmoiroot                  # 内容为 chezmoi
  chezmoi/
    .chezmoi.toml.tmpl          # 首次初始化时收集本机数据
    .chezmoiignore             # 按平台忽略不适用的目标
    .chezmoitemplates/         # 多个平台复用的内容片段
    dot_ideavimrc
    dot_vimrc
    dot_tmux.conf
    dot_m2/settings.xml
    dot_config/                # Unix 配置路径
    AppData/                   # Windows 默认配置路径，实施时核实
    Library/Rime/              # macOS 的个人 Rime 配置
  docs/
  scripts/
  dotbot.*.conf.yaml            # 过渡期保留，逐项删去已迁移映射
```

`.chezmoiroot` 将受管理的源树限制在 `chezmoi/`，避免将 README、脚本和旧目录部署进用户目录。
名称中的 `dot_` 会变为目标文件名开头的点，`.tmpl` 文件在部署时先渲染。
不要将以上目录树当成 Windows 路径已经适配完成的证明。

## 3. 迁移前准备

1. 整理当前工作区，在单独的迁移分支上实施；保留现有用户修改，不做 reset 或强制覆盖。
2. 建立目标清单：记录每个 Dotbot 映射、目标是否存在、链接类型、实际指向和平台。
3. 为配置文件备份实际内容，并单独记录链接目标；只备份符号链接不足以恢复内容。
4. 对比仓库文件和目标内容，将机器上的有效修改合并回来。
5. 检查 shell 中的工作环境设置、用户名路径和可选 source，决定哪些留作本地数据。
6. 先建立只含试点文件的 chezmoi 源树；确认源目录定位和目标集合后再试用。

旧链接切换为真实文件时，先备份，再移除链接本身，再应用。目录链接尤其不能递归删除其所指向的仓库目录。
不要直接 add 整个用户目录；对现有链接使用 add 前，应检查默认行为是否会把链接本身纳入管理。建议从仓库原文件构造源状态。

## 4. 分批迁移清单

| 批次 | 当前文件 | 处理方式与验收 |
| --- | --- | --- |
| A：试点 | src/home/.ideavimrc | 迁为 dot_ideavimrc；备份并解除旧链接；仅 apply 该文件；验证 IDEA 读取正常 |
| B：通用配置 | src/home/.vimrc、src/home/.tmux.conf、src/home/mvn-settings.xml | 迁到对应目标布局；tmux 只在适用平台部署；验证 Vim、tmux、Maven |
| C：应用配置 | src/home/uv.toml、src/home/lazygit.config.yml、src/nvim/ | 分别映射到平台目录；复用文件内容；验证 uv、lazygit 和 Neovim 启动 |
| D：shell | src/shell/profile.ps1、linux.zshrc、mac.work.zshrc、.p10k.zsh | 先按原内容迁移，再抽取公共片段；在新会话中验证；保留现有终端便于回退 |
| E：Rime | src/rime-custom/ | 部署个人补丁和短语；区分 weasel 与 squirrel；重新部署后验证 F3 菜单和短语 |
| F：其他 | src/karabiner/、src/iterm2/、src/autohotkey/ | 当前没有 Dotbot 映射，先确认哪些是实际配置、示例或归档，再决定是否接管 |

每批都要先移除 Dotbot 的对应映射，再由 chezmoi 接管；其余映射保留。
迁移期间每个文件只维护一份权威内容，避免新旧源各改一份。

## 5. 平台适配决策

### Windows

- 先核实 APPDATA、LOCALAPPDATA、Documents 的实际位置，尤其是 OneDrive 或组织策略重定向。
- 当前 Dotbot 使用固定 Documents 路径，迁移时不要未经核实直接复制该假设。
- 默认布局可使用 AppData/Roaming、AppData/Local；若目录重定向，必须单独设计并验证目标映射，不能只把环境变量写进模板内容。
- PowerShell 5 和 7 的 profile 两个目标可共享同一份内容片段。
- Windows 和 WSL 分别初始化；WSL 视为 Linux 环境。

### macOS / Linux

- 通用 shell 片段复用，平台初始化分开；先清理 Linux 中残留的 /opt/homebrew 和 /Users 路径。
- macOS 工作代理设置移至可选本地文件或本地数据，通过显式变量区分工作机。
- 可选 secret、Cargo 等初始化加存在性判断。
- 使用 .chezmoiignore 阻止 Windows 文件在 Unix 部署，反向也一样。

### Rime

- 保留当前手动 Plum 流程；第一阶段不添加 run_once 等安装脚本。
- Windows 部署到 APPDATA/Rime，macOS 部署到 Library/Rime；Linux 当前没有 Rime 映射，暂不增加。
- 若采用 Git 直接安装雾凇，custom_phrase.txt 是上游跟踪文件，不能假设换成 chezmoi 后 Git 冲突就消失。
- 实施时单独决定：保留该文件并手工协调，或使用其他个人短语文件名并添加方案补丁。
- 不启用清空整个 Rime 目录的管理模式，不纳入 build、用户词典和同步状态。

## 6. 验证与回退

每批验收：

1. `chezmoi diff` 的目标和内容符合预期，dry-run 没有意外文件或脚本。
2. 应用后 `chezmoi status` 没有未解释的差异；应用功能验证通过。
3. 再次 apply 不产生内容变动；引入脚本后还需核实脚本会否重复执行。
4. Windows 和 macOS 各实机验证；未实机验证的 Linux 明确标注为待验证。

回退按文件进行：保留新源供排查，将目标文件移至备份位置，恢复已记录的旧链接或实际内容，再恢复该条 Dotbot 映射。
不要同时运行两个管理器抢占同一目标；Git revert 只回退仓库内容，不会自动恢复用户目录。

## 7. 完成迁移后的收尾

- 三个平台需要的映射都有去向和验收记录后，再删除旧 Dotbot 配置。
- 检查 pyproject.toml 和 uv.lock；若只为 Dotbot 使用 Python，可移除该依赖；仍有 Python 脚本则保留相应工具链。
- 评估提交 Neovim 的 lazy-lock.json，以恢复一致的插件版本。
- README 切换为 chezmoi 安装、初始化、编辑、提交、更新和回退说明。
- 测试从干净环境初始化，而不是只在已配置机器上验证。

迁移后的新机器入口（仓库布局发布到远端后使用）：

```bash
chezmoi init https://github.com/JackyLee3362/dotfiles.git
chezmoi diff
chezmoi apply --dry-run --verbose
chezmoi apply
```

优先实施 A 批试点，验证后继续 B/C；shell 和 Rime 放在后面处理。

## 官方参考

- [安装](https://www.chezmoi.io/install/)
- [日常操作](https://www.chezmoi.io/user-guide/daily-operations/)
- [.chezmoiroot](https://www.chezmoi.io/reference/special-files/chezmoiroot/)
- [add 行为](https://www.chezmoi.io/reference/commands/add/)
- [Windows](https://www.chezmoi.io/user-guide/machines/windows/)
- [机器差异](https://www.chezmoi.io/user-guide/manage-machine-to-machine-differences/)
