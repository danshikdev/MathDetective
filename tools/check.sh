#!/usr/bin/env bash
# build → export via eXeLearning (docker container exe-poc) → unpack to dist/site
set -e
cd "$(dirname "$0")/../dist"
NAME=${1:-test}
docker cp $NAME.elpx exe-poc:/tmp/$NAME.elpx
docker exec exe-poc sh -c "cd /app && rm -f /tmp/$NAME-out.zip && bun run dist/cli.js export-html5 /tmp/$NAME.elpx /tmp/$NAME-out 2>&1 | grep -E 'SUCCESS|ERROR|rror' | tail -3"
docker cp exe-poc:/tmp/$NAME-out.zip $NAME-site.zip
rm -rf site && mkdir site && unzip -oq $NAME-site.zip -d site
