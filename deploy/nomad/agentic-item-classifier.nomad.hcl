variable "app_image" {
  type        = string
  default     = "agentic-item-classifier:local"
  description = "Imagem Docker compartilhada pelas duas APIs e pelo MCP."
}

variable "datacenter" {
  type    = string
  default = "dc1"
}

variable "classifier_port" {
  type    = number
  default = 8000
}

variable "catalog_port" {
  type    = number
  default = 8002
}

job "agentic-item-classifier" {
  datacenters = [var.datacenter]
  type        = "service"

  group "stack" {
    count          = 1
    shutdown_delay = "5s"

    network {
      mode = "bridge"

      port "classifier" {
        static = var.classifier_port
        to     = 8000
      }

      port "catalog" {
        static = var.catalog_port
        to     = 8002
      }
    }

    volume "postgres-data" {
      type   = "host"
      source = "agentic-postgres"
    }

    service {
      name     = "classifier-api"
      provider = "nomad"
      port     = "classifier"

      check {
        name     = "classifier-health"
        type     = "http"
        path     = "/health"
        interval = "10s"
        timeout  = "3s"
      }
    }

    service {
      name     = "catalog-api"
      provider = "nomad"
      port     = "catalog"

      check {
        name     = "catalog-health"
        type     = "http"
        path     = "/categories"
        interval = "10s"
        timeout  = "5s"
      }
    }

    task "postgres" {
      driver = "docker"

      config {
        image   = "postgres:17"
        args    = ["-c", "listen_addresses=127.0.0.1"]
        volumes = ["local/01-init.sql:/docker-entrypoint-initdb.d/01-init.sql:ro"]
      }

      env {
        POSTGRES_DB          = "classifier"
        POSTGRES_USER        = "classifier"
        POSTGRES_INITDB_ARGS = "--auth-host=scram-sha-256"
        PGDATA               = "/var/lib/postgresql/data/pgdata"
      }

      template {
        data        = file("./db/init.sql")
        destination = "local/01-init.sql"
      }

      template {
        data                 = <<-EOT
          {{ with nomadVar "nomad/jobs/agentic-item-classifier/stack" }}
          POSTGRES_PASSWORD={{ .postgres_password | toJSON }}
          {{ end }}
        EOT
        destination          = "secrets/postgres.env"
        env                  = true
        perms                = "0600"
        error_on_missing_key = true
      }

      volume_mount {
        volume      = "postgres-data"
        destination = "/var/lib/postgresql/data"
      }

      resources {
        cpu    = 200
        memory = 256
      }
    }

    task "catalog-api" {
      driver = "docker"

      config {
        image   = var.app_image
        ports   = ["catalog"]
        command = "uvicorn"
        args    = ["app.catalog_api:app", "--host", "0.0.0.0", "--port", "8002"]
      }

      env {
        POSTGRES_HOST = "127.0.0.1"
        POSTGRES_PORT = "5432"
        POSTGRES_DB   = "classifier"
        POSTGRES_USER = "classifier"
      }

      template {
        data                 = <<-EOT
          {{ with nomadVar "nomad/jobs/agentic-item-classifier/stack" }}
          POSTGRES_PASSWORD={{ .postgres_password | toJSON }}
          {{ end }}
        EOT
        destination          = "secrets/postgres.env"
        env                  = true
        perms                = "0600"
        error_on_missing_key = true
      }

      resources {
        cpu    = 200
        memory = 256
      }
    }

    task "mcp-server" {
      driver = "docker"

      config {
        image   = var.app_image
        command = "python"
        args    = ["-m", "app.mcp.server"]
      }

      env {
        CATALOG_API_URL = "http://127.0.0.1:8002"
        MCP_SERVER_HOST = "127.0.0.1"
        MCP_SERVER_PORT = "8001"
      }

      resources {
        cpu    = 200
        memory = 256
      }
    }

    task "classifier-api" {
      driver = "docker"

      config {
        image   = var.app_image
        ports   = ["classifier"]
        command = "uvicorn"
        args    = ["app.main:app", "--host", "0.0.0.0", "--port", "8000"]
      }

      env {
        MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"
      }

      template {
        data                 = <<-EOT
          {{ if nomadVarExists "nomad/jobs/agentic-item-classifier/stack/classifier-api" }}
          {{ with nomadVar "nomad/jobs/agentic-item-classifier/stack/classifier-api" }}
          OPENAI_API_KEY={{ .api_key | toJSON }}
          {{ end }}
          {{ end }}
        EOT
        destination          = "secrets/openai.env"
        env                  = true
        perms                = "0600"
        error_on_missing_key = true
      }

      resources {
        cpu    = 300
        memory = 512
      }
    }
  }
}
