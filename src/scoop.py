import json
import shutil
import subprocess

import dotbot


class Bucket:
    def __init__(self, name, repo=None):
        """保存 bucket 名称和可选的 Git 仓库地址，不执行添加操作。
        name 是 Scoop 仓库名，repo 为 None 时使用 Scoop 默认仓库来源。
        """
        self.name = name
        self.repo = repo

    def __eq__(self, other):
        """仅按名称判断两个 Bucket 是否相同，返回 bool。
        不比较 repo 地址；同名但不同来源的仓库仍被视为同一个仓库。
        """
        if isinstance(other, Bucket):
            return self.name == other.name
        else:
            return False

    def __hash__(self):
        """按名称生成哈希值，配合 __eq__ 支持集合去重和差集。"""
        return hash(self.name)

    def __str__(self):
        """返回用于日志的仓库描述；指定 repo 时同时显示地址。"""
        if self.repo is not None:
            return f"{self.name} ({self.repo})"
        else:
            return self.name


class App:
    def __init__(self, name):
        """保存 Scoop 软件名；此对象只表示清单条目，不执行安装。"""
        self.name = name

    def __eq__(self, other):
        """按名称判断两个 App 是否相同，返回 bool；其他类型返回 False。"""
        if isinstance(other, App):
            return self.name == other.name
        else:
            return False

    def __hash__(self):
        """按软件名生成哈希值，用于安装清单的集合比较。"""
        return hash(self.name)

    def __str__(self):
        """返回软件名，用于日志输出。"""
        return self.name


def _parse_buckets_config(buckets):
    """将 YAML 的 buckets 列表转换为 Bucket 对象列表。
    条目可以是名称字符串，或包含 name、repo 的字典；None 转换为空列表。
    """
    if buckets is None:
        return []

    parsed_buckets = []
    for bucket in buckets:
        if isinstance(bucket, str):
            parsed_buckets.append(Bucket(bucket))
        else:
            parsed_buckets.append(Bucket(bucket["name"], bucket["repo"]))
    return parsed_buckets


def _parse_apps_config(apps):
    """将 YAML 的 apps 软件名列表转换为 App 对象列表。
    None 转换为空列表；不查询系统中的实际安装状态。
    """
    if apps is None:
        return []

    parsed_apps = []
    for app in apps:
        parsed_apps.append(App(app))
    return parsed_apps


def _diff(desired, installed):
    """返回 desired 中存在、installed 中不存在的条目集合。
    比较依赖 Bucket/App 的名称相等规则，结果顺序不固定。
    """
    return set(desired).difference(set(installed))


def _verify(desired, installed):
    """检查 installed 是否包含全部 desired 条目，返回 bool。
    只检查名称是否存在，不检查软件版本或 bucket 地址是否一致。
    """
    return set(installed).issuperset(set(desired))


