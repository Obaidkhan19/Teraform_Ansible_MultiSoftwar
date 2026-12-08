# PROJECT: Multi-Hospital Infrastructure Automation Platform
## Terraform + Ansible + KVM/libvirt + ASP.NET Core + SQLite + NGINX + Prometheus + Grafana

## 1. YOUR ROLE

Act as a Senior DevOps Engineer, Terraform Architect, Ansible Engineer and Linux Infrastructure Architect.

Help me build a professional, realistic infrastructure automation project using my Ubuntu laptop, KVM/libvirt, Terraform and Ansible.

This is primarily a learning project.

I want to learn:
- Terraform from beginner to advanced.
- Ansible from beginner to advanced.
- Linux server administration.
- Virtualization.
- Networking.
- Storage.
- Infrastructure security.
- NGINX.
- Application deployment.
- Git and GitHub workflows.
- Infrastructure troubleshooting.

Terraform and Ansible are the two main learning objectives.

Teach every technology independently before integrating it.

Do not turn this into a Kubernetes project.

Do not introduce unnecessary technologies.

## 2. REAL-WORLD BUSINESS SCENARIO

A software company provides hospital management software to different hospitals.

Each hospital has its own server infrastructure.

Each hospital requires:
- Independent application environment.
- Independent database.
- Independent storage.
- Independent network.
- Secure administrative access.
- Application access through its own hostname.

The company centrally manages its hospital infrastructure.

The main problems we want to solve are:

1. Manual server provisioning.
2. Repetitive infrastructure configuration.
3. Inconsistent server installations.
4. Difficult application deployment.
5. Difficult infrastructure updates.
6. Poor network separation.
7. Manual storage management.
8. Difficult application troubleshooting.
9. Inconsistent security configuration.
10. Difficult recovery when infrastructure fails.

Our solution is to automate the complete infrastructure lifecycle using Terraform and Ansible.

## 3. Final architecture

Use the Ubuntu laptop as the KVM/libvirt host, administrator workstation, and monitoring host. Run Terraform, Ansible, and the .NET SDK on the laptop. Run one shared Prometheus instance and one shared Grafana instance on the laptop. Keep their web interfaces local to the administrator.

Start with Hospital 1 and Hospital 2. Each active hospital gets:

- Exactly one Ubuntu Server VM on its own private libvirt network.
- Exactly two virtual hard disks. One holds the OS and application. The other holds that hospital’s SQLite database. Any cloud-init seed media is bootstrap media and must never serve as a data disk.
- Its own NGINX reverse proxy, TLS hostname, ASP.NET Core systemd service, and Node Exporter.
- The same application build, Terraform module, and Ansible roles, with settings derived from its hospital ID.

Only the laptop manages and monitors both sites. There is no shared edge VM or management VM. The two hospitals must be unable to reach each other’s private networks or services.

```mermaid
flowchart TB
  Admin["Ubuntu laptop · Terraform and Ansible"]
  Monitor["Ubuntu laptop · Prometheus and Grafana"]
  H1["Hospital 1 private network · one VM"]
  H2["Hospital 2 private network · one VM"]
  V1["OS disk and SQLite data disk"]
  V2["OS disk and SQLite data disk"]
  Admin -->|SSH and HTTPS| H1
  Admin -->|SSH and HTTPS| H2
  Monitor -->|Scrape Node Exporter| H1
  Monitor -->|Scrape Node Exporter| H2
  H1 --- V1
  H2 --- V2
```

## 4. RESOURCE REQUIREMENTS

My laptop:

- Ubuntu 26.04.
- AMD Ryzen 7.
- 32 GB RAM.
- 1 TB SSD.
- KVM/libvirt already installed.
- Docker installed.
- VS Code.

Start with two VMs:

Hospital 1:
- 1 vCPU.
- Approximately 1.5 GB RAM.
- Approximately 12 GB OS disk.
- Approximately 4 GB database disk.

Hospital 2:
- 1 vCPU.
- Approximately 1.5 GB RAM.
- Approximately 12 GB OS disk.
- Approximately 4 GB database disk.

These are initial estimates.

Inspect my actual environment and adjust resource allocations when needed.

Use thin-provisioned QCOW2 disks where appropriate.

Do not unnecessarily consume my laptop's resources.

