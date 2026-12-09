variable "project_id" {
  description = "A dedicated Google Cloud project for this server."
  type        = string
}

variable "billing_account" {
  description = "Billing account id (XXXXXX-XXXXXX-XXXXXX) linked to the project."
  type        = string
}

variable "region" {
  description = "Cloud Run region. us-central1, us-east1 and us-west1 have the always-free tier."
  type        = string
  default     = "us-central1"
}

variable "budget_amount" {
  description = "Monthly spend at which billing is detached from the project (hard stop)."
  type        = number
  default     = 1
}

variable "budget_currency" {
  description = "Currency of the billing account (a budget must use the account's currency)."
  type        = string
  default     = "USD"
}

variable "image" {
  description = "Image path under ghcr.io, pulled through Artifact Registry."
  type        = string
  default     = "patrickemoore/tanda-mcp:latest"
}

variable "tanda_client_id" {
  description = "Client id of your Tanda OAuth application."
  type        = string
}

variable "tanda_client_secret" {
  description = "Client secret of your Tanda OAuth application. Stored in Secret Manager."
  type        = string
  sensitive   = true
}

variable "tanda_url" {
  description = "Tanda web root for your region."
  type        = string
  default     = "https://my.tanda.co"
}
