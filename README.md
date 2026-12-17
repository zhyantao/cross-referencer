# Cross Referencer

安装 Git、Docker 和 Docker Compose。Apple Silicon 需启用 amd64 模拟。以下命令在仓库根目录执行。

## 首次部署

```bash
git clone https://github.com/zhyantao/cross-referencer.git
cd cross-referencer
mkdir -p ~/opengrok/src ~/opengrok/data ~/opengrok/etc ~/opengrok/log ~/jenkins_home
```

安装 Python 3 和 [Android Repo](https://gerrit.googlesource.com/git-repo/#install)，按需修改 [manifest/example.xml](manifest/example.xml) 中的仓库和分支后执行 `python3 scripts/get-code.py` 同步源码。

```bash
docker compose up -d --wait --wait-timeout 180
docker compose logs -f opengrok
```

- [OpenGrok](http://127.0.0.1:8080/)：看到 `Indexer finished with success` 和 `Waiting for reindex to be triggered` 后即可搜索。索引保存在 `~/opengrok/data/`。
- [Jenkins](http://127.0.0.1:8081/)：首次解锁执行 `docker exec repo-sync cat /var/jenkins_home/secrets/initialAdminPassword`。

## 日常操作

| 操作                     | 命令                                  |
| ------------------------ | ------------------------------------- |
| 同步全部项目并更新索引   | `./scripts/sync-and-index.sh`         |
| 只同步指定项目再更新索引 | `./scripts/sync-and-index.sh busybox` |
| 仅更新索引               | `./scripts/build-index.sh`            |
| 查看状态                 | `docker compose ps`                   |
| 停止服务                 | `docker compose down`                 |
| 启动服务                 | `docker compose up -d --wait`         |

## 定时更新（可选）

执行 `crontab -e`，替换仓库绝对路径，每天 22:30 同步并更新索引：

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
30 22 * * * /path/to/cross-referencer/scripts/sync-and-index.sh >> "$HOME/opengrok/log/cron.log" 2>&1
```
