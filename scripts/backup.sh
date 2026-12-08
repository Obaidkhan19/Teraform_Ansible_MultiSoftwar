#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
id=${1:?hospital ID required}
directory=$(realpath -m "${2:?absolute backup directory required}")
case "$directory/" in "$PWD/"*) echo 'Use a backup directory outside the repository.' >&2; exit 1;; esac
ip=$(jq -er --arg id "$id" '.[$id].ip' .local/live-hospitals.json)
mkdir -p "$directory"
backup=$(mktemp "$directory/hospital-$id-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")
ssh -o UserKnownHostsFile=.local/hospital-known-hosts -o BatchMode=yes "labadmin@$ip" bash -s > "$backup" <<'GUEST'
set -eu
sudo mountpoint -q /srv/hospital-data
file=$(sudo -u hospital mktemp)
trap 'sudo -u hospital rm -f -- "$file"' EXIT
sudo -u hospital sqlite3 -readonly /srv/hospital-data/db/hospital.db ".backup $file"
sudo -u hospital cat "$file"
GUEST
test -s "$backup"
python3 scripts/check-backup.py "$backup" "$id"
printf '%s\n' "$backup"
