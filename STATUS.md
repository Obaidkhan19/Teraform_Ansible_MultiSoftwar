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
