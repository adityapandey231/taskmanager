terraform {
  required_providers {
    docker = {
      source = "kreuzwerker/docker"
    }
  }
}

resource "docker_container" "app" {
  name  = var.container_name
  image = var.image_name
  env   = ["SECRET_KEY=${var.secret_key}", "DB_PATH=/data/tasks.db"]

  ports {
    internal = 5000
    external = var.external_port
  }
}