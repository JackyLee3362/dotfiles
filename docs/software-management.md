# 软件管理

清单位于 `packages/*.conf.yaml`，直接由 Dotbot 插件读取：

```sh
dotbot --plugin src/scoop.py -c packages/windows.conf.yaml --only scoop --exit-on-failure
dotbot --plugin src/brew.py -c packages/macos.conf.yaml --only brew cask tap brewfile --exit-on-failure
```

按平台选一条。Scoop 插件只补齐未安装软件，不提供更新指令。macOS 使用原有 brew/cask/Brewfile 功能；brew/cask 跳过已安装软件，Brewfile 交给 brew bundle 安装和升级。
Dotbot 使用 `uv tool install dotbot` 独立安装，不属于项目依赖。
