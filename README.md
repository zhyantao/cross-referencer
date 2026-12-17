# Cross Referencer

## 首次使用

安装 Git、Docker 和 Docker Compose，启动 Docker。Apple Silicon 需启用 amd64 模拟。

```bash
git clone https://github.com/zhyantao/cross-referencer.git
cd cross-referencer
mkdir -p opengrok/src opengrok/data opengrok/etc opengrok/log jenkins_home
```

以下命令在项目根目录执行。任选一种方式准备源码：

- **本地项目**：将源码放到 `opengrok/src/项目名/`，每个项目一个目录。
- **STM32MP157**：安装 Python 3 和 [Android Repo](https://gerrit.googlesource.com/git-repo/+/HEAD/docs/install.md)（macOS：`brew install repo gnupg`），按需修改 [项目清单](manifest/STM32MP157_V11.xml)。有全部仓库权限时执行 `python3 scripts/get-code.py`，没有 `Linux-5.4` 权限时执行：

```bash
python3 scripts/get-code.py Flashlayout stm32wrapper4dbg Tfa-v2.2 \
    Busybox_1.30.0 Buildroot_2020.02.x STM32MP157-M4 Uboot-2020.02
```

## 启动和访问

```bash
docker compose up -d --wait --wait-timeout 180
docker compose logs -f opengrok
```

- [OpenGrok](http://127.0.0.1:8080/)：日志出现 `Indexer finished with success` 和 `Waiting for reindex to be triggered` 后即可搜索。
- [Jenkins](http://127.0.0.1:8081/)（可选）：首次登录时，用以下命令获取解锁密码。

```bash
docker exec repo-sync cat /var/jenkins_home/secrets/initialAdminPassword
```

## 日常操作

| 操作                   | 命令                                                                  |
| ---------------------- | --------------------------------------------------------------------- |
| 同步指定项目并更新索引 | `python3 scripts/get-code.py STM32MP157-M4 && scripts/build-index.sh` |
| 本地源码更新后重建索引 | `scripts/build-index.sh`                                              |
| 查看服务状态           | `docker compose ps`                                                   |
| 停止服务               | `docker compose down`                                                 |
| 再次启动               | `docker compose up -d --wait`                                         |

## 定时更新（可选）

执行 `crontab -e`，将下方路径替换为项目绝对路径，每天 22:30 更新指定项目：

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
30 22 * * * cd /path/to/cross-referencer && (python3 scripts/get-code.py STM32MP157-M4 && scripts/build-index.sh) >> opengrok/log/cron.log 2>&1
```
