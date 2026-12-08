# Storage and recovery

```mermaid
flowchart LR
  Base["Protected Ubuntu QCOW2 base"] --> OS["Disposable QCOW2 overlay · vda"]
  OS --> VM["Hospital VM"]
  Data["Protected hospital data volume · vdb"] --> VM
  VM --> Mount["Whole-disk ext4 · /srv/hospital-data"]
  Mount --> DB["SQLite · db/hospital.db"]
  DB --> Backup["Verified SQLite backup · outside repository and guest"]
```

A libvirt directory pool indexes image files. QCOW2 allocates blocks as writes occur. A backing file supplies untouched OS blocks through copy-on-write. The separate database volume has no backing file. Ansible checks the stable virtio serial, signatures, partitions and mount points, initializes a blank disk and records the ext4 UUID in fstab. The application unit requires that mount and the account can write only inside its database directory.

## Backup and restore

Run `scripts/backup.sh 1 /absolute/private/backup-directory`. The online SQLite backup API produces a consistent standalone file. The script opens the result in read-only mode on the workstation, verifies integrity and confirms that the database belongs to the selected hospital. Record the emitted path and retain copies on independent storage. A QCOW2 snapshot preserves virtual disk blocks. Terraform state records resource identity and relationships. Each serves a separate recovery purpose.

For a restore check that keeps the live database online, use
`python3 scripts/check-backup.py /absolute/private/backup-file 1 --restore-to /absolute/private/new-file.db`.
The destination must be a new file. The check verifies integrity and the hospital ID again after restoring.

For a restore drill, use a fresh retained disk for the same hospital ID in an isolated recovery environment. Review the backup and the existing destination, then obtain approval to run `scripts/restore.sh --approved-restore 1 /absolute/private/backup-file`. This stops the app, restores the database, verifies integrity and starts the app. A failed restore leaves the app stopped for investigation. Use the same preserved lab SSH trust and target mapping. Keep a backup of the destination before overwriting it.

## VM and disk recovery

Before planned VM replacement, insert a synthetic marker with SQLite on the retained disk and record the UUID. Review a new saved plan with `-replace='module.hospital["1"].libvirt_domain.guest'`. To replace the OS disk as well, use `-replace='module.hospital["1"].libvirt_volume.os'`, which also replaces the domain. After approval, apply, enroll the new SSH host key as needed and redeploy. Verify both the marker and the UUID. If a VM disappeared outside Terraform, inspect `virsh list --all` and the normal plan before recreating it.

For disk growth, record `virsh vol-info --pool multi-hospital-lab hospital-1-data.qcow2`, guest `lsblk -f` and `df -h /srv/hospital-data`. Back up and verify the current disk. Review whether the pinned provider proposes in-place growth or rejects a replacement under `prevent_destroy`. If it rejects, review an offline libvirt capacity increase using `virsh vol-resize --pool multi-hospital-lab hospital-1-data.qcow2 8G`. Shut down the affected guest first. Refresh storage state, update the catalog to match, then verify the guest sees its larger block device. Run `resize2fs` against the confirmed virtio data disk to grow ext4. Confirm new capacity and a successful integrity check. Shrinking requires a separate recovery plan.

Keep encrypted copies of both state files, lock files and the catalog. Recover from the latest verified state backup with all writers stopped. Use `terraform state list`, `state show`, `plan -refresh-only` and read-only libvirt inventory to assess mapping. If state is missing entirely, consult the provider's import documentation and import one verified resource at a time into its owning root. Run a normal plan and resolve any replacement before applying. Avoid independent writers operating the same pool from separate checkouts.

## Practice UUID import in separate state

The libvirt provider imports an existing domain by its UUID. Practice in a disposable directory with a copy of the active stack's provider configuration and lock file, and a minimal declaration. Keep the exercise state outside the active and retained storage roots. The example reads Hospital 2 as an import target, and the exercise ends at a refresh-only plan. For a real adoption, use a domain with no other state owner and review its hardware and disks in the normal plan before applying. [Libvirt domain import release notes](https://github.com/dmacvicar/terraform-provider-libvirt/releases/tag/v0.9.6)

```hcl
resource "libvirt_domain" "exercise" {
  name = "mhlab-hospital-2"
  type = "kvm"
}
```

```bash
terraform init
uuid=$(virsh -r -c qemu:///system domuuid mhlab-hospital-2)
terraform import libvirt_domain.exercise "$uuid"
terraform plan -refresh-only
```
