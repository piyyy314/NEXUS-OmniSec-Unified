# Security Policy

## Reporting a vulnerability

Do not open a public issue for a vulnerability. Use GitHub private
vulnerability reporting if it is enabled on this repository, or contact the
maintainer, Mohamad Matar (@piyyy314), through GitHub.

Note: there is currently no working `security@` mailbox for the project
domains (no MX records are configured), so do not rely on email to a
`security@` address until the maintainer confirms mail is configured.

## Scope and status

- This repository is private; visibility and any public exposure of its
  contents are the maintainer's decision.
- No external security certification (for example FedRAMP, CMMC, or SOC 2)
  is claimed. Capability claims should be read with the labelling policy in
  the README: verified (saved evidence tied to a commit),
  sandbox/laptop-observed, or target.
- The validation baseline is tracked in issue #58. Until GitHub Actions
  runs execute again (Shadow313-Nexus issue #320, same account billing
  blocker), CI results cannot prove tests pass.
- There is currently no root licence file in this repository; the licence
  choice is the maintainer's decision.
