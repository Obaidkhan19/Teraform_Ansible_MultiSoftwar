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
