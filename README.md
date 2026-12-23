# Zero-Trust Serverless AI Document Summarizer on Azure

A production-grade, containerized AI microservice built with FastAPI and Google Gemini, provisioned entirely via modular Terraform (IaC), secured with a Zero-Trust Managed Identity architecture, and continuously deployed through GitHub Actions.

Architecture Flow (check the diagram attached "Architecture_Flow.png")

## Key Engineering & Security Highlights

### • Zero-Trust Security (Zero Static Passwords):
	• Disabled Azure Container Registry admin credentials (admin_enabled = false); Azure Container Apps pulls container images passwordlessly via a User-Assigned Managed Identity assigned the AcrPull RBAC role.
	• Stored GEMINI_API_KEY inside Azure Key Vault (RBAC authorization mode) and mounted it at runtime using the Key Vault Secrets User role—eliminating plain-text secrets in Git, Docker layers, and Terraform state.
### • FinOps & Serverless Auto-Scaling:
	• Deployed on Azure Container Apps with KEDA HTTP scaling configured between 0 and 3 replicas (0.5 vCPU, 1Gi RAM), ensuring zero idle compute cost when no traffic is hitting the API.
### • Modular Infrastructure as Code (Terraform):
	• Separated infrastructure into provider.tf, variable.tf, main.tf, and output.tf with consistent resource tagging and sensitive = true variable protection.
### • Automated CI/CD Pipeline:
	• Every push to main triggers GitHub Actions to build a new Docker image tagged with the immutable github.sha, push it to ACR, and roll out a zero-downtime revision update.
### • Container Hygiene & Disk Safety:
	• Built on python:3.12-slim with optimized Docker layer caching and .dockerignore.
	• Enforced deterministic temporary file cleanup (tempfile + try/finally os.remove) in Python so uploaded PDFs never exhaust container ephemeral storage.

## Tech Stack

### Backend & AI
	Python 3.12, FastAPI, Uvicorn, PyPDF, Google GenAI SDK
### Containerization
	Docker (python:3.12-slim), Azure Container Registry (ACR)
### Cloud Compute
	Azure Container Apps (Serverless / KEDA Auto-Scaling)
### Security & Identity
	Azure Key Vault, User-Assigned Managed Identity, Azure RBAC
### Infrastructure as Code
	Terraform (azurerm ~> 4.0, random ~> 3.6)
### CI/CD & Observability
	GitHub Actions, Azure Log Analytics Workspace


## Repository Structure

├── .github/workflows/
│   └── deploy.yml          # GitHub Actions CI/CD workflow (Build, Push, Update)
├── terraform/
│   ├── provider.tf         # Terraform & AzureRM provider version constraints
│   ├── variable.tf         # Input variables & sensitive secret declarations
│   ├── main.tf             # Zero-Trust Azure infrastructure (ACR, KV, MI, ACA)
│   └── output.tf           # Live HTTPS endpoint & resource outputs
├── app.py                  # FastAPI endpoints & lifecycle temp-file handling
├── summarizer.py           # PDF text extraction & Gemini API integration
├── Dockerfile              # Multi-layer cached slim container definition
├── requirements.txt        # Pinned Python dependencies
└── .dockerignore           # Excludes local virtual environments, .env, & state


## Real-World Troubleshooting Solved

1. Azure Resource Provider Registration (MissingSubscriptionRegistration): Resolved 409 Conflict deployment errors on fresh Azure subscriptions by registering Microsoft.App and Microsoft.KeyVault providers prior to provisioning.
2. Container Image Bootstrap Ordering: Prevented initial Container App Failed provisioning states by targeting base registry and Key Vault creation first (terraform apply -target), pushing the initial image to ACR, and then deploying the Container App revision.
3. Git Repository Hygiene: Enforced strict .gitignore rules to block provider binaries (.terraform/) and local state files (*.tfstate) from entering version control.