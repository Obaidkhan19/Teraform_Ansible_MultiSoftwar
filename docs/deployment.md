# Deployment from a clean checkout

Use a local Ubuntu workstation with KVM/libvirt system access, Terraform 1.17, Python 3, jq, OpenSSL, Ansible Core 2.20, .NET 10 SDK and Docker Compose v2. Install the pinned Ansible collection with `ansible-galaxy collection install -r ansible/requirements.yml`. Confirm available pool space and that your SSH public key exists. Override the public key path with `TF_VAR_ssh_public_key_path` if needed. Run from the repository root. CI performs static checks only.

## Preview and approve

1. Inspect `virsh -r -c qemu:///system {net-list,pool-list,list}` individually with `--all`, inspect `ip -4 route show table all` and Docker IPAM, and compare the desired `10.80.x.0/24` networks. A VPN can add conflicting routes. Check that project names are unclaimed or belong to this Terraform state.
2. Run `scripts/plan.sh`. Read the full `.local/storage-plan.txt` and `.local/active-plan.txt`. Review deletes and replacements by address in the saved plan. `.local/forwarding.nft` includes previously active and desired networks during the change. Plan binaries and JSON are local artifacts.
3. **First deployment action, after approval**. Run `terraform -chdir=terraform/storage apply "$PWD/.local/storage.tfplan"`. This creates the pool, Noble base image and retained disk for every catalog entry. The active root can plan ahead using stable volume names. Apply requires that the named libvirt volumes exist. Inspect `terraform -chdir=terraform/storage output -json storage` and `virsh -r -c qemu:///system vol-list multi-hospital-lab` before proceeding. The upstream Noble image URL tracks the current build. Record the image build and verify Canonical's signed checksums if archiving a reproducible image. [Canonical Noble images](https://cloud-images.ubuntu.com/noble/current/)
4. **Separate firewall approval**. Review `.local/forwarding.nft`. With administrator privileges, validate it using `sudo nft -c -f .local/forwarding.nft` and apply using `sudo nft -f .local/forwarding.nft`. The transaction replaces only `inet mhlab`. Confirm with `sudo nft list table inet mhlab`. The project VMs have autostart disabled. Reload this policy before manually starting them following a host reboot. Libvirt NAT also creates host rules when the active stack creates networks. Docker and the existing host firewall can have later forwarding chains, so inspect the actual path during verification.
5. Apply `terraform -chdir=terraform/active apply "$PWD/.local/active.tfplan"` only after the previous checks and approval for any listed removal or replacement. The 12 GiB copy-on-write OS disks and CD-ROM seed volumes are disposable. Preserve the separate storage state through upgrades and retirement.
6. Verify each SSH host key through the VM console and enroll it by connecting on its catalog IP with `ssh -o UserKnownHostsFile=.local/hospital-known-hosts labadmin@10.80.1.10`. Run from the repository root and repeat for each guest. Cloud-init logs SSH host fingerprints on first boot. For a replacement, compare the new fingerprint before updating the relevant known-hosts entry. Use `virsh console mhlab-hospital-1` or the VM's console in virt-manager. Press Ctrl+] to exit the serial console.
7. Run `scripts/deploy.sh`. It validates the applied inventory against the catalog, waits for SSH and cloud-init, sets the guest firewall, mounts the retained disk by UUID, builds once and deploys per hospital. It publishes Prometheus file discovery and Grafana provisioning only after guest deployment passes. Run it again to reconcile a partial deployment or confirm idempotency.
8. Generate a hosts preview using `python3 scripts/hosts-preview.py > .local/hosts.proposed`. Review `diff -u /etc/hosts .local/hosts.proposed`, then use an approved administrator edit to replace the project block. Use the CA explicitly with `curl --cacert .local/pki/ca.crt https://hospital1.lab.test/healthz`. For browser trust, review the CA and import its public certificate into your browser's authorities. Keep the CA key private.
9. Open [Grafana](http://127.0.0.1:13000) and [Prometheus](http://127.0.0.1:19090) on the laptop. Grafana's initial `admin` password is in `.local/grafana-password`. The containers share the host network for direct scraping and bind their web interfaces to IPv4 loopback. Run `python3 scripts/verify.py` from the root with SSH enrollment and hosts entries in place. Inspect nftables counters and verify the scrape source against the guest firewall.

For a workstation with a locked Docker credential helper, pull the public monitoring images with a lab-only Docker config. This keeps the workstation Docker configuration in place.
```bash
mkdir -p .local/docker-public
printf '%s\n' '{"auths":{"https://index.docker.io/v1/":{}}}' > .local/docker-public/config.json
DOCKER_CONFIG="$PWD/.local/docker-public" LAB_GENERATED="$PWD/.local/generated" \
  docker compose -f monitoring/compose.yml up -d
```
Run `python3 scripts/verify.py --catalog-addresses` to validate HTTPS against the catalog and local CA before installing the laptop hosts block.

## Hospital lifecycle

Add Hospital 3 as one JSON entry under the key `"3"`. Use `hospital3.lab.test`, `10.80.3.0/24`, `10.80.3.10`, and the same initial sizes. Repeat the workflow. Further changes use the same key. Changes to static networking or hostname can replace the seed and VM. Inspect whether RAM and CPU changes require a guest restart.

To retire Hospital 3, set its status to `retired` and keep its entry. Expect the active plan to remove the VM, OS disk, cloud-init media and network. Expect the storage plan to preserve its volume. Back up first and obtain explicit approval before applying the retirement. Reconcile hosts and rerun the plan after retirement if the firewall still contains the prior subnet, then review and apply the contracted rules. Reactivate by setting its status back to `active` and enrolling the new SSH host key. Prometheus history remains until retention expires. Grafana removes project-provisioned dashboards when the corresponding JSON disappears.

SQLite disk purge is an independent recovery/retention operation. Inventory the volume and validate a backup before reviewing any deliberate removal of its Terraform protection. Grafana and Prometheus named volumes persist when their containers stop. Routine lab shutdown can stop the VMs and monitoring without deleting volumes.

## Repeat from a checkout

Clone the project into a fresh directory, then check out the intended branch and run the preview workflow above. On a new laptop, check the project names and address ranges before creating resources. On the same laptop with a running lab, restore both existing Terraform states and the lab-only SSH trust and CA material from private storage before planning. Preserve the existing generated monitoring bind mount if the monitoring containers are already running. A repeat deployment against the same lab should produce no unexpected infrastructure or Ansible changes.

Required Ubuntu workstation utilities include `virsh`, `jq`, `openssl`, `genisoimage` or `xorriso`, `python3`, `nft` and an SSH client. The Docker and libvirt system sockets must be usable by the operator. Run commands from the repository root. Read both plans even when only one stack needs changes.

When the managed hosts block has been installed, verify normal name resolution and trusted TLS.

```bash
getent ahostsv4 hospital1.lab.test
curl --cacert .local/pki/ca.crt https://hospital1.lab.test/healthz
curl --cacert .local/pki/ca.crt https://hospital2.lab.test/healthz
python3 scripts/verify.py
```
