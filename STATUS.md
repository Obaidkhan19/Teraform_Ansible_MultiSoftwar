# Project status

## Checkpoint 1 — read-only host inspection, 2026-12-08

| Check | Result |
|---|---|
| Host capacity | Ubuntu 26.04.1 LTS, x86_64, Ryzen 7 249 with AMD-V, 16 logical CPUs, 28 GiB usable RAM and about 17 GiB available. Workspace filesystem had 767 GiB free. |
| Virtualization | Host exposes /dev/kvm. Current account belongs to kvm and libvirt. Read-only system connection succeeded with libvirt 12.0.0 and QEMU 10.2.1. |
| Libvirt inventory | Zero defined domains and storage pools. One existing active default network on virbr0, 192.168.122.0/24. Reserve a separate project pool and new bridges. |
| Other workloads | Both host RKE2 units inactive. Docker inventory included seven running kind nodes and unrelated application containers. Leave these workloads and their bridges alone. |
| Network overlap | Compared 10.80.1.0/24, 10.80.2.0/24 and 10.80.3.0/24 with host IPv4 routes, defined libvirt networks and Docker IPAM. No overlap observed. Docker has four IPv4 /16 networks, including one dual-stack bridge. Recheck before provisioning, especially after connecting a VPN. |
| SSH | Effective Hospital 1 client settings use port 22 and prompt on unknown host keys. An Ed25519 public key exists. Guest authentication and host-key verification await provisioning. |
| Workstation tools | Terraform 1.17.2, Ansible Core 2.20.1, .NET SDKs 8.0.134 and 10.0.115, qemu-img and genisoimage installed. |
| Provider documentation | Upstream documents the local system socket and XML-shaped domain, network, pool and volume resources in the rewritten provider. Pin a registry release and verify its installed schema and plan in the Terraform checkpoint. [Provider documentation](https://github.com/dmacvicar/terraform-provider-libvirt#using-the-provider) |

Start with the requested 1 vCPU, 1536 MiB RAM, 12 GiB OS disk and 4 GiB SQLite disk per VM. Two guests require 3 GiB guest RAM plus hypervisor overhead. Disk images also require capacity on the eventual pool filesystem, which must be checked before creation.

### Remaining work

1. Build the hospital catalog and Terraform roots for the shared pool, retained data volumes and active infrastructure. Validate and show the actual first plan before applying.
2. Review project forwarding rules and any host network configuration before changing them. Build the synthetic application, guest configuration, deployment workflow and monitoring.
3. Verify host access, permitted outbound traffic, IPv6 policy and isolation in both directions. Verify repeated deployment, SQLite backup and restore, and data survival across an approved VM replacement.
4. Exercise Hospital 3 onboarding, update, retirement and reactivation. Verify Prometheus targets, Grafana dashboards and unaffected hospitals at each stage. Request approval for destructive operations with the affected resources and consequences.
5. Complete learning exercises, CI, diagrams, screenshots, clean-checkout test and GitHub delivery.

No infrastructure has been provisioned. The host inspection establishes capacity and existing resource ownership. All deployment acceptance checks remain open.

## Checkpoint 2 — implementation and deployment review, 2026-12-08

The catalog, Terraform, guest roles, synthetic application, NGINX, TLS, monitoring and deployment scripts are ready for deployment review. Runbooks and CI are committed with the implementation.

### Saved Terraform plans

| Stack | Add | Change | Destroy | Planned resources |
|---|---:|---:|---:|---|
| Storage | 4 | 0 | 0 | Dedicated `multi-hospital-lab` directory pool, Ubuntu 24.04 amd64 base image, two retained 4 GiB QCOW2 data volumes |
| Active | 10 | 0 | 0 | Two private NAT networks, two KVM guests, two 12 GiB copy-on-write OS disks, two cloud-init seed resources and two seed volumes |

The full previews are in `.local/storage-plan.txt` and `.local/active-plan.txt`. The active plan resolves both retained disks by stable pool and volume names. The storage apply must complete before applying the active plan. The data resources have `prevent_destroy` protection in the storage root and are independent of active guest retirement or replacement. The Noble image URL tracks the current upstream image.

The first command for deployment approval is:

```bash
terraform -chdir=terraform/storage apply "$PWD/.local/storage.tfplan"
```

The proposed firewall transaction is in `.local/forwarding.nft`. It has its own approval step before the active apply. The plan and deployment sequence are documented in [deployment.md](docs/deployment.md).

### Passed locally

- Both Terraform roots initialized, validated and planned with libvirt 0.9.9 on the system connection. Terraform formatting, the local-state example validation and TFLint 0.66.0 passed. Trivy reported zero Terraform findings using its embedded rules.
- Five Ansible playbooks passed syntax checks against generated inventory. Ansible Lint passed.
- .NET 10 release publish, one SQLite persistence/ownership unit test, and a loopback HTTP smoke test passed. The smoke test exercised the synthetic dashboard, SQLite health and public About response headers.
- Both cloud-init user-data files passed schema checks. Netplan generated output for each guest config in a temporary root despite warnings about sandbox access to udev.
- The rendered NGINX site passed `nginx -t` with temporary certificates, ports and paths in an isolated namespace. The host nftables file passed check-only mode in an isolated network namespace. The live host check requires administrator authentication.
- Docker Compose configuration and pinned image availability passed. Promtool checked the scrape configuration and 31 unique dashboard expressions. The local renderer test passed Hospital 3 add, update, retirement and reactivation, including stable UIDs and cleanup of generated files.
- Shell syntax and Python compilation passed.

### Pending live verification

- First apply, boot and device checks, SSH key enrollment, guest playbook convergence and repeat-run idempotency.
- Host access to SSH, HTTPS and the exporter. Trusted TLS, HTTP redirect, cache MISS/HIT and restart-on-failure. Verify outbound updates and actual host forwarding, then exercise every ordered cross-hospital pair and the IPv6 policy.
- Verify SQLite backup/restore and durable data across an approved VM/OS replacement with the same filesystem UUID and synthetic marker.
- Verify the live Prometheus targets and Grafana dashboards as Hospital 3 is added, updated, retired and reactivated. Test exporter failure and capture screenshots.
- Run the live clean-checkout exercise. Publish the repository and verify hosted CI after the deployment review.

Terraform apply, host firewall changes and destructive infrastructure actions are awaiting approval.

## Checkpoint 3 — retained storage applied and active plan refreshed, 2026-12-08

The approved saved storage plan applied successfully with 4 additions, 0 changes and 0 deletions. The refreshed storage plan is a no-op. The original reviewed storage plan is retained at `.local/storage-applied-plan.txt`.

Read-only libvirt inspection confirmed that the dedicated `multi-hospital-lab` pool is running and persistent. The pool contains the Ubuntu base image `noble-amd64.qcow2` at 3.50 GiB virtual capacity and the two thin-provisioned 4 GiB volumes `hospital-1-data.qcow2` and `hospital-2-data.qcow2`. The libvirt XML confirms QCOW2 format and the paths match Terraform storage outputs. SQLite initialization and VM boot remain live checks.

The refreshed `.local/active-plan.txt` shows **10 additions, 0 changes and 0 deletions**. Each hospital gets one network, one 1 vCPU / 1536 MiB VM, one 12 GiB copy-on-write OS disk, one cloud-init seed resource and one CD-ROM seed volume. The plan JSON was checked against the live storage outputs. The two OS overlays reference the verified base path and each VM attaches its own existing retained disk. Libvirt still lists zero VMs and only the existing default network.

### Isolation before startup

1. After firewall approval, check the proposed `.local/forwarding.nft` with `sudo nft -c -f .local/forwarding.nft` on the laptop, then load it with `sudo nft -f .local/forwarding.nft`. Verify `inet mhlab` with `sudo nft list table inet mhlab` before applying the active plan. The file passed an isolated namespace check.
2. The project forward chain drops bridge-to-bridge traffic in either direction and drops traffic from a project bridge to either hospital subnet, `10.80.1.0/24` and `10.80.2.0/24`. It also drops forwarded IPv6 entering or leaving a project bridge. Laptop-originated management and scraping use each bridge gateway.
3. After the VMs boot, Ansible loads the guest firewall before starting NGINX, Kestrel or Node Exporter. The guest permits SSH, HTTP, HTTPS and exporter connections from its laptop gateway IP. Cloud-init and guest policy disable external IPv6 paths. Verify packet drops and service reachability in both directions after deployment.

Paused for separate host firewall and active-plan approval. The live checks from checkpoint 2 are pending.

## Checkpoint 4 — live deployment and lifecycle review, 2026-12-08

### Firewalls, Terraform and deployment recovery

- Confirmed the reviewed saved active plan matched the exact 10 create actions and that no interface used the lab prefix before loading the reviewed `inet mhlab` transaction. Confirmed no table already occupied that name. Compared the other table names before and after the load. A private network-namespace test verified the rollback `nft delete table inet mhlab` preserves an unrelated control table. Remove the table only when the lab guests are stopped or an equivalent policy protects them.
- Libvirt 0.9.9 reported inconsistent post-apply values for the ISO format, the IPv6 flag and serial PTY paths. Used native ISO format, left the IPv6 attribute unset with IPv4-only network XML, and ignored only the automatically assigned console source. Verified both seed images byte-for-byte, the actual network XML and both domains before clearing the failed apply markers. Recovery plans created the remaining networks and VMs without deleting any resource.
- On this host the first guest boots stalled before cloud-init. Enabled ACPI and APIC in place on both new VMs. The in-place plan changed two domains with zero additions and zero deletions. Both guests booted afterward and the live Terraform plan converged to a no-op. Both SSH keys matched their own VM console output and were pinned in the lab-only known-hosts file.
- The workstation Docker credential helper required interactive unlocking. Started monitoring with an anonymous lab-only Docker config for the pinned public images. The renderer now makes the mounted output directories traversable inside the non-root containers while keeping the parent `.local` directory private.

### Live checks against Hospitals 1 and 2

- Laptop SSH, TLS certificate validation, HTTP redirect and HTTPS application health passed for both guests. HTTPS checks used the catalog hostname-to-address mapping. The optional workstation hosts block is still pending. Node Exporter was readable from the correct bridge source. Both guests fetched Ubuntu's signed release metadata over outbound HTTPS.
- Cross-tenant connections to TCP 22, 443 and 9100 failed in both directions. The live host forwarding rule showed 18 dropped packets from the ordered-pair tests. Guest external interfaces had no IPv6 addresses or routes.
- NGINX About returned MISS then HIT on both guests. Cookie requests bypassed cache and the dashboard returned `Cache-Control: no-store`.
- All five Ansible playbooks repeated with zero changes, zero failures and zero unreachable hosts for both hospitals. Both live SQLite files passed the Ansible integrity check.
- Took live SQLite backups and restored each into its own separate, newly created file under `~/.local/share/multi-hospital-lab/backups`. Both restores passed integrity and hospital-ID checks. Hospital 1's synthetic persistence marker survived. Its data filesystem UUID was recorded privately for the replacement test.
- Prometheus reported both targets up. Grafana exposed `hospital-fleet`, `hospital-1` and `hospital-2` and reported the Prometheus datasource healthy.

### Hospital 3 onboarding and approval previews

- The catalog preview showed exactly one storage addition and five active additions, all for Hospital 3. The host policy gained only `10.80.3.0/24` in the hospital-specific set. Both apply operations succeeded with zero changes or deletions. Ansible targets Hospital 3 for this deployment.
- Hospital 1 replacement preview `.local/hospital-1-replacement-plan.txt` shows **2 additions, 0 changes, 2 deletions** for replacing its disposable OS disk and the VM that depends on it. Its retained SQLite disk, network and seed remain attached or available for the replacement. Expect an interruption to Hospital 1 while it is rebuilt and redeployed.
- Hospital 3 retirement preview `.local/hospital-3-retirement-plan.txt` shows **0 additions, 0 changes, 5 deletions** for its VM, private network, OS disk, cloud-init seed resource and seed ISO volume. The storage preview is a no-op and retains the Hospital 3 SQLite volume. The retirement workflow will then reconcile monitoring and remove the retired subnet from the lab firewall set.
- Both previews are based on the same active-state revision. After one is applied, regenerate and compare the other preview before applying it. Neither destructive test has been applied.

Hospital 3 completed all guest roles and the storage checks, and all five repeat playbooks reported zero changes and zero failures. Its TLS and cache checks passed. Its live SQLite backup also restored to a new file and passed integrity and hospital-ID checks. The three-hospital verifier checked all six ordered pairs. Cross-tenant TCP 22, 443 and 9100 remained blocked, while laptop access and outbound HTTPS passed on all three guests. Prometheus reported all three targets up. Grafana served the updated fleet dashboard and Hospital 3's individual dashboard, and its datasource returned live SQLite capacity metrics for all three hospitals. Both monitoring web ports were bound to laptop loopback. The post-onboarding Terraform plan reported no changes.

At the checkpoint, the three VMs had 4.5 GiB RAM allocated in total. The laptop reported approximately 13 GiB available. Prometheus and Grafana used approximately 28 MiB and 114 MiB of memory at the sampling time.

## Completion run — 2026-12-08

- Applied the reviewed Hospital 1 plan. Terraform replaced only its VM and OS volume, with 2 additions and 2 deletions. The replacement key was verified against its VM console and re-pinned in the project SSH trust file. Ansible recognized the existing ext4 filesystem. The original filesystem UUID and synthetic SQLite marker matched after the replacement, and HTTPS health returned successfully.
- Hospital 2 passed a controlled Kestrel process failure test. Systemd started a new process and HTTPS recovered. In a separate loopback exercise on Hospital 2, NGINX alternated between two temporary backends and routed every test request to the surviving backend after one stopped.
- Verified backup restore onto a fresh ext4 disk image using the Hospital 3 backup. Expanded the disposable image from 32 MiB to 64 MiB with a separate filesystem resize and verified that SQLite integrity and the synthetic marker survived. The live retained volumes kept their original sizes.
- Hospital 3's first retirement matched the five approved removals after refreshing the plan. The SQLite volume remained in the storage pool. Prometheus and Grafana returned to Hospitals 1 and 2, and both active HTTPS endpoints passed. Reactivation recreated only those five resources with a storage no-op. The original Hospital 3 filesystem UUID and marker matched on the reactivated VM.
- Stopped Hospital 2's exporter and observed Prometheus report a failed scrape while its HTTPS endpoint remained healthy. Grafana retained the Hospital 2 row and marked the scrape as failed and unavailable readings as missing. Restarted the exporter and verified recovery. Captured the fleet, detail and scrape-failure screenshots from live Grafana.
- Imported Hospital 2 by libvirt UUID in separate exercise state and verified a refresh-only plan. A disposable Terraform resource move planned zero additions or deletions. A restored copy of the example state retained its output. The live state remained authoritative.
- Locally ran CI-equivalent checks. Terraform format, validation, TFLint and Trivy config passed. Ansible syntax and lint, dashboard lifecycle rendering, shell and Python syntax, Compose validation, and .NET release build and unit test passed.
- Hospital 3 reappeared healthy in Prometheus and Grafana after reactivation. A catalog update increased its RAM from 1536 to 1792 MiB in place and changed its display name. Libvirt confirmed the new memory. Its renamed page, scrape label, individual dashboard with the same UID, and fleet row reconciled. The saved-state refresh detected a changed runtime domain ID and disk allocation, while provider v0.9.9 preserved the saved memory field. The runbook documents the independent libvirt check.
- The final retirement again matched the five approved resources. The catalog leaves Hospital 3 retired at its original sizing and label for future reuse. All three 4 GiB SQLite data disks remain in the protected storage pool.
- Final live verification confirmed both active sites and exporters were healthy, both ordered cross-tenant paths remained blocked, and Hospital 3 was absent from Prometheus active targets and Grafana dashboards. Historical Prometheus samples may remain until retention expiry.
- A fresh local clone initialized both roots, built and tested the .NET application, produced no-op plans against restored copies of the lab states, rendered identical monitoring artifacts, and ran all five Ansible playbooks against the active sites with zero changes. This exercised a clean checkout against restored state. A fresh provision on another host was outside this rehearsal.
- The project repository has no GitHub remote configured. No push or hosted Actions run was possible. The local CI-equivalent checks are recorded above.
- The approved hosts-file update and removal of the unused Hospital 3 entry from the lab firewall set are blocked on Ubuntu administrator authentication. The active desktop session reported `LockedHint=yes` with the authentication prompt still pending. Both hospital HTTPS URLs passed hostname and lab CA validation using the explicit catalog address mapping. Default laptop name resolution remains unverified until the managed hosts block is installed.