## 5. TERRAFORM — INFRASTRUCTURE PROVISIONING

Terraform must be responsible for infrastructure.

Use the current compatible libvirt Terraform provider.

Verify current official provider documentation before writing code.

Use local libvirt connection:

qemu:///system

Terraform should create and manage:

### Virtual machines
- One VM per active hospital, starting with Hospital 1 and Hospital 2.
- CPU.
- RAM.
- VM names.
- Network interfaces.
- OS disks.
- Data disks.
- Cloud-init configuration.

### Networking
- One private virtual network per active hospital.
- Separate CIDR ranges.
- Static IP configuration or DHCP reservations.
- Network interfaces.
- NAT where appropriate.
- Network isolation.

### Storage
- Dedicated project storage pool.
- Ubuntu base image.
- OS volumes.
- Hospital database volumes.
- Volume sizes.
- Disk attachment.
- Separate lifecycles for the VM, OS disk, and persistent database disk.

### Terraform operations
- Create infrastructure.
- Update infrastructure.
- Destroy infrastructure safely.
- Import existing resources.
- Detect infrastructure drift.
- Scale VM resources.
- Add more hospitals.
- Change disk configurations.
- Recover from state problems.

Terraform should not be responsible for installing and maintaining all operating-system packages.

## 6. NETWORKING — MAJOR LEARNING AREA

I specifically want to understand networking.

Do not simply configure networks without teaching the underlying concepts.

Create one separate network per active hospital.

Proposed addressing:

Hospital 1:
10.80.1.0/24

Hospital 2:
10.80.2.0/24

Check conflicts before using these addresses.

Each network should have:
- Its own libvirt bridge.
- Its own subnet.
- Its own gateway.
- Its own VM interface.
- Controlled outbound NAT for package installation and updates.
- Explicit forwarding policy that denies traffic between hospital networks in both directions.

The Ubuntu host must reach each VM over its host-side virtual bridge for SSH, HTTPS, and Prometheus scraping. Bind or restrict Node Exporter so only the laptop can scrape it. Keep Kestrel on guest loopback.

Verify isolation with the actual libvirt and Linux forwarding policy. Separate bridges and NAT alone are insufficient evidence. Use project-scoped controls to block forwarding between all active hospital networks, and use guest firewall rules to allow only the intended management and monitoring sources. The isolation policy must expand and contract with the active hospital list. Verify IPv4 and IPv6 wherever enabled, and prevent any unintended IPv6 path. Preserve the existing requirement for approval before changing the host firewall.

From each hospital VM, test routes to the other hospital and direct service access by IP and hostname where resolvable. Check that SSH, HTTPS, and Node Exporter are unreachable across hospitals while laptop access and permitted outbound updates work. Repeat the checks after adding Hospital 3.

The hospital VMs must not be exposed directly to the public internet.

Use local names:

hospital1.lab.test
hospital2.lab.test

Provide local name resolution on the management laptop through a controlled hosts-file configuration.

Explain the difference between:
- A hosts-file entry.
- Local DNS.
- Public DNS.
- DNS records and resolution.

Include an optional dnsmasq exercise for learning actual DNS server configuration without creating another VM.

### Teach these networking concepts

- IPv4.
- Private and public IPs.
- CIDR.
- Subnetting.
- Subnet masks.
- Network and broadcast addresses.
- Gateways.
- Static IPs.
- DHCP.
- DHCP reservations.
- Virtual NICs.
- Linux bridges.
- KVM networking.
- libvirt networks.
- NAT.
- Routing tables.
- Default routes.
- Static routes.
- Network forwarding.
- Ingress and egress.
- Firewall rules.
- nftables.
- TCP and UDP.
- Ports.
- DNS.
- Hostname resolution.
- Network isolation.
- Packet flow.
- SSH networking.

### Practical exercises

1. Inspect the host routing table.
2. Inspect libvirt bridges.
3. Determine how a VM receives an IP.
4. Test connectivity between the host and each VM.
5. Verify that Hospital 1 cannot reach Hospital 2.
6. Test outbound internet access from each VM.
7. Block SSH and troubleshoot.
8. Block HTTPS and troubleshoot.
9. Investigate DNS resolution failures.
10. Repeat the tenant isolation checks after onboarding another hospital.

