module "catalog" {
  source = "../modules/catalog"
}

variable "ssh_public_key_path" {
  type    = string
  default = "~/.ssh/id_ed25519.pub"
}

module "hospital" {
  source   = "../modules/hospital"
  for_each = module.catalog.active

  id             = each.key
  hospital       = each.value
  pool           = module.catalog.pool.name
  base_image     = "${module.catalog.pool.path}/noble-amd64.qcow2"
  ssh_public_key = trimspace(file(pathexpand(var.ssh_public_key_path)))
}

output "hospitals" {
  value = module.catalog.active
}
