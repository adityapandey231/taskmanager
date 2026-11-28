terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = "unix:///var/run/docker.sock"
}

module "app" {
  source         = "./modules/app_container"
  container_name = var.container_name
  image_name     = var.image_name
  external_port  = var.external_port
  secret_key     = var.secret_key
}