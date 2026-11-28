variable "container_name" {
  description = "Name of the container"
  type        = string
  default     = "taskmanager-tf"
}

variable "image_name" {
  description = "Docker image to run"
  type        = string
  default     = "taskmanager:1.0"
}

variable "external_port" {
  description = "Port on the host"
  type        = number
  default     = 5001
}

variable "secret_key" {
  description = "Flask secret key"
  type        = string
  default     = "change-me"
  sensitive   = true
}