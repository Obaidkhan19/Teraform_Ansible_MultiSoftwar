terraform {
  required_version = ">= 1.9"
}

variable "sites" {
  type    = set(string)
  default = ["training"]
}

resource "terraform_data" "site" {
  for_each = var.sites
  input    = each.key
}

output "sites" {
  value = { for key, resource in terraform_data.site : key => resource.output }
}
