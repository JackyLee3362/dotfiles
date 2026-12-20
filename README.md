# Jacky's Config

## 前置条件

```sh
# 下载
git clone https://github.com/JackyLee3362/dotfiles.git
## 或者
git clone git@github.com:JackyLee3362/dotfiles.git

# 同步子仓
cd dotfiles
git submodule update --init --recursive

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

## 参考资料

- [dotbot: A tool that bootstraps your dotfiles ⚡️](https://github.com/anishathalye/dotbot)
