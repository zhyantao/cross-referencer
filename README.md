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
- **按清单同步**：安装 Python 3 和 [Android Repo](https://gerrit.googlesource.com/git-repo/+/HEAD/docs/install.md)（macOS：`brew install repo gnupg`），在 [manifest/example.xml](manifest/example.xml) 中设置各仓库的 `revision`，然后执行：

```bash
# 更换清单前先备份旧工作区，Repo 可能移除新清单中没有的项目。
python3 scripts/get-code.py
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

OpenGrok 启动并完成首次索引后，运行 `./scripts/sync-and-index.sh` 同步清单中的全部项目并更新索引。同步失败时不更新索引。

| 操作                     | 命令                                      |
| ------------------------ | ----------------------------------------- |
| 只同步指定项目再更新索引 | `./scripts/sync-and-index.sh qemu bd_isg` |
| 只更新索引               | `scripts/build-index.sh`                  |
| 查看服务状态             | `docker compose ps`                       |
| 停止服务                 | `docker compose down`                     |
| 再次启动                 | `docker compose up -d --wait`             |

## 定时更新（可选）

执行 `crontab -e`，将下方路径替换为项目绝对路径，每天 22:30 更新指定项目：

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
30 22 * * * cd /path/to/cross-referencer && ./scripts/sync-and-index.sh qemu >> opengrok/log/cron.log 2>&1
```
