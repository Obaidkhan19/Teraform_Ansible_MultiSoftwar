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

-  

## Run the lab

Start with the [clean-checkout runbook](docs/deployment.md). On a deployed laptop, the active sites are [Hospital 1](https://hospital1.lab.test) and [Hospital 2](https://hospital2.lab.test). Import the project CA into your browser's trust store or pass it to curl as shown in the runbook. Monitoring is available at [Prometheus](http://127.0.0.1:19090) and [Grafana](http://127.0.0.1:13000).

NGINX terminates TLS and caches the public, versioned About endpoint. The dashboard reads synthetic department figures from SQLite on a dedicated ext4 mount and sends the no-store cache directive. The application listens on the guest loopback interface. The laptop reaches each guest over its private IPv4 bridge, while project forwarding rules deny traffic between hospital networks.

The storage stack owns the pool, base image and retained data volumes. The active stack owns virtual networks, guests, OS overlays and cloud-init media. Register an active hospital by adding a catalog entry, then review the storage and active plans. Retire a site by keeping its catalog entry with status retired. Before reactivating or replacing a site, review the plan and back up SQLite. See [storage and recovery](docs/recovery.md).

## Dashboard evidence

![Grafana fleet overview with live Hospital 1 and Hospital 2 targets](docs/screenshots/fleet.png)

![Grafana Hospital 2 dashboard with live system and SQLite metrics](docs/screenshots/hospital-2.png)

![Grafana showing a failed Hospital 2 exporter while the site remains enrolled](docs/screenshots/exporter-failure.png)
