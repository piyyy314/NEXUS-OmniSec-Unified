# Shadow313 NEXUS — Future Backend Hosting Evaluation

**Status: deferred. No server has been purchased or provisioned, and no remote backend provider has been selected.**

Cloudflare DNS and Pages serve the public static website. GitHub is the source-control and CI system. The Python FastAPI service, Ollama, Open WebUI, and local Nginx remain in the local Docker Compose environment. A public website deployment does not imply that the Python API is publicly hosted.

This directory contains historical provider-specific provisioning scripts and an evaluation plan. They are not an approved deployment procedure. Do not run them against a production account or server.

## Potential future responsibility

A separately approved remote host could run the authenticated Python API, background workers, and persistent database. The provider, region, service layout, API hostname, network boundaries, backups, and restore design remain undecided.

Hetzner may be evaluated as one candidate later, but it is not selected or approved. Do not create a server, transfer data, or point public DNS at it without a separate architecture decision and explicit authorization.

```text
Visitors
  |
Cloudflare DNS
  |
Cloudflare Pages — allowlisted static website
  |
  +---- backend-dependent routes remain unavailable
        until an authenticated remote API is approved

Local operator environment
  |
Docker Compose — Python API, Ollama, Open WebUI, local Nginx
```

## Files in this directory

| File | Current status |
|---|---|
| `create_vps.sh` | Historical candidate-provider automation; do not run |
| `bootstrap.sh` | Broad host bootstrap; requires a fresh security review |
| `provision.sh` | SSH/WireGuard-focused provisioning reference |
| `setup_wireguard_client.sh` | Workstation tunnel setup reference |

The scripts are not interchangeable. None is a validated production deployment. Review firewall changes, service exposure, secrets, persistence, and compatibility before any future use.

## Acceptance gates before selecting a remote backend

- [ ] Provider and region selected against measured workload and data-residency needs.
- [ ] Architecture decision approved, including trust boundaries and service ownership.
- [ ] SSH and administrative access verified without lockout risk.
- [ ] Default-deny firewall and private networking reviewed.
- [ ] Database persistence, encryption, backups, and restoration tested.
- [ ] Secrets injected at runtime and never committed.
- [ ] API authentication, authorization, rate limits, and request-size limits verified.
- [ ] TLS, health checks, monitoring, logs, and alerting verified.
- [ ] Public DNS changed only after acceptance checks pass.

Until every required gate is verified, backend hosting remains **pending**.
