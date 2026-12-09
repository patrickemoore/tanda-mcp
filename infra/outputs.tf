output "mcp_url" {
  description = "Add this as a custom connector in Claude or ChatGPT."
  value       = "${local.public_url}/mcp"
}

output "tanda_redirect_uri" {
  description = "Set this as the redirect URI on your Tanda OAuth application."
  value       = "${local.public_url}/oauth/tanda/callback"
}
