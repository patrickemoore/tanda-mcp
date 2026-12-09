# Cloud Run service: scale to zero, at most one instance, public (the app does its own OAuth).

locals {
  # Deterministic Cloud Run URL, so PUBLIC_URL can be set before the service exists.
  public_url = "https://tanda-mcp-${data.google_project.this.number}.${var.region}.run.app"
}

resource "google_artifact_registry_repository" "ghcr" {
  repository_id = "ghcr"
  format        = "DOCKER"
  mode          = "REMOTE_REPOSITORY"
  remote_repository_config {
    docker_repository {
      custom_repository {
        uri = "https://ghcr.io"
      }
    }
  }
  cleanup_policy_dry_run = false
  cleanup_policies {
    id     = "keep-recent"
    action = "KEEP"
    most_recent_versions {
      keep_count = 2
    }
  }
  depends_on = [google_project_service.apis]
}

resource "google_service_account" "run" {
  account_id   = "tanda-mcp-run"
  display_name = "tanda-mcp Cloud Run"
}

resource "google_cloud_run_v2_service" "this" {
  name                = "tanda-mcp"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false
  template {
    service_account                  = google_service_account.run.email
    max_instance_request_concurrency = 40
    scaling {
      min_instance_count = 0
      max_instance_count = 1
    }
    containers {
      image = "${var.region}-docker.pkg.dev/${var.project_id}/${google_artifact_registry_repository.ghcr.repository_id}/${var.image}"
      args  = ["--remote", "--host", "0.0.0.0", "--port", "8080"]
      resources {
        limits            = { cpu = "1", memory = "512Mi" }
        cpu_idle          = true
        startup_cpu_boost = false
      }
      env {
        name  = "PUBLIC_URL"
        value = local.public_url
      }
      env {
        name  = "TANDA_CLIENT_ID"
        value = var.tanda_client_id
      }
      env {
        name  = "TANDA_URL"
        value = var.tanda_url
      }
      dynamic "env" {
        for_each = { TANDA_CLIENT_SECRET = "tanda-client-secret", SEAL_KEY = "tanda-mcp-seal-key" }
        content {
          name = env.key
          value_source {
            secret_key_ref {
              secret  = google_secret_manager_secret.this[env.value].secret_id
              version = "latest"
            }
          }
        }
      }
    }
  }
  depends_on = [google_secret_manager_secret_iam_member.run, google_secret_manager_secret_version.this]
}

resource "google_cloud_run_v2_service_iam_member" "public" {
  name     = google_cloud_run_v2_service.this.name
  location = var.region
  role     = "roles/run.invoker"
  member   = "allUsers"
}