class Scoop(dotbot.Plugin):
    _directive = "scoop"

    # Windows can't just find 'scoop' (probably because the actual
    # executable is scoop.CMD) unless you enable shell=True which causes
    # issues on Linux. We resolve the executable to its full path here for
    # later use when we want to call it
    _executable = shutil.which("scoop")

    def _manifest(self):
        """执行 scoop export，读取当前仓库和软件清单。
        成功返回 (Bucket 列表, App 列表)；命令失败或 JSON 解析失败返回 False。
        依赖 JSON 的 buckets/apps 及 Name/Source 字段；字段缺失等错误会向外抛出。
        """
        command = [self._executable, "export"]
        try:
            res = subprocess.run(command, check=True, stdout=subprocess.PIPE)
            manifest = json.loads(res.stdout)
        except subprocess.CalledProcessError:
            self._log.error(
                f'Unable to extract manifest from scoop running command "{command}"'
            )
            return False
        except json.JSONDecodeError:
            self._log.error(
                f'Unable to parse manifest returned from scoop as json after running command "{command}".'
            )
            return False

        buckets = [
            Bucket(bucket["Name"], bucket["Source"]) for bucket in manifest["buckets"]
        ]
        apps = [App(app["Name"]) for app in manifest["apps"]]

        return (buckets, apps)

    def _add_missing_buckets(self, to_add):
        """添加 to_add 中的 Bucket；有 repo 时使用指定来源。
        单个命令失败会记录错误并继续其他仓库；全部命令成功才返回 True。
        """
        self._log.debug(f"Adding buckets [{', '.join(str(b) for b in to_add)}]")

        success = True
        for bucket in to_add:
            if bucket.repo is not None:
                command = [self._executable, "bucket", "add", bucket.name, bucket.repo]
            else:
                command = [self._executable, "bucket", "add", bucket.name]

            try:
                subprocess.run(command, check=True)
            except subprocess.CalledProcessError:
                self._log.error(
                    f"Failed to add bucket {bucket} by running the command {command}"
                )
                success = False

        return success

    def _add_missing_apps(self, to_add):
        """安装 to_add 中的 App，不更新或卸载其他软件。
        单个安装命令失败后继续处理其余软件；返回是否所有命令都成功。
        """
        self._log.debug(f"Adding apps [{', '.join(a.name for a in to_add)}]")

        success = True
        for app in to_add:
            command = [self._executable, "install", app.name]

            try:
                subprocess.run(command, check=True)
            except subprocess.CalledProcessError:
                self._log.error(
                    f"Failed to add app {app} by running the command {command}"
                )
                success = False

        return success

    def can_handle(self, directive):
        """判断 directive 是否为 scoop 安装指令，返回 bool。"""
        return directive == self._directive

    def handle(self, directive, data):
        """执行 scoop 安装指令，data 是 YAML 中的 buckets/apps 字典。
        安装前后读取清单，补齐缺失项并记录复核结果；未知指令抛出 ValueError。
        注意：当前最终返回安装命令状态，复核结果只影响日志，不影响返回值。
        """
        if directive != self._directive:
            raise ValueError("scoop cannot handle directive %s" % directive)

        desired_buckets = _parse_buckets_config(data["buckets"])
        desired_apps = _parse_apps_config(data["apps"])

        if data is None:
            self._log.error(
                "No buckets nor apps configured for the scoop directive to install (have you indented them correctly?)"
            )
            return False

        manifest = self._manifest()
        if not manifest:
            return False
        (installed_buckets, installed_apps) = manifest
        self._log.debug(
            f"Found buckets [{', '.join(str(b) for b in installed_buckets)}] already "
            + f"configured and apps [{', '.join(str(a) for a in installed_apps)}] "
            + "already installed"
        )
        self._log.debug(
            f"Aiming for buckets [{', '.join(set(str(b) for b in desired_buckets))}] "
            + "to be configured and apps "
            + f"[{', '.join(set(str(a) for a in desired_apps))}] to be installed"
        )

        buckets_to_add = _diff(desired_buckets, installed_buckets)
        apps_to_add = _diff(desired_apps, installed_apps)

        add_missing_bucket_success = self._add_missing_buckets(buckets_to_add)
        add_missing_app_success = self._add_missing_apps(apps_to_add)

        if not add_missing_bucket_success or not add_missing_app_success:
            return False

        # Scoop doesn't return useful exit codes (booo) so get a manifest again and see if it
        # actually added the bucket
        new_manifest = self._manifest()
        if not new_manifest:
            return False

        (new_installed_buckets, new_installed_apps) = new_manifest
        self._log.debug(
            "New installed set of buckets "
            + f"[{', '.join(str(b) for b in new_installed_buckets)}] and apps "
            + f"[{', '.join(str(a) for a in new_installed_apps)}]"
        )

        add_missing_bucket_verify = _verify(desired_buckets, new_installed_buckets)
        add_missing_app_verify = _verify(desired_apps, new_installed_apps)

        if add_missing_bucket_verify:
            self._log.info("All buckets have been added")
        else:
            self._log.error("Some buckets were not successfully added")

        if add_missing_app_verify:
            self._log.info("All apps have been added")
        else:
            self._log.error("Some apps were not successfully added")

        return add_missing_bucket_success and add_missing_app_success
