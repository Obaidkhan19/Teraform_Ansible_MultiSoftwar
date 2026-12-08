# Live acceptance and troubleshooting

Record dates, command outputs and affected hospital IDs in STATUS.md. Use synthetic markers and omit private keys, credentials and Terraform state from evidence. Run the deployment verifier after each catalog change.

| Exercise | Diagnosis, action and evidence |
| --- | --- |
| First boot and adding Hospital 2 | Inspect `virsh domblklist mhlab-hospital-1 --details` and `virsh net-dumpxml mhlab-hospital-1`. Confirm two disk devices and a CD-ROM, then inspect `cloud-init status --long`, `ip -br addr` and `ip route` from the guest. Apply the same catalog workflow for Hospital 2. |
| SSH unreachable | Run `ip route get 10.80.1.10`, `ssh -vv labadmin@10.80.1.10`, and inspect host and guest nft counters. Check `journalctl -u ssh` from the console. Resolve routing, host-key trust or key mismatch before rerunning bootstrap. |
| Ansible convergence | Run deploy twice. Review any changed task with `--diff` where no secrets are present. Separate a package index refresh and certificate renewal from unexpected changes. Use `--check` for representative config tasks and inspect read-only probes before expecting full check-mode convergence. |
| Runtime or NGINX 502 | Inspect `systemctl status hospital`, `journalctl -u hospital`, `findmnt /srv/hospital-data` and `curl http://127.0.0.1:5000/healthz` in the guest. Verify runtime installation, mount and permissions, then rerun the affected roles. |
| Restart on failure | After reviewing the interruption, record the main PID, send SIGKILL to that process through `systemctl kill --kill-whom=main --signal=KILL hospital`, and verify a new PID, journal restart entry and successful HTTPS health request. |
| Cache MISS and HIT | On a fresh cache, call `curl -sSI --cacert .local/pki/ca.crt https://hospital1.lab.test/about/v1` twice. Expect MISS then HIT. Verify the hospital access log shows an upstream on MISS and no upstream on HIT. The dashboard should have `Cache-Control: no-store`. Use a new versioned About path and update the exact NGINX location to publish a new page. Check expiry and eviction when a result differs. |
| TLS, redirect and DNS | Inspect `getent ahostsv4 hospital1.lab.test`, `openssl s_client -connect 10.80.1.10:443 -servername hospital1.lab.test -CAfile .local/pki/ca.crt -verify_hostname hospital1.lab.test` and `curl -sSI http://hospital1.lab.test/`. Expect a valid SAN chain and 308 to the fixed hostname. Check the managed hosts block, certificate dates and NGINX effective config with `nginx -T`. |
| Outbound networking | Test `getent ahostsv4 archive.ubuntu.com`, `curl -I https://archive.ubuntu.com/ubuntu/` and `sudo apt-get update` in each guest. Check the guest default route, libvirt NAT and host forwarding chains if resolution or egress fails. Diagnose Docker's forwarding policy before proposing any host change. |
| Tenant isolation | Run the verifier for all ordered pairs. Confirm guest route selection, refusal/timeouts on 22, 443 and 9100, and a rising forwarding drop counter in `sudo nft list table inet mhlab`. Confirm the external guest NIC has no IPv6 addresses or routes. Use the guest console during controlled SSH/HTTPS block exercises and restore the managed role afterward. |
| CPU/RAM change and drift | Capture the normal and refresh-only plans, `virsh dominfo`, and `terraform state show`. Change one catalog field, review any immediate shutdown or replacement, and confirm the new size and storage UUID after convergence. |
| Disk fills, backup and recovery | Inspect `df -h /srv/hospital-data`, `lsblk -f`, and the service journal. Validate an online backup. Follow the outlined resize or recovery procedure. Verify free space, SQLite integrity and the synthetic marker. |
| Monitoring failure | After approval to interrupt monitoring for one guest, stop Node Exporter. The active target should remain present with `up=0`, its fleet row should show Failed, absent metrics should display as missing, and HTTPS should still work. Start the exporter and confirm recovery. |
| Hospital 3 lifecycle | Record live endpoints before and after add, rename/update, retire and reactivate. Check every ordered pair after add and reactivate. Use Prometheus active targets and Grafana search to verify membership and stable UID `hospital-3`. Preserve its SQLite disk and confirm Hospital 1 and 2 health during each change. |
| Clean checkout and screenshots | Run the clean-checkout workflow against a dedicated lab or recover the original state securely. Capture Grafana fleet, individual hospital, and exporter failure views from the verified deployment. |

## Isolated NGINX exercise

With Hospital 2 deployed, run the exercise on its loopback interface. It starts two temporary Python backends on ports 18081 and 18082 and a separate NGINX process on 18080. The script checks both backends receive requests, stops one of its backends and checks that all requests reach the other. It discards its temporary configuration when finished. Both sample backends share one VM and demonstrate proxy failover within a single failure domain.

```bash
ssh -o UserKnownHostsFile=.local/hospital-known-hosts labadmin@10.80.2.10 \
  'python3 - /usr/sbin/nginx' < docs/examples/nginx-failover.py
```

For libvirt 0.9.9, compare live domain XML or `virsh dominfo` with the catalog during a drift investigation. In a saved-state exercise, a refresh-only plan detected Hospital 3's changed runtime domain ID and each overlay's changed allocation, while the domain's memory field retained its saved value. Libvirt itself reported the new 1792 MiB limit. Use an isolated copy of the state for historical comparisons and avoid applying a plan produced from that copy.