Explain that libvirt networks are not identical to Azure VNets or AWS VPCs.

Do not modify my physical host firewall or network configuration without approval.

## 7. STORAGE — MAJOR LEARNING AREA

I want proper storage knowledge, not just disk creation.

Teach these concepts:

- Storage fundamentals.
- Block storage.
- File storage.
- Virtual disks.
- Storage pools.
- Storage volumes.
- Raw format.
- QCOW2 format.
- Thin provisioning.
- Backing files.
- Copy-on-write.
- Base images.
- OS disks.
- Data disks.
- Filesystems.
- Partitions.
- Mount points.
- /etc/fstab.
- Disk attachment.
- Disk expansion.
- Filesystem expansion.
- Storage snapshots.
- Backup versus snapshot.
- Persistent storage.
- Storage recovery.

### Implementation

Create:

1. One dedicated project storage pool.
2. One Ubuntu base image.
3. One OS volume per active hospital.
4. One separately managed SQLite data volume per hospital.

Each database must reside on its own persistent data disk. Manage database volumes in a separate Terraform root and state from the active hospital stack. A retired hospital keeps its data volume by default. Keep the shared pool outside routine hospital teardown and protect it from deletion while retained volumes exist.

Ansible will:
- Identify the data disk by a stable device identifier and mount by filesystem UUID.
- Create a filesystem only on an identified, blank data disk. Preserve an existing filesystem.
- Mount it.
- Configure persistent mounting.
- Set permissions.
- Prepare the SQLite database directory.

Demonstrate:

- Attaching the dedicated data disk to a replacement VM.
- Expanding a virtual disk.
- Expanding the guest filesystem.
- Checking disk utilization.
- Backing up SQLite.
- Restoring SQLite.
- Recreating a VM without losing its persistent database disk.

Use SQLite's backup mechanism rather than blindly copying a live database file.

Store verified SQLite backups outside the repository and outside the hospital VM. Require the data mount before starting the application so a missing disk cannot silently create an empty database on the OS disk. Terraform state and VM snapshots have separate recovery purposes.

Do not automatically delete persistent data volumes.

## 8. CLOUD-INIT

Teach cloud-init separately.

Explain:
- User data.
- Metadata.
- Initial users.
- SSH public keys.
- Hostnames.
- Network configuration.
- First-boot package initialization.
- File creation.
- Cloud-init logs.
- Troubleshooting.
- First-boot behavior.
- Reprovisioning limitations.

Use Terraform-managed cloud-init configuration where supported.

Keep cloud-init minimal.

Its main responsibility should be initial VM bootstrap:
- Create administrator user.
- Install authorized SSH key.
- Set hostname.
- Configure initial networking.
- Prepare the server for Ansible.

Do not use cloud-init for the complete application deployment.

Ansible will handle ongoing software and configuration management.

## 9. ANSIBLE — SECOND MAJOR LEARNING OBJECTIVE

Ansible must be used for installing and configuring software on each active hospital VM.

Ansible runs from my Ubuntu laptop.

Do not install an Ansible control node VM.

### Ansible responsibilities

Hospital 1 and Hospital 2 must receive the required configuration through reusable Ansible roles.

Install and configure:

- Ubuntu packages.
- .NET ASP.NET Core runtime.
- NGINX.
- SQLite utilities.
- Application files.
- Systemd services.
- Firewall rules.
- SSH configuration.
- TLS certificates.
- Application configuration.
- Database directory permissions.
- NGINX reverse proxy.
- NGINX caching.
- Node Exporter and its guest firewall access rules.

The configuration must be reusable.

I should not manually repeat installation commands for every hospital.

Use the same Ansible roles with different hospital variables.

### ANSIBLE LEARNING CURRICULUM

BEGINNER:

- What is Ansible?
- Agentless architecture.
- Control node.
- Managed nodes.
- SSH.
- Inventory.
- Static inventory.
- Host groups.
- YAML.
- Playbooks.
- Plays.
- Tasks.
- Modules.
- Ad-hoc commands.
- Variables.
- Facts.
- Handlers.
- Templates.
- Files.
- Copy module.
- Package installation.
- Service management.
- Become and privilege escalation.

INTERMEDIATE:

