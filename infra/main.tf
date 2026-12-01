# Project Dronacharya - Multi-Region Google Cloud Infrastructure (Terraform)
# Proprietary & Confidential - Copyright (c) 2026 David A. Flynn

terraform {
  required_version = ">= 1.7.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
  }
}

variable "project_id" {
  description = "Google Cloud Project ID for Project Dronacharya"
  type        = string
}

variable "regions" {
  description = "Multi-continent Cloud Run deployment regions (India HQ, Europe, Australia)"
  type        = list(string)
  default     = ["asia-south1", "europe-west1", "australia-southeast1"]
}

# 1. Enable Required Google Cloud APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "://googleapis.com",
    "://googleapis.com",
    "://googleapis.com",
    "://googleapis.com",
    "://googleapis.com",
    "://googleapis.com"
  ])
  project            = var.project_id
  service            = each.key
  disable_on_destroy = false
}

# 2. Cloud SQL PostgreSQL 16 Instance (Primary in India HQ asia-south1)
resource "google_sql_database_instance" "dronacharya_db" {
  name             = "dronacharya-pg16-primary"
  project          = var.project_id
  region           = "asia-south1"
  database_version = "POSTGRES_16"

  settings {
    tier              = "db-custom-2-7680"
    availability_type = "REGIONAL" # 99.95% High Availability SLA
    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
    }
  }

  deletion_protection = true
  depends_on          = [google_project_service.required_apis]
}

resource "google_sql_database" "core_db" {
  name     = "dronacharya"
  project  = var.project_id
  instance = google_sql_database_instance.dronacharya_db.name
}

# 3. Cloud Pub/Sub Topic for Automated WhatsApp & Gmail Workflows
resource "google_pubsub_topic" "lms_domain_events" {
  name       = "dronacharya-domain-events"
  project    = var.project_id
  depends_on = [google_project_service.required_apis]
}

# 4. Multi-Region Auto-Scaling Cloud Run Services
resource "google_cloud_run_v2_service" "backend_api" {
  for_each = toset(var.regions)
  name     = "dronacharya-api-${each.key}"
  location = each.key
  project  = var.project_id

  template {
    scaling {
      min_instance_count = 0 # Scales to zero when idle ($0 cost)
      max_instance_count = 500 # Elastic scaling for concurrent global exams
    }

    containers {
      image = "gcr.io/${var.project_id}/dronacharya-backend:latest"
      ports {
        container_port = 8080
      }
      env {
        name  = "GCP_REGION"
        value = each.key
      }
    }
  }

  depends_on = [google_project_service.required_apis]
}
