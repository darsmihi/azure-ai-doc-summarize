output "resource_group_name" {
  description = "Provisioned Resource Group name"
  value       = azurerm_resource_group.rg.name
}

output "acr_login_server" {
  description = "Azure Container Registry login server URL"
  value       = azurerm_container_registry.acr.login_server
}

output "key_vault_name" {
  description = "Azure Key Vault name storing application secrets"
  value       = azurerm_key_vault.kv.name
}

output "container_app_name" {
  description = "Azure Container App name"
  value       = azurerm_container_app.app.name
}

output "live_app_url" {
  description = "Public HTTPS Swagger UI endpoint"
  value       = "https://${azurerm_container_app.app.ingress[0].fqdn}/docs"
}
