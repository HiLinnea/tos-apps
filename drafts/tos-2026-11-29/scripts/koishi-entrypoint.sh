#!/bin/sh
# Koishi bootstrap without the upstream `chown -R root:root /koishi`.
#
# Upstream /entrypoint.sh starts with that chown. In a TOS package the container
# runs as 1000:1000 and the platform already chowns the bind mount to that user,
# so chown(2) to root fails with EPERM and the container restarts forever
# (review evidence: "chown: /koishi: Operation not permitted", restarts=14).
#
# Everything else follows the upstream entrypoint: unpack the boilerplate on
# first start, make the console listen on 0.0.0.0, then run the image CMD.
set -eu

if [ ! -e "/koishi/package.json" ]; then
  unzip -d /koishi /boilerplate.zip
  sed -Ei 's/(([[:space:]]*)maxPort.*)/\1\n\2host: 0.0.0.0/' /koishi/koishi.yml
fi

exec "$@"
