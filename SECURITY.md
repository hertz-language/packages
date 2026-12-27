# Security policy

## Reporting a vulnerability

Do not publish exploit details or credentials in a public issue. Use [GitHub private vulnerability reporting](https://github.com/hertz-language/packages/security/advisories/new) for this repository.

## Registry security model

Spectrum is a static metadata registry. Package artifacts are hosted by their upstream GitHub Releases and are not executed by the registry.

- Pull-request workflows use read-only permissions.
- Untrusted pull-request code must never receive secrets or write tokens.
- Artifact downloads are limited to HTTPS URLs.
- Artifact SHA-256 digests are checked against downloaded bytes.
- Published versions are immutable; releases are yanked rather than silently replaced.
- Registry metadata is reviewed before merge.

A checksum confirms artifact integrity relative to registry metadata; it does not establish that an artifact is benign. Review maintainers, source code, licenses and release provenance before installing packages.
