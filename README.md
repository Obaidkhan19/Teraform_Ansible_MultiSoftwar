# Multi-Hospital Infrastructure Automation Platform

The lab provisions independent synthetic hospital environments on an Ubuntu laptop. Terraform owns libvirt infrastructure. Cloud-init bootstraps SSH and static networking. Ansible converges each guest from the same roles. ASP.NET Core serves a synthetic dashboard from SQLite through NGINX, and Prometheus and Grafana observe the fleet from the laptop.

```mermaid
flowchart TB
  Laptop["Ubuntu laptop · Terraform, Ansible, .NET SDK"]
  Observe["Laptop loopback · Prometheus and Grafana"]
  Gate["Host nftables · routed tenant traffic denied"]
  subgraph H1["10.80.1.0/24 · mhlab1"]
    VM1["Hospital 1 · NGINX / Kestrel / exporter"]
    D1["Retained SQLite disk"]
    VM1 --- D1
  end
  subgraph H2["10.80.2.0/24 · mhlab2"]
    VM2["Hospital 2 · NGINX / Kestrel / exporter"]
    D2["Retained SQLite disk"]
    VM2 --- D2
  end
  Laptop -->|SSH and HTTPS| VM1
  Laptop -->|SSH and HTTPS| VM2
  Observe -->|TCP 9100| VM1
  Observe -->|TCP 9100| VM2
  VM1 -. outbound via gateway .-> Gate
  VM2 -. outbound via gateway .-> Gate
```

- [Clean-checkout deployment, onboarding and retirement](docs/deployment.md)
- [Live verification and troubleshooting](docs/verification.md)
- [Technical walkthrough and exercises](docs/learning.md)
- [Backup, restore and state recovery](docs/recovery.md)
- [Current checkpoint and evidence](STATUS.md)

`hospitals.json` is the input for both Terraform roots. Terraform outputs the active set with derived bridge names, gateways and disk serials. The renderer uses that output to generate Ansible inventory, hosts entries, Prometheus targets and Grafana dashboards. Terraform provider v0.9.9 is pinned in both roots. The guests use Ubuntu 24.04 and the application targets .NET 10 LTS. [Libvirt release](https://github.com/dmacvicar/terraform-provider-libvirt/releases/tag/v0.9.9) · [.NET support policy](https://dotnet.microsoft.com/en-us/platform/support/policy/dotnet-core) · [Ubuntu package guidance](https://learn.microsoft.com/en-us/dotnet/core/install/linux-ubuntu-install)

## Run the lab

Start with the [clean-checkout runbook](docs/deployment.md). On a deployed laptop, the active sites are [Hospital 1](https://hospital1.lab.test) and [Hospital 2](https://hospital2.lab.test). Import the project CA into your browser's trust store or pass it to curl as shown in the runbook. Monitoring is available at [Prometheus](http://127.0.0.1:19090) and [Grafana](http://127.0.0.1:13000).

NGINX terminates TLS and caches the public, versioned About endpoint. The dashboard reads synthetic department figures from SQLite on a dedicated ext4 mount and sends the no-store cache directive. The application listens on the guest loopback interface. The laptop reaches each guest over its private IPv4 bridge, while project forwarding rules deny traffic between hospital networks.

The storage stack owns the pool, base image and retained data volumes. The active stack owns virtual networks, guests, OS overlays and cloud-init media. Register an active hospital by adding a catalog entry, then review the storage and active plans. Retire a site by keeping its catalog entry with status retired. Before reactivating or replacing a site, review the plan and back up SQLite. See [storage and recovery](docs/recovery.md).

## Dashboard evidence

![Grafana fleet overview with live Hospital 1 and Hospital 2 targets](docs/screenshots/fleet.png)

![Grafana Hospital 2 dashboard with live system and SQLite metrics](docs/screenshots/hospital-2.png)

![Grafana showing a failed Hospital 2 exporter while the site remains enrolled](docs/screenshots/exporter-failure.png)

## Testing and limits

GitHub Actions runs Terraform formatting and validation, TFLint, Trivy config checks, Ansible checks, dashboard generation tests, and .NET unit tests. Follow the [live acceptance guide](docs/verification.md) for network isolation, cache behavior, exporter failure, and filesystem persistence. [STATUS.md](STATUS.md) records the current lab evidence.

This is a laptop lab for synthetic data. The project uses local Terraform state, one shared host, a private CA, and local monitoring volumes. The firewall transaction is managed separately from the VMs and must be loaded before starting them after a host reboot. A production deployment would need independent failure domains, managed access, reliable backup retention and monitored recovery.
