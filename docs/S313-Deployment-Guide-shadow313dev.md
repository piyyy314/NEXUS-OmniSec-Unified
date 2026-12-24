# Shadow313 NEXUS — Deployment and Hosting Guide

This guide reflects the current hosting decisions. It replaces earlier setup
instructions that proposed Netlify, duplicate hosting, or buying domains that
are already owned and connected.

## 1. Approved architecture

| Component | Platform | Responsibility | Current state |
|---|---|---|---|
| Source and CI | GitHub | Code, pull requests, tests, security checks | In use |
| Public website | Cloudflare Pages | Static-site build, previews, production hosting | In use |
| `shadow313.com` DNS | Cloudflare | DNS zone and records | In use |
| `shadow313.dev` DNS | Cloudflare | Authoritative DNS and records | In use |
| Backend | Hetzner | Planned API and service host | Pending purchase and provisioning |

Render, Netlify, and Railway are intentionally excluded. Do not create
additional hosting projects for these providers.

## 2. Domains and DNS

Both apex domains are attached to the Cloudflare Pages project `shadow313-nexus`:

- `https://shadow313.com`
- `https://shadow313.dev`

The `www.shadow313.com` and `www.shadow313.dev` hostnames are configured as
permanent redirects to their matching apex hostnames.

DNS ownership is split by domain:

- Manage `shadow313.com` records in the Cloudflare zone.
- Manage `shadow313.dev` records in its Cloudflare zone.
- Use the active Cloudflare Pages custom-domain configuration as the source of truth; do not copy old targets from archived instructions.
- Do not change MX, SPF, DKIM, DMARC, or other mail records as part of website
  deployment.

## 3. Cloudflare Pages website deployment

The Cloudflare Pages project builds the static website with:

```bash
node scripts/build-public-site.cjs --cloudflare-pages
```

The configured output directory is `public-site/`. The build script publishes
the explicit allowlist in `site/public-files.json`; the repository itself is
not served as a web root.

For a change:

1. Create a focused GitHub branch and pull request.
2. The `deploy.yml` workflow runs its `quality` job on pushes to `master`
   and on pull requests targeting `master`. This validates routes, HTML,
   configuration, and the repository's deployment-safety tests.
3. Pull-request and push events do **not** deploy a preview or production site.
   Cloudflare Pages previews and production deployments are handled by the connected Pages project.
4. After required CI, security checks, and reviews pass, inspect the changes
   and merge the pull request.
5. Cloudflare Pages creates branch previews from connected GitHub commits.
6. Production deployments are created from the configured `master` branch.
7. Confirm the Cloudflare Pages deployment reaches a successful deploy stage, then test all four custom domains over HTTPS.

A successful quality-check job with a skipped deployment job is not a
production deployment. Snyk or another external quota error must be reported
as externally blocked, not represented as a successful security scan.

## 4. Backend deployment — Hetzner (planned)

The backend has not yet been deployed as a hosted service. The Hetzner server
will be purchased and configured separately from the Cloudflare Pages static frontend.

Before creating a public API DNS record:

1. Choose server resources based on measured API, database, worker, and storage
   requirements rather than relying on an old example size or price.
2. Add an SSH public key and restrict administrative access.
3. Apply OS updates, firewall policy, SSH hardening, and automatic security
   updates.
4. Decide whether PostgreSQL and application services run in Docker or as
   managed host services; define persistent volumes and backup retention.
5. Configure secrets outside Git and restrict service-to-service access.
6. Deploy the API and workers, then verify health, logs, TLS, and restart behavior.
7. Test database backup restoration and server recovery.
8. Configure the Cloudflare Pages Function to use a verified backend URL and server-side API credentials only after a separate hosting decision.
9. Add the API hostname to Cloudflare only after the backend is hardened and
   listening on the intended interface.

The `infra/hetzner/` directory is archived planning material and is not an approved provisioning target.

## 5. Release verification

For each production release, record:

- Git commit SHA and merged pull request.
- Required GitHub Actions conclusions.
- Cloudflare Pages deployment URL and successful build/deploy stages.
- HTTPS checks for both apex domains and both `www` redirects.
- Static route and 404 behavior.
- Backend health only after a real backend is provisioned.
- Known external CI provider blocks.

Useful links:

- [GitHub repository](https://github.com/piyyy314/Shadow313-Nexus)
- [GitHub Actions](https://github.com/piyyy314/Shadow313-Nexus/actions)
- [Cloudflare dashboard](https://dash.cloudflare.com/)
- [Hetzner Cloud Console](https://console.hetzner.cloud/)

## 6. Explicit non-goals

- No Netlify mirror or backup deployment.
- No Render service.
- No Railway backend.
- No second static hosting platform.
- No claim that the Hetzner API is online before provisioning and verification.
