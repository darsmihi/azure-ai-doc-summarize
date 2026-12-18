terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

provider "azurerm" {
  features {}
}

# Generates a random 4-digit number so your Azure names are globally unique
resource "random_integer" "suffix" {
  min = 1000
  max = 9999
}

resource "azurerm_resource_group" "rg" {
  name     = "rg-ai-summarizer-${random_integer.suffix.result}"
  location = "Central India"
}

# 2. Azure Container Registry (Private Docker image storage)
resource "azurerm_container_registry" "acr" {
  name                = "acraisummarizer${random_integer.suffix.result}"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  sku                 = "Basic"
  admin_enabled       = true
}

# 3. Log Analytics (Captures live app logs for debugging)
resource "azurerm_log_analytics_workspace" "logs" {
  name                = "law-ai-summarizer-${random_integer.suffix.result}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
}

# 4. Container App Environment (The serverless network boundary)
resource "azurerm_container_app_environment" "env" {
  name                       = "cae-ai-summarizer-${random_integer.suffix.result}"
  location                   = azurerm_resource_group.rg.location
  resource_group_name        = azurerm_resource_group.rg.name
  log_analytics_workspace_id = azurerm_log_analytics_workspace.logs.id
}

# Outputs so we can easily grab the ACR login server name later
output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}

output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}

output "environment_id" {
  value = azurerm_container_app_environment.env.id
}

variable "gemini_api_key" {
  type      = string
  sensitive = true
}

# 5. The Live Serverless Container App
resource "azurerm_container_app" "app" {
  name                         = "ca-ai-summarizer-${random_integer.suffix.result}"
  container_app_environment_id = azurerm_container_app_environment.env.id
  resource_group_name          = azurerm_resource_group.rg.name
  revision_mode                = "Single"

  secret {
    name  = "gemini-api-key"
    value = var.gemini_api_key
  }

  secret {
    name  = "acr-password"
    value = azurerm_container_registry.acr.admin_password
  }

  registry {
    server               = azurerm_container_registry.acr.login_server
    username             = azurerm_container_registry.acr.admin_username
    password_secret_name = "acr-password"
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
      name   = "ai-summarizer"
      image  = "${azurerm_container_registry.acr.login_server}/ai-summarizer:v1"
      cpu    = 0.5
      memory = "1Gi"

      env {
        name        = "GEMINI_API_KEY"
        secret_name = "gemini-api-key"
      }
      env {
        name  = "MODEL_NAME"
        value = "gemini-3.5-flash-lite"
      }
    }
  }
}
output "live_app_url" {
  value = "https://${azurerm_container_app.app.ingress[0].fqdn}/docs"
}