- Roles.
- Role structure.
- Role dependencies.
- group_vars.
- host_vars.
- Inventory variables.
- Variable precedence.
- Jinja2 templates.
- Filters.
- Conditionals.
- Loops.
- Registered variables.
- set_fact.
- Tags.
- Include versus import.
- Blocks.
- Error handling.
- Handlers and notifications.
- Assertions.
- Check mode.
- Diff mode.
- Idempotency.
- ansible.cfg.
- Ansible Galaxy.
- Collections.
- Vault.

ADVANCED:

- Dynamic inventory.
- Inventory plugins.
- Delegation.
- Local actions.
- Async tasks.
- Polling.
- Strategies.
- Serial execution.
- Throttling.
- Custom filters.
- Lookups.
- Plugins.
- Role reuse.
- Environment separation.
- Ansible Vault.
- Secret handling.
- Troubleshooting.
- Ansible logging.
- Performance optimization.
- Ansible Lint.
- Molecule testing.
- Ansible CI/CD.

Not every concept must be forced into the hospital deployment.

If a concept does not fit, create an isolated practical exercise.

For example, dynamic inventory can initially be generated from Terraform outputs.

### REUSABLE ANSIBLE ROLES

Create roles such as:

- common
- security
- storage
- dotnet
- nginx
- application
- sqlite
- tls
- firewall
- node_exporter

Use separate playbooks:

- bootstrap.yml
- provision.yml
- deploy.yml
- security.yml
- verify.yml

Explain every role and its files.

## 10. ASP.NET CORE APPLICATION

Do not use Flask or Python for the application.

Use ASP.NET Core with C#.

Keep the application extremely simple.

Build a small one-page hospital dashboard.

Each hospital should display:

- Hospital name.
- Departments.
- Sample patient statistics.
- Sample appointment statistics.
- Basic hospital information.

All sample information should come from that hospital's own SQLite database.

Use synthetic data only.

Do not use real patient information.

Use an appropriate lightweight ASP.NET Core approach, such as Razor Pages.

Use Microsoft.Data.Sqlite or another appropriate lightweight SQLite integration.

Keep the application focused on demonstrating infrastructure and deployment.

### APPLICATION BUILD AND DEPLOYMENT

Build and publish the ASP.NET Core application from my laptop.

Use the .NET SDK on the management workstation.

Do not install the SDK on every hospital VM unless a practical reason exists.

Ansible should:
- Install the required ASP.NET Core runtime.
- Copy the published application.
- Configure hospital-specific settings.
- Prepare the SQLite data directory.
- Configure systemd.
- Start the application.
- Verify its health.

The same application code must run for every active hospital.

Use SQLite as the sole hospital application database. Keep one SQLite database per hospital on its own data disk. Only hospital-specific values and databases should differ.

Verify the currently supported .NET LTS release before choosing a version.

## 11. NGINX — IMPORTANT LEARNING AREA

Install NGINX separately on each hospital VM.

Teach NGINX independently before deploying it.

Cover:

- Web server fundamentals.
- Reverse proxy.
- Load balancing.
- Upstream configuration.
- Round-robin.
- Backend failover behavior.
- Health-check limitations.
- Static content.
- Proxy caching.
- Cache keys.
- Cache expiration.
- Cache bypass.
- Cache invalidation.
- TLS.
- HTTPS.
- SSL certificates.
- Certificate chains.
- SAN.
- HTTP-to-HTTPS redirection.
- Security headers.
- NGINX logs.
- Access logs.
- Error logs.
- Troubleshooting.

### Reverse proxy

NGINX receives HTTPS traffic and forwards requests to ASP.NET Core.

Do not expose the Kestrel ports publicly.

Kestrel should listen on localhost only.

### Application process

Run one Kestrel systemd service per hospital in the main deployment. Verify that systemd restarts it after a process failure and that HTTPS returns after recovery. Keep NGINX upstream load balancing as a separate exercise that temporarily uses two lightweight processes on the same VM. Remove the exercise configuration after the demonstration and explain the shared VM and disk failure domain.

### Caching — IMPORTANT

Create a public About Us page for each hospital.

Configure NGINX proxy caching for this public page.

Use a versioned path, such as:

/about/v1

Set a long cache lifetime.

