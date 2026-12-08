#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
mkdir -p .local
for stack in storage active; do
    terraform -chdir="terraform/$stack" init -input=false
    terraform -chdir="terraform/$stack" plan -no-color -input=false -out="$PWD/.local/$stack.tfplan" |
        tee ".local/$stack-plan.txt"
    terraform -chdir="terraform/$stack" show -json "$PWD/.local/$stack.tfplan" > ".local/$stack-plan.json"
done
jq -e '.planned_values.outputs.hospitals.value' .local/active-plan.json > .local/planned-hospitals.json
{
    printf '%s\n' 'add table inet mhlab' 'delete table inet mhlab' 'table inet mhlab {'
    printf '%s\n' '  set hospital_networks { type ipv4_addr; flags interval;'
    subnets=$(jq -r '[.planned_values.outputs.hospitals.value, (.prior_state.values.outputs.hospitals.value // {})] |
        map(.[] | .subnet) | unique | join(", ")' .local/active-plan.json)
    if [[ -n "$subnets" ]]; then printf '    elements = { %s }\n' "$subnets"; fi
    cat <<'RULES'
  }
  chain forward {
    type filter hook forward priority -150; policy accept;
    iifname "mhlab*" oifname "mhlab*" counter drop
    iifname "mhlab*" ip daddr @hospital_networks counter drop
    iifname "mhlab*" meta nfproto ipv6 counter drop
    oifname "mhlab*" meta nfproto ipv6 counter drop
  }
  chain input {
    type filter hook input priority -150; policy accept;
    iifname "mhlab*" meta nfproto ipv6 counter drop
    iifname "mhlab*" ct state established,related accept
    iifname "mhlab*" udp dport 53 accept
    iifname "mhlab*" tcp dport 53 accept
    iifname "mhlab*" counter drop
  }
}
RULES
} > .local/forwarding.nft
