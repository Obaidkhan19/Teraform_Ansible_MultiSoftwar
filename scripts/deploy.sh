#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
export ANSIBLE_CONFIG="$PWD/ansible/ansible.cfg"
export ANSIBLE_LOCAL_TEMP="$PWD/.local/ansible-tmp"
export LAB_GENERATED="$PWD/.local/generated"
mkdir -p .local
chmod 0700 .local
exec 9>.local/deploy.lock
flock -n 9
terraform -chdir=terraform/active output -json hospitals > .local/live-hospitals.next
mv .local/live-hospitals.next .local/live-hospitals.json
diff -u <(jq -S '[to_entries[] | select(.value.status == "active")] | from_entries' hospitals.json)     <(jq -S 'map_values(del(.gateway, .bridge, .serial))' .local/live-hospitals.json)
python3 scripts/render.py .local/live-hospitals.json "$LAB_GENERATED"
if jq -e 'length > 0' .local/live-hospitals.json >/dev/null; then
    scripts/certificates.sh
    dotnet publish application/src -c Release -o .local/publish
    for playbook in bootstrap security provision deploy verify; do
        ansible-playbook -i "$LAB_GENERATED/inventory.json" "ansible/playbooks/$playbook.yml"
    done
fi
python3 scripts/render.py .local/live-hospitals.json "$LAB_GENERATED" --publish-monitoring
if [[ ! -s .local/grafana-password ]]; then
    openssl rand -hex 24 > .local/grafana-password
fi
chmod 0444 .local/grafana-password
docker compose -f monitoring/compose.yml up -d