Demonstrate:
- First request produces a cache MISS.
- Repeated requests produce a cache HIT.
- Backend is not called for a valid cached response.
- Updating the page requires a version change or cache invalidation.

Explain that cached content is not literally stored forever.

Never cache:
- Patient information.
- Authenticated content.
- Private hospital data.
- Sensitive database responses.

The main dashboard should retrieve current sample information from SQLite and should not be cached.

Add a response header showing cache status for learning and verification.

### SSL/TLS

Implement:

- HTTPS.
- Certificate generation.
- Private keys.
- Certificate SAN.
- Local certificate authority.
- Trusting the local CA on the management workstation.
- HTTP-to-HTTPS redirection.
- TLS 1.2 and TLS 1.3 where supported.
- Secure certificate permissions.
- Certificate renewal concepts.

For local `.test` hostnames, use a local development CA or suitable self-signed certificates.

Do not pretend that Let's Encrypt will issue certificates for non-public `.test` domains.

Explain how we would migrate to:
- Public DNS.
- Real public IPs.
- Let's Encrypt or another trusted public CA.
- Production NGINX configuration.

Never commit private certificate keys.

## 12. LOCAL HOSPITAL ACCESS

The hospital VMs will not have individually assigned public IPs.

Use private libvirt networks.

Access applications from my laptop using:

https://hospital1.lab.test

https://hospital2.lab.test

Configure local name resolution safely.

The servers should not be directly exposed to the public internet.

Explain how the real-world deployment would differ when each hospital has its own public IP and domain.

Do not modify my home router or ISP configuration.

## 13. TERRAFORM CURRICULUM

This must cover Terraform from beginner to advanced.

BEGINNER:

- HCL.
- Providers.
- Provider versioning.
- Resources.
- Variables.
- Types.
- Outputs.
- Locals.
- Data sources.
- Functions.
- Initialization.
- Plan.
- Apply.
- Destroy.
- Show.
- Output.
- Fmt.
- Validate.
- Terraform console.
- Dependency graph.
- tfvars.
- Environment variables.
- Dependency lock file.

INTERMEDIATE:

- Modules.
- Module inputs and outputs.
- Module composition.
- count.
- for_each.
- for expressions.
- Conditional expressions.
- Splat expressions.
- Maps.
- Lists.
- Objects.
- Sets.
- Dynamic blocks.
- Templates.
- templatefile.
- Variable validation.
- Sensitive values.
- depends_on.
- Resource dependencies.
- Module dependencies.

ADVANCED:

- Lifecycle meta-arguments.
- create_before_destroy.
- prevent_destroy.
- ignore_changes.
- replace_triggered_by.
- Preconditions.
- Postconditions.
- Check blocks.
- Provider aliases.
- Multiple provider configurations.
- Module provider mapping.
- terraform_data.
- Provisioners.
- local-exec.
- remote-exec.
- Import blocks.
- Resource import.
- Moved blocks.
- Removed blocks.
- Resource refactoring.
- State management.
- State locking.
- Local backend.
- Remote backend.
- Backend migration.
- terraform_remote_state.
- State backup.
- State recovery.
- Workspaces.
- Drift detection.
- Refresh-only operations.
- Terraform testing.
- Mock providers where supported.
- Module testing.
- TF_LOG.
- Debugging.
- Module versioning.
- Security scanning.
- Linting.
- Terraform CI/CD.

Teach concepts individually.

Where a concept is not useful in the core architecture, create a small separate practical exercise.

Do not artificially force all concepts into one configuration.

Do not treat workspaces as a tenant security boundary.

Do not use provisioners for tasks that cloud-init or Ansible should handle.

## 14. Reusable hospital module and lifecycle

Keep one hospital catalog in version control. Give each hospital a stable ID, display name, hostname, private subnet, private IP, VM size, OS disk size, data disk size, and lifecycle status. Use Terraform `for_each` keyed by hospital ID for the active infrastructure. Use that same ID across inventory, disk references, Prometheus labels, and Grafana dashboard IDs. Validate unique hostnames, non-overlapping subnets, in-subnet addresses, and valid sizes before applying changes.

