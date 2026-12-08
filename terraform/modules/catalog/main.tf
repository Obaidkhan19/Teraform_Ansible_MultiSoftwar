locals {
  hospitals = jsondecode(file("${path.module}/../../../hospitals.json"))
  active = {
    for id, hospital in local.hospitals : id => merge(hospital, {
      gateway = cidrhost(hospital.subnet, 1)
      bridge  = "mhlab${id}"
      serial  = "mhlab-data-${id}"
    }) if hospital.status == "active"
  }
  valid = (
    length(distinct([for hospital in local.hospitals : hospital.hostname])) == length(local.hospitals) &&
    length(distinct([for hospital in local.hospitals : hospital.subnet])) == length(local.hospitals) &&
    alltrue([for id, h in local.hospitals : try(
      can(regex("^[1-9][0-9]{0,2}$", id)) &&
      contains(["active", "retired"], h.status) &&
      can(regex("^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\\.lab\\.test$", h.hostname)) &&
      can(regex("^10\\.80\\.[0-9]+\\.0/24$", h.subnet)) &&
      h.subnet == "${cidrhost(h.subnet, 0)}/24" &&
      cidrhost(h.subnet, tonumber(split(".", h.ip)[3])) == h.ip &&
      !contains([cidrhost(h.subnet, 0), cidrhost(h.subnet, 1), cidrhost(h.subnet, 255)], h.ip) &&
      h.vcpus >= 1 && h.vcpus <= 8 && floor(h.vcpus) == h.vcpus &&
      h.memory_mib >= 1024 && h.memory_mib <= 8192 && floor(h.memory_mib) == h.memory_mib &&
      h.os_gib >= 12 && h.data_gib >= 1 && floor(h.os_gib) == h.os_gib && floor(h.data_gib) == h.data_gib &&
    length(trimspace(h.name)) > 0, false)])
  )
  error_message = "Use unique .lab.test hostnames and distinct canonical 10.80.x.0/24 networks, valid guest addresses, lifecycle status and VM sizes."
}

output "all" {
  value = local.hospitals
  precondition {
    condition     = local.valid
    error_message = local.error_message
  }
}

output "active" {
  value = local.active
  precondition {
    condition     = local.valid
    error_message = local.error_message
  }
}

output "pool" {
  value = { name = "multi-hospital-lab", path = "/var/lib/libvirt/images/multi-hospital-lab" }
}
