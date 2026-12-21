#!/usr/bin/env bash
set -euo pipefail

runner=$(realpath "$(dirname "$0")/run.mjs")
studio=$(realpath "$1")
out=$(realpath "$2")
work=$(mktemp -d)
container=""
cleanup() {
  if [[ -n "$container" ]]; then docker rm -fv "$container" >/dev/null; fi
  rm -rf "$work"
}
trap cleanup EXIT
cd "$work"
export NODE_ENV=test
TEST_PASSWORD=$(openssl rand -hex 24)
export TEST_PASSWORD NEXTCLOUD_ADMIN_USER=operator NEXTCLOUD_ADMIN_PASSWORD="$TEST_PASSWORD"
export OC_PASS="$TEST_PASSWORD"

container=$(docker run --detach --publish 127.0.0.1::80 \
  -e NEXTCLOUD_ADMIN_USER -e NEXTCLOUD_ADMIN_PASSWORD -e SQLITE_DATABASE=spec360 \
  -e NEXTCLOUD_TRUSTED_DOMAINS=127.0.0.1 nextcloud:33-apache)
docker inspect --format 'Nextcloud image {{.Image}}' "$container"
wait_ready() {
  for i in {1..120}; do
    TEST_PORT=$(docker port "$container" 80/tcp | cut -d: -f2)
    if curl --silent --fail --max-time 3 "http://127.0.0.1:$TEST_PORT/status.php" > status.json &&
       jq -e '.installed == true and .maintenance == false and .productname == "Nextcloud"' status.json >/dev/null; then
      SERVER_VERSION=$(jq -er .version status.json)
      export TEST_PORT SERVER_VERSION
      return
    fi
    sleep 2
  done
  echo 'Nextcloud was not ready' >&2
  exit 1
}
wait_ready
for user in sender other; do
  docker exec -u www-data -e OC_PASS "$container" php occ user:add --password-from-env "$user"
done
node "$runner" seed nextcloud "$studio"
started=$(docker inspect --format '{{.State.StartedAt}}' "$container")
docker restart "$container" >/dev/null
wait_ready
test "$started" != "$(docker inspect --format '{{.State.StartedAt}}' "$container")"
node "$runner" isolated nextcloud "$studio"
cp provider-report.json "$out"
