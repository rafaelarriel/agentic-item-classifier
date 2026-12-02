client {
  cni_path = "/opt/cni/bin"

  host_volume "agentic-postgres" {
    path      = "/var/lib/nomad/agentic-postgres"
    read_only = false
  }
}
