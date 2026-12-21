#!/usr/bin/env bash
# Publish only the operational, public Studio test feed; never touch managed
# Docusaurus files, registry sources, accepted evidence or Git refs.
set -euo pipefail
umask 077
run_id="${1:-}"
checksum="${2:-}"
[[ "$run_id" =~ ^[0-9]{1,15}$ && "$checksum" =~ ^[0-9a-f]{64}$ ]] || exit 2
[[ "$EUID" -ne 0 ]] || { echo 'Refusing root deployment' >&2; exit 1; }
root=/var/www/vhosts/openmanuscript.org/httpdocs
if [[ "${OMI_SITE_DEPLOY_TEST_MODE:-}" == 1 ]]; then
  root="${OMI_SITE_DEPLOY_TEST_TARGET:?}"
fi
state="$HOME/.omi-website-deploy"
incoming="$state/incoming"
mkdir -p "$incoming"
chmod 700 "$state" "$incoming"
# Same lock used by full website publish and rollback.
exec 9>"$state/deploy.lock"
flock -x 9
[[ -d "$root" && ! -L "$root" && -d "$root/evidence" && ! -L "$root/evidence" && -w "$root/evidence" ]] || exit 1
relative=evidence/studio-ci-status.json
destination="$root/$relative"
[[ ! -L "$destination" && ( ! -e "$destination" || -f "$destination" ) ]] || exit 1
if [[ -f "$state/managed-files.txt" ]] && grep -Fxq "$relative" "$state/managed-files.txt"; then
  echo 'Refusing to overwrite a Docusaurus-managed file' >&2; exit 1
fi
last="$state/studio-ci-last-run"
if [[ -f "$last" ]]; then
  previous="$(cat "$last")"
  [[ "$previous" =~ ^[0-9]{1,15}$ ]] || exit 1
  if (( 10#$previous > 10#$run_id )); then echo 'Newer feed already published'; exit 0; fi
fi
source="$incoming/studio-ci-$run_id.json"
[[ -s "$source" && ! -L "$source" && "$(stat -c %s "$source")" -le 1048576 ]] || exit 1
[[ "$(sha256sum "$source" | cut -d' ' -f1)" == "$checksum" ]] || { echo 'Feed SHA-256 mismatch' >&2; exit 1; }
tmp="$(mktemp "$root/evidence/.studio-ci-status.XXXXXX")"
backup="$(mktemp "$state/.studio-ci-backup.XXXXXX")"
had_previous=0
published=0
cleanup() {
  result=$?
  trap - EXIT
  if [[ "$result" -ne 0 && "$published" == 1 ]]; then
    if [[ "$had_previous" == 1 ]]; then chmod 644 "$backup"; mv -fT "$backup" "$destination"; else rm -f "$destination"; fi
  fi
  rm -f "$tmp" "$backup"
  exit "$result"
}
trap cleanup EXIT
if [[ -f "$destination" ]]; then cp "$destination" "$backup"; had_previous=1; fi
install -m 644 "$source" "$tmp"
mv -fT "$tmp" "$destination"
published=1
if [[ "${OMI_SITE_DEPLOY_TEST_MODE:-}" == 1 ]]; then
  [[ "${OMI_SITE_DEPLOY_TEST_FAIL:-0}" != 1 ]] || exit 1
else
  # Verify the exact bytes publicly, avoiding a stale CDN response.
  actual="$(curl -fsSL --max-time 30 --retry 2 "https://openmanuscript.org/$relative?run=$run_id" | sha256sum | cut -d' ' -f1)"
  [[ "$actual" == "$checksum" ]] || { echo 'Public feed verification failed' >&2; exit 1; }
fi
printf '%s\n' "$run_id" > "$last"
rm -f "$source"
echo "Studio technical feed published: $run_id"
