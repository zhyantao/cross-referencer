# Cross Referencer

用 Docker Compose 在本机运行 [OpenGrok](http://127.0.0.1:8080/) 和 [Jenkins](http://127.0.0.1:8081/)。源码在宿主机同步，OpenGrok 按一级目录建立项目，支持全文搜索、符号定义和引用跳转。使用搜索网站不需要先解锁 Jenkins。

## 准备环境

需要 Git、Docker 和支持 `up --wait` 的 Docker Compose。两个官方镜像都包含 Java，无需在宿主机安装 JDK。OpenGrok 1.15.1 仅提供 `linux/amd64` 镜像，Apple Silicon 上需使用支持 amd64 模拟的 Docker 环境，例如 OrbStack。确认本机 8080、8081 端口空闲。

```bash
# 已有仓库时跳过克隆，进入项目根目录即可
git clone https://github.com/zhyantao/cross-referencer.git
cd cross-referencer
docker info >/dev/null
docker compose version
mkdir -p opengrok/src opengrok/data opengrok/etc opengrok/log jenkins_home
```

**从旧版升级**：数据目录已从 `~/opengrok`、`~/jenkins_home` 改到仓库根目录下。旧数据不会自动迁移。先停旧服务并备份，按需复制源码和 Jenkins 数据，再重建索引。Linux 上确保容器内的 Jenkins 用户（UID 1000）能写入 `jenkins_home`。不要提交这些目录，其中包含源码和访问凭据。

## 准备源码

以下两种方式任选一种。建议先放入源码，再启动服务。

- **自己的项目**：将每个项目放在单独的子目录，例如 `opengrok/src/my-project/`。不要把包含密钥或其他敏感文件的目录放进去。
- **STM32MP157**：宿主机还需 Python 3、[Android Repo](https://gerrit.googlesource.com/git-repo/+/HEAD/docs/install.md) 和已配置身份的 Git。macOS 可执行 `brew install repo gnupg`。首次运行时，`scripts/get-code.py` 通过 HTTPS 初始化 Gitee 上 `zhyantao/manifest` 的 `cross-referencer` 分支，读取 `STM32MP157_V11.xml`。

```bash
# 有清单中所有仓库的读取权限时，执行完整同步
python3 scripts/get-code.py
```

如果 `Linux-5.4` 要求认证，可先按清单里的项目路径同步其余 7 个仓库。也可以只指定一个项目，例如 `python3 scripts/get-code.py STM32MP157-M4`。

```bash
python3 scripts/get-code.py Flashlayout stm32wrapper4dbg Tfa-v2.2 \
    Busybox_1.30.0 Buildroot_2020.02.x STM32MP157-M4 Uboot-2020.02
```

## 启动和验证

```bash
docker compose up -d --wait --wait-timeout 180
docker compose ps
docker compose logs -f opengrok
```

两个服务显示 `healthy` 表示网页已就绪，**不代表索引已完成**。OpenGrok 每次启动会扫描一次源码。等日志出现 `Indexer finished with success` 和 `Waiting for reindex to be triggered`，再打开 [OpenGrok 首页](http://127.0.0.1:8080/)。同步过 `STM32MP157-M4` 时，可[查找 HAL_GPIO_WritePin 的定义](http://127.0.0.1:8080/search?project=STM32MP157-M4&defs=HAL_GPIO_WritePin)，点击结果应跳到 `stm32mp1xx_hal_gpio.c`。

两个服务只绑定本机地址。首次使用 [Jenkins](http://127.0.0.1:8081/) 时，在本机读取解锁密码并按页面提示创建管理员，不要把密码发到聊天或日志中：

```bash
docker exec repo-sync cat /var/jenkins_home/secrets/initialAdminPassword
```

这条命令直接使用容器名，可在任意目录执行。其他 `docker compose` 命令请在包含 `docker-compose.yml` 的项目根目录执行；若提示 `no configuration file provided: not found`，请先切换到该目录。

## 更新源码和索引

已有服务时，先更新源码，成功后再运行 `scripts/build-index.sh`。它会对整个源码目录做增量索引并通知 Web 应用，无需重启。不要与启动时的索引并发执行。

```bash
# 自有项目先自行更新源码，然后执行
scripts/build-index.sh

# 已有 STM32MP157 清单时，补齐内核并重建索引
python3 scripts/get-code.py Linux-5.4 && scripts/build-index.sh
```

若 Gitee 提示需要用户名或拒绝访问，请先确认 `zhyantao/stm32mp15xc-kernel` 的读取权限及 `stm32mp-ya15xc` 分支，在宿主机通过 Git 凭据管理器配置 HTTPS 认证。脚本默认不交互询问密码。若首次初始化时无法下载 Repo，可按网络条件设置 `REPO_URL`，例如 `https://mirrors.tuna.tsinghua.edu.cn/git/git-repo`。

## 定时更新（可选）

默认不创建 Jenkins 任务或 cron 任务。可在具备上述依赖、仓库权限和 Docker 访问权限的可信 Jenkins 节点执行更新命令，或使用宿主机 `crontab -e`。不要同时配置两种调度。Jenkins 容器默认不挂载宿主机 Docker 套接字或 SSH 密钥。

以下示例每天 22:30 同步并更新索引。替换项目绝对路径，按需在 `get-code.py` 后追加可访问的项目路径，并确认 cron 的 `PATH` 能找到所需命令。

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
30 22 * * * cd /path/to/cross-referencer && (python3 scripts/get-code.py && scripts/build-index.sh) >> opengrok/log/cron.log 2>&1
```

## 停止服务

```bash
docker compose down
```

源码、索引、配置和 Jenkins 数据保留在项目目录中。重新启动时执行 `docker compose up -d --wait`。
