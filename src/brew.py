import os
import shutil
import subprocess
import sys

import dotbot


# 实现插件
class Brew(dotbot.Plugin):
    _brewDirective = "brew"
    _caskDirective = "cask"
    _tapDirective = "tap"
    _brewFileDirective = "brewfile"
    _servicesDirective = "services"

    # 初始化
    def __init__(self, context):
        """保存 Dotbot 上下文，初始化 Homebrew 可执行文件路径。
        context 由 Dotbot 传入；此时不安装或更新软件。
        """
        super().__init__(context)
        self._brew_path = None

    def can_handle(self, directive):
        """判断本插件是否支持 directive 指令，返回 bool。
        包括 brew/cask 安装、tap、Brewfile 和后台服务相关指令。
        """
        return directive in (
            self._tapDirective,
            self._brewDirective,
            self._caskDirective,
            self._brewFileDirective,
            self._servicesDirective,
        )

    def handle(self, directive, data):
        """执行 Dotbot 指令；directive 是指令名，data 是 YAML 中对应的列表。
        按指令添加仓库、安装软件、读取 Brewfile，或启动服务。
        成功或无需操作返回 True，命令失败返回 False；未知指令抛出 ValueError。
        """
        if directive == self._tapDirective:
            self._bootstrap_brew()
            return self._tap(data)
        if directive == self._brewDirective:
            self._bootstrap_brew()
            return self._process_data(f"{self._brew_path} install", data)
        if directive == self._caskDirective:
            if sys.platform.startswith("darwin"):
                self._bootstrap_brew()
                return self._process_data(f"{self._brew_path} install --cask", data)
            else:
                self._log.warning("Cask directive is only supported on macOS, skipping")
                return True
        if directive == self._brewFileDirective:
            self._bootstrap_brew()
            return self._install_bundle(data)
        if directive == self._servicesDirective:
            self._bootstrap_brew()
            return self._start_services(data)
        raise ValueError(f"Brew cannot handle directive {directive}")

    def _tap(self, tap_list):
        """逐个添加 tap_list 中的 Homebrew 仓库。
        命令在 Dotbot 项目根目录运行；全部成功返回 True，首个失败时返回 False。
        """
        cwd = self._context.base_directory()
        for tap in tap_list:
            self._log.info(f"Tapping {tap}")
            cmd = f"{self._brew_path} tap {tap}"
            result = subprocess.call(cmd, shell=True, cwd=cwd)
            if result != 0:
                self._log.warning(f"Failed to tap [{tap}]")
                return False
        return True

    def _process_data(self, install_cmd, data):
        """调用 _install(install_cmd, data) 并记录整批安装结果。
        install_cmd 是安装命令前缀，data 是软件名列表；返回安装结果 bool。
        """
        success = self._install(install_cmd, data)
        if success:
            self._log.info("All packages have been installed")
        else:
            self._log.error("Some packages were not installed")
        return success

    def _install(self, install_cmd, packages_list):
        """根据 packages_list 安装缺失的软件，已安装的包直接跳过。
        install_cmd 决定安装 formula 还是 cask；本方法不升级已有软件。
        全部处理成功返回 True，任一安装失败立即返回 False。
        """
        cwd = self._context.base_directory()
        for package in packages_list:
            if "--cask" in install_cmd:
                check_cmd = f"{self._brew_path} list --cask --versions {package}"
            else:
                check_cmd = f"{self._brew_path} list --versions {package}"
            already_installed = (
                subprocess.call(
                    check_cmd,
                    shell=True,
                    cwd=cwd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                == 0
            )
            if not already_installed:
                self._log.info(f"Installing {package}")
                cmd = f"{install_cmd} {package}"
                result = subprocess.call(cmd, shell=True, cwd=cwd)
                if result != 0:
                    self._log.warning(f"Failed to install [{package}]")
                    return False
        return True

    def _install_bundle(self, brew_files):
        """依次执行 brew_files 中的 Brewfile，路径相对于 Dotbot 项目根目录。
        实际安装或升级行为由 brew bundle 和文件内容决定。
        全部成功返回 True，遇到首个失败返回 False。
        """
        cwd = self._context.base_directory()
        for f in brew_files:
            self._log.info(f"Installing from file {f}")
            cmd = f"{self._brew_path} bundle --verbose --file={f}"
            result = subprocess.call(cmd, shell=True, cwd=cwd)
            if result != 0:
                self._log.warning(f"Failed to install file [{f}]")
                return False
        return True

    def _start_services(self, services_list):
        """逐个启动 services_list 中的软件服务，可能同时设置服务自启动。
        全部成功返回 True，首个启动失败时返回 False；不负责停止服务。
        """
        cwd = self._context.base_directory()
        for service in services_list:
            self._log.info(f"Starting service {service}")
            cmd = f"{self._brew_path} services start {service}"
            result = subprocess.call(cmd, shell=True, cwd=cwd)
            if result != 0:
                self._log.warning(f"Failed to start service [{service}]")
                return False
        self._log.info("All services have been started")
        return True

    def _get_brew_path(self):
        """查找 Homebrew：先查 PATH，再查 macOS 和 Linux 的常见安装位置。
        找到时返回可执行文件路径字符串，否则返回 None；不修改系统。
        """
        locations = [
            "/opt/homebrew/bin/brew",  # Apple Silicon macOS
            "/usr/local/bin/brew",  # Intel macOS
            "/home/linuxbrew/.linuxbrew/bin/brew",  # Linux
        ]

        # Check current PATH first
        system_brew = shutil.which("brew")
        if system_brew:
            return system_brew

        # Check standard installation directories
        for loc in locations:
            if os.path.exists(loc) and os.access(loc, os.X_OK):
                return loc
        return None

    def _bootstrap_brew(self):
        """准备 Homebrew，并将查到的路径保存到 self._brew_path。
        已安装时运行 update-if-needed；未安装时下载并执行官方安装脚本。
        无返回值；安装后仍找不到路径时只记录错误，_brew_path 保持 None。
        """
        self._brew_path = self._get_brew_path()

        if self._brew_path:
            self._log.debug(f"Using Homebrew found at: {self._brew_path}")
            subprocess.call(
                f"{self._brew_path} update-if-needed",
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            self._log.info("Homebrew not found. Installing...")
            link = "https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh"
            # We use /bin/bash explicitly as the installer requires it
            cmd = f'NONINTERACTIVE=1 /bin/bash -c "$(curl -fsSL {link})"'
            subprocess.call(
                cmd,
                shell=True,
                cwd=self._context.base_directory(),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            # Resolve path again after installation
            self._brew_path = self._get_brew_path()

            if self._brew_path:
                self._log.info(f"Homebrew successfully installed at {self._brew_path}")
            else:
                self._log.error("Homebrew installation failed or path not found.")
