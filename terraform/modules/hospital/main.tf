terraform {
  required_providers {
    libvirt = { source = "dmacvicar/libvirt" }
  }
}

variable "id" {
  type = string
}

variable "hospital" {
  type = object({
    hostname   = string
    subnet     = string
    ip         = string
    gateway    = string
    bridge     = string
    serial     = string
    vcpus      = number
    memory_mib = number
    os_gib     = number
  })
}

variable "pool" {
  type = string
}

variable "base_image" {
  type = string
}

variable "ssh_public_key" {
  type = string
}

locals {
  name = "mhlab-hospital-${var.id}"
  mac  = "52:54:80:00:${format("%02x", floor(tonumber(var.id) / 256))}:${format("%02x", tonumber(var.id) % 256)}"
}

resource "libvirt_network" "private" {
  name      = local.name
  autostart = true
  bridge    = { name = var.hospital.bridge }
  forward   = { mode = "nat" }
  ips       = [{ address = var.hospital.gateway, prefix = 24, family = "ipv4" }]
}

resource "libvirt_volume" "os" {
  name          = "${local.name}-os.qcow2"
  pool          = var.pool
  capacity      = var.hospital.os_gib * 1024 * 1024 * 1024
  target        = { format = { type = "qcow2" } }
  backing_store = { path = var.base_image, format = { type = "qcow2" } }
}

resource "libvirt_cloudinit_disk" "seed" {
  name = local.name
  meta_data = yamlencode({
    "instance-id"    = local.name
    "local-hostname" = var.hospital.hostname
  })
  user_data = "#cloud-config\n${yamlencode({
    hostname     = split(".", var.hospital.hostname)[0]
    fqdn         = var.hospital.hostname
    ssh_pwauth   = false
    disable_root = true
    users = [{
      name                = "labadmin"
      groups              = ["sudo"]
      shell               = "/bin/bash"
      lock_passwd         = true
      sudo                = ["ALL=(ALL) NOPASSWD:ALL"]
      ssh_authorized_keys = [var.ssh_public_key]
    }]
  })}"
  network_config = yamlencode({
    version = 2
    ethernets = {
      lab = {
        match        = { macaddress = local.mac }
        "set-name"   = "lab0"
        dhcp4        = false
        dhcp6        = false
        "accept-ra"  = false
        "link-local" = []
        addresses    = ["${var.hospital.ip}/24"]
        routes       = [{ to = "default", via = var.hospital.gateway }]
        nameservers  = { addresses = [var.hospital.gateway] }
      }
    }
  })
}

resource "libvirt_volume" "seed" {
  name     = "${local.name}-seed.iso"
  pool     = var.pool
  capacity = libvirt_cloudinit_disk.seed.size
  target   = { format = { type = "iso" } }
  create   = { content = { url = libvirt_cloudinit_disk.seed.path } }

  lifecycle {
    replace_triggered_by = [libvirt_cloudinit_disk.seed]
  }
}

resource "libvirt_domain" "guest" {
  name        = local.name
  type        = "kvm"
  running     = true
  autostart   = false
  vcpu        = var.hospital.vcpus
  memory      = var.hospital.memory_mib
  memory_unit = "MiB"
  os          = { type = "hvm", type_arch = "x86_64", type_machine = "q35" }
  destroy     = { graceful = true, shutdown = { timeout = 60 } }
  features    = { acpi = true, apic = {} }

  devices = {
    disks = [
      {
        device = "disk"
        driver = { name = "qemu", type = "qcow2" }
        source = { volume = { pool = var.pool, volume = libvirt_volume.os.name } }
        target = { bus = "virtio", dev = "vda" }
        boot   = { order = 1 }
      },
      {
        device = "disk"
        driver = { name = "qemu", type = "qcow2" }
        source = { volume = { pool = var.pool, volume = "hospital-${var.id}-data.qcow2" } }
        target = { bus = "virtio", dev = "vdb" }
        serial = var.hospital.serial
      },
      {
        device    = "cdrom"
        driver    = { name = "qemu", type = "raw" }
        source    = { file = { file = libvirt_volume.seed.path } }
        target    = { bus = "sata", dev = "sda" }
        read_only = true
      }
    ]
    interfaces = [{
      mac    = { address = local.mac }
      model  = { type = "virtio" }
      source = { network = { network = libvirt_network.private.name } }
    }]
    consoles = [{ target = { type = "serial", port = 0 } }]
  }

  lifecycle {
    # Libvirt assigns the console PTY when the VM starts.
    ignore_changes       = [devices.consoles[0].source]
    replace_triggered_by = [libvirt_volume.os, libvirt_volume.seed]
  }
}
