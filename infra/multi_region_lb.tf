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
  type = string
}

variable "primary_region" {
  type    = string
  default = "asia-south1"
}

variable "container_image" {
  type = string
}

variable "regions" {
  type    = list(string)
  default = ["asia-south1", "us-central1", "europe-west1", "australia-southeast1"]
}

provider "google" {
  project = var.project_id
  region  = var.primary_region
}

resource "google_cloud_run_v2_service" "dronacharya_api" {
  for_each = toset(var.regions)
  name     = "dronacharya-api-${each.key}"
  location = each.key
  ingress  = "INGRESS_TRAFFIC_INTERNAL_LOAD_BALANCER"

  template {
    scaling {
      min_instance_count = each.key == var.primary_region ? 1 : 0
      max_instance_count = 50
    }
    containers {
      image = var.container_image
      ports {
        container_port = 8080
      }
    }
  }
}

resource "google_compute_region_network_endpoint_group" "run_neg" {
  for_each              = toset(var.regions)
  name                  = "dronacharya-neg-${each.key}"
  network_endpoint_type = "SERVERLESS"
  region                = each.key

  cloud_run {
    service = google_cloud_run_v2_service.dronacharya_api[each.key].name
  }
}

resource "google_compute_security_policy" "dronacharya_armor" {
  name = "dronacharya-global-waf"

  rule {
    action   = "allow"
    priority = 2147483647
    match {
      versioned_expr = "SRC_IPS_V1"
      config {
        src_ip_ranges = ["*"]
      }
    }
  }
}

resource "google_compute_backend_service" "dronacharya_backend" {
  name                  = "dronacharya-global-backend"
  protocol              = "HTTP"
  port_name             = "http"
  timeout_sec           = 30
  enable_cdn            = true
  security_policy       = google_compute_security_policy.dronacharya_armor.id
  load_balancing_scheme = "EXTERNAL_MANAGED"

  dynamic "backend" {
    for_each = google_compute_region_network_endpoint_group.run_neg
    content {
      group = backend.value.id
    }
  }
}

resource "google_compute_url_map" "dronacharya_url_map" {
  name            = "dronacharya-global-url-map"
  default_service = google_compute_backend_service.dronacharya_backend.id
}

resource "google_compute_target_http_proxy" "dronacharya_http_proxy" {
  name    = "dronacharya-http-proxy"
  url_map = google_compute_url_map.dronacharya_url_map.id
}

resource "google_compute_global_forwarding_rule" "dronacharya_global_fr" {
  name                  = "dronacharya-global-lb-rule"
  target                = google_compute_target_http_proxy.dronacharya_http_proxy.id
  port_range            = "80"
  load_balancing_scheme = "EXTERNAL_MANAGED"
}
