# 软件管理

清单位于 `packages/*.conf.yaml`，直接由 Dotbot 插件读取：

```sh
dotbot --plugin src/scoop.py -c packages/windows.conf.yaml --only scoop --exit-on-failure
dotbot --plugin src/brew.py -c packages/macos.conf.yaml --only brew cask tap brewfile --exit-on-failure
```

按平台选一条。更新时改用 `--only shell`，仅更新命令中指定的软件；增删安装列表时同步调整更新命令。
Dotbot 使用 `uv tool install dotbot` 独立安装，不属于项目依赖。
