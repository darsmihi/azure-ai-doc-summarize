variable "project_name" {
    description = "base name for all project resources"
    type = string
    default = "ai-summarizer"
}

variable "location" {
  description = "Azure region for deployment"
  type        = string
  default     = "Central India"
}

variable "environment" {
  description = "Deployment environment tag (dev, staging, prod)"
  type        = string
  default     = "prod"
}

variable "container_image_tag" {
  description = "Docker image tag to deploy"
  type        = string
  default     = "v1"
}

variable "gemini_model_name" {
  description = "Gemini model identifier"
  type        = string
  default     = "gemini-3.5-flash-lite"
}

variable "gemini_api_key" {
  description = "Gemini API key stored securely in Azure Key Vault"
  type        = string
  sensitive   = true
}