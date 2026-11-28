variable "container_name" {
  type = string
}

variable "image_name" {
  type = string
}

variable "external_port" {
  type = number
}

variable "secret_key" {
  type      = string
  sensitive = true
}