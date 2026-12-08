#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
[[ ${1:-} == --approved-restore ]] || {
    echo 'Review the hospital ID and backup before using --approved-restore.' >&2
    exit 2
}
id=${2:?hospital ID required}
backup=$(realpath "${3:?backup file required}")
ip=$(jq -er --arg id "$id" '.[$id].ip' .local/live-hospitals.json)
python3 scripts/check-backup.py "$backup" "$id"
# Stream the backup to a temporary file as the application account.
ssh -o UserKnownHostsFile=.local/hospital-known-hosts -o BatchMode=yes "labadmin@$ip" 'sudo mountpoint -q /srv/hospital-data &&
    sudo systemctl stop hospital &&
    sudo -u hospital bash -c '\''
      set -eu
      temp=$(mktemp /srv/hospital-data/db/.restore.XXXXXX)
      trap "rm -f -- \"$temp\"" EXIT
      cat > "$temp"
      test "$(sqlite3 -readonly "$temp" "PRAGMA integrity_check;")" = ok
      sqlite3 /srv/hospital-data/db/hospital.db ".restore $temp"
      test "$(sqlite3 -readonly /srv/hospital-data/db/hospital.db "PRAGMA integrity_check;")" = ok
    '\'' &&
    sudo systemctl start hospital' < "$backup"