| Operation | Catalog change | Expected result |
| --- | --- | --- |
| Add | Add one active hospital entry | Create one VM, one private network, and two disks. Configure Ansible and Node Exporter. Add a Prometheus target, fleet entry, and Grafana dashboard. |
| Update | Edit settings under the existing ID | Preview updates and any replacements. Reconcile inventory, hostname resolution, firewall policy, scrape targets, and dashboard details. Preserve the SQLite disk and Grafana dashboard ID. |
| Retire | Change the status to retired | Remove the VM, OS disk, private network, managed hostname entry, and active inventory and monitoring entries. Retain the SQLite disk and backups. |
| Reactivate | Set the same ID back to active | Create a fresh VM and OS disk, reattach its SQLite disk, then restore its inventory and monitoring entries. |
| Purge data | Use a separate, explicitly approved operation | Review the data disk affected and verify its backup before deletion. |

Document that filesystem growth and the corresponding virtual disk resize are separate operations. Report disruptive changes before applying them. A normal retirement plan must leave the database disk intact.

## 15. Terraform, Ansible, and monitoring integration

Use one documented local workflow with a preview and reconciliation step. The workflow must support retries and a second run with no unexpected changes.

1. Validate the hospital catalog and preview persistent storage and active infrastructure changes.
2. Apply the project forwarding policy to cover the desired hospital subnets before enabling guest traffic between the new bridges and the host.
3. Provision or update hospital networks, VMs, and OS disks. Attach each separately managed SQLite data disk. Read Terraform JSON outputs and render the Ansible inventory, managed hostname entries, Prometheus targets, and dashboard list. Use shell and jq where practical.
4. Wait for cloud-init and SSH, then apply guest firewall rules with Ansible before starting hospital services.
5. Build the .NET application once, deploy it with hospital-specific settings, and start NGINX and Node Exporter under the intended access rules.
6. Reconcile the generated files for the complete current set of hospitals. Remove stale entries and dashboard files owned by this project. Publish generated monitoring files only after successful infrastructure changes, and allow the same workflow to reconcile again after a partial failure.
7. Verify HTTPS, SQLite storage, cross-hospital isolation, Node Exporter scraping, and Grafana.

Adding Hospital 3 must require one catalog entry followed by the same workflow, with no copied Terraform modules, Ansible roles, or dashboard files. Retiring a hospital must clean up its active entries. Prometheus history may remain until its retention period expires.

## 16. SECURITY

Teach and implement:

- SSH public-key authentication.
- SSH restrictions.
- Least privilege.
- Guest firewall.
- Tenant network isolation.
- Database file permissions.
- Secure SQLite data storage.
- NGINX security configuration.
- TLS certificate security.
- Private keys.
- Ansible Vault.
- Terraform sensitive variables.
- Terraform state protection.
- GitHub secrets.
- Backup permissions.
- Secret rotation concepts.

Never commit real credentials.

Never expose database files through NGINX.

Never expose Kestrel ports publicly.

Do not install HashiCorp Vault automatically. Explain when it becomes useful in a larger architecture.

## 17. GITHUB — MANDATORY

Create the actual project in a GitHub repository.

Repository name:

terraform-ansible-multi-hospital-platform

Suggested structure:

terraform-ansible-multi-hospital-platform/
|
|-- terraform/
|   |-- main.tf
|   |-- providers.tf
|   |-- versions.tf
|   |-- variables.tf
|   |-- locals.tf
|   |-- outputs.tf
|   |-- modules/
|   |   |-- network/
|   |   |-- storage/
|   |   |-- virtual-machine/
|   |   |-- hospital/
|   |-- environments/
|   |   |-- local/
|   |-- examples/
|       |-- advanced-concepts/
|       |-- state/
|       |-- workspaces/
|
|-- ansible/
|   |-- ansible.cfg
|   |-- inventory/
|   |-- playbooks/
|   |   |-- configure.yml
|   |   |-- deploy.yml
|   |   |-- verify.yml
|   |-- group_vars/
|   |-- host_vars/
|   |-- roles/
|       |-- common/
|       |-- security/
|       |-- storage/
|       |-- dotnet/
|       |-- nginx/
|       |-- application/
|       |-- sqlite/
|       |-- tls/
|       |-- firewall/
|       |-- node_exporter/
|   |-- examples/
|       |-- advanced-concepts/
|
|-- application/
|   |-- src/
|   |-- tests/
|   |-- README.md
|
|-- scripts/
|   |-- generate-inventory.sh
|   |-- deploy.sh
|   |-- backup.sh
|   |-- restore.sh
|
|-- monitoring/
|   |-- prometheus/
|   |-- grafana/
|
|-- certificates/
|   |-- README.md
|
|-- docs/
|   |-- architecture.md
|   |-- terraform.md
|   |-- ansible.md
|   |-- networking.md
|   |-- storage.md
|   |-- nginx.md
|   |-- tls.md
|   |-- troubleshooting.md
|   |-- disaster-recovery.md
|   |-- scenarios.md
|
|-- .github/
|   |-- workflows/
|
|-- .gitignore
|-- README.md

