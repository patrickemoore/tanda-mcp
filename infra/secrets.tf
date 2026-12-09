# Two secrets: the Tanda client secret (you provide) and the sealing key (generated here).
# Both values also live in the OpenTofu state, so keep the state private (see docs/deploy.md).

resource "random_bytes" "seal_key" {
  length = 32
}

locals {
  secrets = {
    tanda-client-secret = var.tanda_client_secret
    tanda-mcp-seal-key  = random_bytes.seal_key.base64
  }
}

resource "google_secret_manager_secret" "this" {
  for_each  = local.secrets
  secret_id = each.key
  replication {
    auto {}
  }
  depends_on = [google_project_service.apis]
}

resource "google_secret_manager_secret_version" "this" {
  for_each    = local.secrets
  secret      = google_secret_manager_secret.this[each.key].id
  secret_data = each.value
}

resource "google_secret_manager_secret_iam_member" "run" {
  for_each  = local.secrets
  secret_id = google_secret_manager_secret.this[each.key].id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.run.email}"
}
