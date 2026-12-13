variable "image" {
  description = "The public GHCR image for Notes API, tagged with a full Git commit SHA."
  type        = string
  # Lowercase owner and repository. Never :latest.
  default = "ghcr.io/d0nmir/donmir_notes_api:7b94bea1decae4bdbd8bd1d19d60db07d8efb86d"
}

variable "internal_port" {
  description = "The port my service listens on inside the container - the contract's PORT"
  type        = number
  default     = 8080
}

variable "host_port" {
  description = "The port on my laptop: http://localhost:<host_port>/healthz"
  type        = number
  default     = 18081
}

variable "restart_policy" {
  description = "What Docker does when my service exits: no, on-failure, always or unless-stopped"
  type        = string
  default     = "no"
}
