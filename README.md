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
