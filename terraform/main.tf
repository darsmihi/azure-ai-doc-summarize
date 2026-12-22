data "azurerm_client_config" "current" {}

# Generates a random 4-digit number so your Azure names are globally unique
resource "random_integer" "suffix" {
  min = 1000
  max = 9999
}

locals {
  suffix     = random_integer.suffix.result
  clean_name = replace(var.project_name, "-", "")
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "Terraform"
    Security    = "ZeroTrust-ManagedIdentity"
  }
}

# 1. Resource Group
resource "azurerm_resource_group" "rg" {
  name     = "rg-${var.project_name}-${local.suffix}"
  location = var.location
  tags     = local.common_tags
}

# 2. User-Assigned Managed Identity (Zero-Trust App Identity)
resource "azurerm_user_assigned_identity" "app_id" {
  name                = "id-${var.project_name}-${local.suffix}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  tags                = local.common_tags
}


# 2. Azure Container Registry (Private Docker image storage)
resource "azurerm_container_registry" "acr" {
  name                = "acr${local.clean_name}${local.suffix}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "Basic"
  admin_enabled       = false
  tags                = local.common_tags
}

# Grant Container App Identity 'AcrPull' Role on ACR
resource "azurerm_role_assignment" "acr_pull" {
  scope                = azurerm_container_registry.acr.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.app_id.principal_id
}

# 4. Azure Key Vault (RBAC Authorization Mode)
resource "azurerm_key_vault" "kv" {
  name                       = "kv-${local.clean_name}-${local.suffix}"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
  purge_protection_enabled   = false
  tags                       = local.common_tags
}

# Grant Your Deployment User Permission to Write the Secret
resource "azurerm_role_assignment" "kv_deployer_admin" {
  scope                = azurerm_key_vault.kv.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id         = data.azurerm_client_config.current.object_id
}

# Grant Container App Identity Permission to Read Secrets
resource "azurerm_role_assignment" "kv_app_reader" {
  scope                = azurerm_key_vault.kv.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_user_assigned_identity.app_id.principal_id
}

# Store Gemini API Key in Key Vault
resource "azurerm_key_vault_secret" "gemini_key" {
  name         = "gemini-api-key"
  value        = var.gemini_api_key
  key_vault_id = azurerm_key_vault.kv.id

  depends_on = [azurerm_role_assignment.kv_deployer_admin]
}

# 5. Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "law-${var.project_name}-${local.suffix}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = local.common_tags
}

# 6. Container App Environment
resource "azurerm_container_app_environment" "env" {
  name                       = "cae-${var.project_name}-${local.suffix}"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
  tags                       = local.common_tags
}

resource "azurerm_container_app" "app" {
  name                         = "ca-${var.project_name}-${local.suffix}"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"
  tags                         = local.common_tags

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.app_id.id]
  }

  # Passwordless ACR Authentication via Managed Identity
  registry {
    server   = azurerm_container_registry.acr.login_server
    identity = azurerm_user_assigned_identity.app_id.id
  }

  # Direct Key Vault Secret Reference via Managed Identity
  secret {
    name                = "gemini-api-key"
    key_vault_secret_id = azurerm_key_vault_secret.gemini_key.versionless_id
    identity            = azurerm_user_assigned_identity.app_id.id
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = 0
    max_replicas = 3

    container {
      name   = var.project_name
      image  = "${azurerm_container_registry.acr.login_server}/${var.project_name}:${var.container_image_tag}"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name        = "GEMINI_API_KEY"
        secret_name = "gemini-api-key"
      }
      env {
        name  = "MODEL_NAME"
        value = var.gemini_model_name
      }
    }
  }

  depends_on = [
    azurerm_role_assignment.acr_pull,
    azurerm_role_assignment.kv_app_reader
  ]
}