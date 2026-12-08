module "catalog" {
  source = "../modules/catalog"
}

resource "libvirt_pool" "lab" {
  name    = module.catalog.pool.name
  type    = "dir"
  target  = { path = module.catalog.pool.path }
  create  = { build = true, start = true, autostart = true }
  destroy = { delete = false }

  lifecycle {
    prevent_destroy = true
  }
}

resource "libvirt_volume" "ubuntu" {
  name   = "noble-amd64.qcow2"
  pool   = libvirt_pool.lab.name
  target = { format = { type = "qcow2" } }
  create = {
    content = { url = "https://cloud-images.ubuntu.com/noble/current/noble-server-cloudimg-amd64.img" }
  }

  lifecycle {
    prevent_destroy = true
  }
}

resource "libvirt_volume" "sqlite" {
  for_each = module.catalog.all

  name     = "hospital-${each.key}-data.qcow2"
  pool     = libvirt_pool.lab.name
  capacity = each.value.data_gib * 1024 * 1024 * 1024
  target   = { format = { type = "qcow2" } }

  lifecycle {
    prevent_destroy = true
  }
}

output "storage" {
  value = {
    pool  = libvirt_pool.lab.name
    base  = libvirt_volume.ubuntu.path
    disks = { for id, volume in libvirt_volume.sqlite : id => volume.name }
  }
}