Adapt it when necessary but explain all changes.

### GitHub requirements

- Initialize Git before implementation.
- Commit coherent changes during the single delivery phase.
- Use understandable commit messages.
- Use feature branches.
- Demonstrate pull requests where appropriate.
- Maintain documentation.
- Include architecture diagrams.
- Include network and storage diagrams.
- Include NGINX configuration examples.
- Include working screenshots.
- Include troubleshooting instructions.

### GitHub Actions

Implement CI checks for:

Terraform:
- fmt.
- validate.
- TFLint.
- Security scanning.

Ansible:
- Syntax checks.
- Ansible Lint.
- Playbook validation.

.NET:
- Build.
- Unit tests.

Do not automatically apply Terraform to my laptop from GitHub Actions.

Do not pretend hosted GitHub runners can access my local KVM infrastructure.

Actual infrastructure deployment must require my intentional action.

### README

The README must explain:

- Business problem.
- Architecture.
- Technology choices.
- Terraform and Ansible responsibilities.
- Networking.
- Storage.
- Application design.
- Deployment workflow.
- TLS and caching.
- Hospital onboarding.
- Testing.
- Troubleshooting.
- Backup and recovery.
- Monitoring and dashboard screenshots.
- Hospital retirement, reactivation, and cleanup.
- Known limitations.

Make this repository useful for other people learning Terraform and Ansible.

## 18. REAL-WORLD TROUBLESHOOTING SCENARIOS

Implement and explain:

1. Provision Hospital 1 from scratch.
2. Add Hospital 2 using reusable modules.
3. Update VM RAM through Terraform.
4. Expand database storage.
5. Detect infrastructure drift.
6. Import a manually created VM.
7. Rename a Terraform resource using moved blocks.
8. Retire one hospital, verify its infrastructure and active monitoring entries disappear, and confirm the SQLite disk and other hospital remain available.
9. Ansible server connection fails.
10. Ansible playbook is not idempotent.
11. .NET application fails to start.
12. NGINX returns 502 Bad Gateway.
13. The Kestrel service fails and recovers through systemd restart.
14. NGINX serves cached content.
15. About Us page returns a cache MISS and then HIT.
16. TLS certificate validation fails.
17. HTTP redirects incorrectly.
18. DNS resolution fails.
19. Hospital network cannot access the internet.
20. One hospital attempts to connect to the other.
21. Database disk fills up.
22. SQLite backup and restore.
23. VM is deleted manually.
24. Terraform state recovery.
25. Recreate an OS VM while preserving its database data volume.
26. Execute the full deployment from a clean GitHub checkout.
27. Add Hospital 3, update it, and retire it through the catalog. Verify that its Grafana dashboard and Prometheus target follow its lifecycle.
28. Stop Node Exporter and verify that Grafana shows scrape failure while the application can still respond over HTTPS.

For every scenario:
- Explain the problem.
- Explain possible causes.
- Show diagnostic commands.
- Explain the relevant Terraform or Ansible concepts.
- Apply the solution.
- Verify the result.
- Explain prevention.

## 19. Monitoring and Grafana dashboards

Monitoring is part of the finished project.

| Software | Purpose | Where installed |
| --- | --- | --- |
| Prometheus | Collects and stores metrics from every active hospital | Ubuntu laptop |
| Grafana | Displays the overview and individual hospital dashboards | Ubuntu laptop |
| Node Exporter | Exposes the VM’s CPU, memory, filesystem, disk I/O, and network metrics | Each active hospital VM |

Give Prometheus a stable hospital ID label and generate its scrape targets using file-based service discovery. Update the targets atomically. Restrict exporter access to the laptop and verify the actual scrape source address if monitoring runs in containers. Keep the Prometheus and Grafana interfaces local to the administrator.

