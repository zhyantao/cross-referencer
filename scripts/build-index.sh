#!/bin/bash
# 手动更新索引。与容器启动时共用 INDEXER_OPT，成功后通知 Web 应用。
set -eu
cd "$(dirname "$0")/.."

# -f 禁止 shell 展开 INDEXER_OPT 中的通配符，由 OpenGrok 解释忽略规则。
docker compose exec -T --user appuser opengrok sh -efc '
    curl -fsS --max-time 10 -o /dev/null http://localhost:8080/
    exec opengrok-indexer -J="$INDEXER_JAVA_OPTS" -a /opengrok/lib/opengrok.jar -- \
        -s /opengrok/src -d /opengrok/data -c /usr/local/bin/ctags \
        -W /opengrok/etc/configuration.xml -H --remote on \
        -U http://localhost:8080/ --token @/opengrok/etc/webapp_api_token \
        $INDEXER_OPT
'
