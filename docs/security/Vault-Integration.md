> **INTERNAL OPERATIONS — VAULT AND SECRET-PATH CONFIGURATION** This material contains internal operational, research, or simulation content. Keep it in the private repository; do not publish it through the public site or a public repository.

# Vault integration ownership

This repository's old reusable Vault workflow has been retired. It had no callers, included a GitHub Secrets fallback, and its "rotation check" only printed a schedule; it did not rotate credentials.

## Source of truth

The active OIDC-authenticated Vault workflow and scheduled Shadow313 API-key/database credential rotation are maintained in [piyyy314/Shadow313-Nexus](https://github.com/piyyy314/Shadow313-Nexus/blob/master/.github/workflows/vault-secrets.yml). That workflow uses GitHub Actions OIDC, short-lived Vault tokens, bounded key overlap, and does not use a static Vault token or GitHub Secrets fallback.

Do not reuse the main repository's Vault role for this repository unless the Vault JWT role is explicitly bound to this repository's subject. Prefer a separate, least-privilege role and secret path.

## Runtime secret access

`SecretsValidator` can read Vault KV v2 values when the runtime receives:

- `VAULT_ADDR`: an HTTPS Vault endpoint.
- `VAULT_TOKEN`: a short-lived token issued by Vault Agent or a workload-identity integration.

The validator rejects non-HTTPS Vault addresses and does not follow redirects, preventing the Vault token from being forwarded to another host. Never place a long-lived Vault token or application credential in source control, a `.env` file committed to Git, or a GitHub Actions secret.

This repository provides rotation-policy metadata and runtime validation only. Its `auto_rotate` flags are disabled because it has no active rotation controller. Do not interpret a recommended rotation interval as evidence that a credential is automatically rotated.

## Operational requirements

1. Configure a workload identity/Vault Agent integration that issues short-lived tokens to the running service.
2. Grant read access only to the specific `secret/data/shadow313/...` paths required by the service.
3. Monitor Vault audit logs and token lease/renewal failures.
4. Use the central Shadow313-Nexus rotation workflow for Shadow313-owned API-key and database rotation, or implement a repository-specific OIDC workflow with its own narrowly scoped Vault role before claiming automation.