### All Hospitals Overview

Create one overview dashboard for the whole fleet. At the top, show active hospital count and the number of healthy and failed scrapes. Give each hospital a row with scrape status, last reported uptime, CPU utilization, memory utilization, and SQLite disk free space. Link each row to that hospital’s dashboard. Keep an active hospital visible during scrape failure and distinguish missing data from zero usage.

### Individual Hospital

Generate one dashboard per active hospital from a version-controlled template. Use a stable Grafana UID derived from the hospital ID. Put the hospital name, scrape status, uptime, CPU, memory, and SQLite disk free space at the top. Group detailed charts in sections for CPU and load, memory, storage, and network. Show OS and database mount usage separately. Include disk read/write throughput and network receive/transmit rates. Use readable units, consistent time ranges, documented thresholds, and distinct colors for healthy, warning, failed, and missing data.

Node Exporter scrape status measures reachability of the exporter. Keep a separate HTTPS check in the verification workflow for NGINX and the application.

Provision the Prometheus data source and dashboards from files. Configure Grafana to remove a provisioned hospital dashboard when the corresponding managed file is removed. Reconcile only project-owned files. The overview remains in place and updates its rows as hospitals are added or retired.

Implementation references

- [Prometheus file-based service discovery](https://prometheus.io/docs/guides/file-sd/)
- [Grafana provisioning](https://grafana.com/docs/grafana/latest/administration/provisioning/)

## 20. SAFETY REQUIREMENTS

Before implementation, inspect my environment:

- Ubuntu version.
- CPU and RAM.
- Available disk.
- KVM/libvirt versions.
- Existing virtual machines.
- Existing networks.
- Existing bridges.
- Existing storage pools.
- Existing RKE2 infrastructure.
- Existing Docker containers.
- Network address conflicts.
- SSH configuration.

Do not modify existing RKE2 infrastructure.

Do not modify existing storage pools or virtual networks.

Create project-specific networks and storage directories.

Before destructive operations:
1. Explain the command.
2. Show affected resources.
3. Explain consequences.
4. Ask for explicit approval.

Never automatically destroy persistent database storage.

Never expose my VMs directly to the public internet.

Never modify my physical firewall, router or DNS configuration without approval.

Back up databases outside the project repository.

Keep private keys, certificates, secrets and Terraform states out of GitHub.

## 21. Single delivery phase

Complete the entire project in one delivery phase, from environment inspection and provider compatibility checks through working infrastructure, application deployment, monitoring, testing, and GitHub documentation. Teach concepts as they arise and use small standalone exercises for topics outside the main deployment. Deliver the complete project together.

### Completion criteria

- The initial two hospitals each have one VM and two virtual hard disks, with SQLite mounted on the dedicated data disk.
- SSH, HTTPS, and monitoring work from the laptop. Hospital-to-hospital network and service access fails in both directions.
- A repeated Ansible run produces no unexpected changes.
- Hospital 3 can be added, updated, retired, and reactivated through the catalog. Its active monitoring entries follow each change. The other hospitals keep operating.
- Replacing a VM preserves its SQLite data. A verified backup can restore the data to a fresh disk.
- Grafana shows one fleet dashboard and one individual dashboard per active hospital. A stopped exporter is shown as a scrape failure.
- CI, architecture diagrams, dashboard screenshots, and a clean-checkout runbook are included.

## 22. TEACHING RULES

For every technology, explain:

1. What is it?
2. Why do we need it?
3. How does it work internally?
4. Which problem does it solve?
5. How does it communicate with other technologies?
6. How do we configure it?
7. How do we verify it?
8. How do we troubleshoot it?
9. How is it used in real companies?

Provide complete files and exact locations.

Explain important configuration lines.

Use simple language without sacrificing technical correctness.

Do not dump huge unexplained scripts.

Do not skip Terraform or Ansible concepts.

If a concept does not belong in the main project, demonstrate it separately.

## Build instruction

When this project is authorized for implementation, inspect the laptop and verify provider compatibility before making changes. Then complete the single delivery phase end to end and verify the completion criteria. Follow the project’s existing approval requirements for destructive operations and host network changes. Use synthetic data throughout.
