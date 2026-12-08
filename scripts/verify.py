#!/usr/bin/env python3
"""Check workstation access, guest isolation and live monitoring membership."""
import argparse
import base64
import itertools
import json
import socket
import ssl
import subprocess
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--catalog-addresses", action="store_true",
                    help="check TLS via catalog addresses before installing the laptop hosts block")
args = parser.parse_args()
hospitals = json.loads(Path(".local/live-hospitals.json").read_text())
context = ssl.create_default_context(cafile=".local/pki/ca.crt") if hospitals else None


def read(url, *, tls=None, headers=None):
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=tls))
    with opener.open(Request(url, headers=headers or {}), timeout=5) as response:
        return response.read()


def ssh(ip, *command):
    return subprocess.check_output(
        ["ssh", "-o", "UserKnownHostsFile=.local/hospital-known-hosts", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", f"labadmin@{ip}", *command],
        text=True,
    )


for hospital in hospitals.values():
    ip, name, gateway = hospital["ip"], hospital["hostname"], hospital["gateway"]
    if not args.catalog_addresses and socket.gethostbyname(name) != ip:
        raise SystemExit(f"Host lookup does not match the catalog for {name}")
    ssh(ip, "test -z \"$(ip -6 -o addr show dev lab0)\" && curl -fsS --max-time 20 https://archive.ubuntu.com/ubuntu/dists/noble/InRelease >/dev/null")
    if args.catalog_addresses:
        response = subprocess.check_output([
            "curl", "--noproxy", "*", "--fail", "--silent", "--show-error", "--max-time", "5",
            "--resolve", f"{name}:443:{ip}", "--cacert", ".local/pki/ca.crt", f"https://{name}/healthz",
        ])
    else:
        response = read(f"https://{name}/healthz", tls=context)
    assert response == b"ok"
    assert b"node_boot_time_seconds" in read(f"http://{ip}:9100/metrics")
    route = subprocess.check_output(["ip", "-4", "route", "get", ip], text=True)
    assert f"src {gateway}" in route, route
    print(f"{name}: laptop SSH, HTTPS, exporter, outbound HTTPS and IPv6 policy verified", flush=True)

for left, right in itertools.permutations(hospitals.values(), 2):
    target, name = right["ip"], right["hostname"]
    command = f"""set -eu
ip -4 route get {target}
if ip -6 route show dev lab0 | grep -q .; then exit 1; fi
addresses='{target}'
if getent ahostsv4 {name} >/dev/null; then
    addresses="$addresses {name}"
    getent ahostsv4 {name}
fi
for address in $addresses; do
    for port in 22 443 9100; do
        if timeout 3 bash -c 'exec 3<>/dev/tcp/$1/$2' _ "$address" "$port"; then
            echo "Unexpected cross-hospital access: $address:$port"
            exit 1
        fi
    done
done
"""
    print(ssh(left["ip"], "bash -s <<'CHECK'\n" + command + "\nCHECK"), end="")
    print(f'{left["hostname"]} → {name}: SSH, HTTPS and exporter blocked', flush=True)

password = Path(".local/grafana-password").read_text().strip()
auth = {"Authorization": "Basic " + base64.b64encode(f"admin:{password}".encode()).decode()}
expected = {f"hospital-{hospital_id}" for hospital_id in hospitals} | {"hospital-fleet"}
for attempt in range(10):
    try:
        targets = json.loads(read("http://127.0.0.1:19090/api/v1/targets"))["data"]["activeTargets"]
        dashboards = json.loads(read("http://127.0.0.1:13000/api/search?type=dash-db", headers=auth))
    except URLError:
        if attempt == 9:
            raise
        time.sleep(5)
        continue
    active = {target["labels"]["hospital_id"]: target["health"] for target in targets
              if target["labels"]["job"] == "hospitals"}
    visible = {dashboard["uid"] for dashboard in dashboards if dashboard["uid"].startswith("hospital-")}
    if active == dict.fromkeys(hospitals, "up") and visible == expected:
        print("Prometheus targets and Grafana dashboards match the active catalog.")
        break
    if attempt < 9:
        time.sleep(5)
else:
    raise SystemExit(f"Monitoring membership mismatch: targets={active}, dashboards={visible}")
