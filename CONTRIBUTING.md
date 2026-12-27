# Contributing packages to Spectrum

Thank you for contributing to the Hertz package ecosystem.

## Before submitting

- The package must have a public source repository.
- The package name must be unique after Python-style normalization: lowercase and treat runs of hyphens, underscores and periods as equivalent.
- The release must be versioned using PEP 440.
- The release artifact must be downloadable without authentication over HTTPS.
- The artifact must have a SHA-256 digest.
- The package must state its Hertz compatibility level honestly.
- Do not claim CPython or PyPI compatibility unless it has been tested independently.

## Add a package

Create:

```text
packages/<normalized-package-name>/
├── package.json
└── versions.json
```

Use the schemas in `schema/` and the sample in `examples/spectrum-example/`.

### package.json

The manifest describes the current release and points to its source and documentation. Required fields include `name`, `description`, `version`, `repository`, `license`, `authors`, `runtime.hertz`, `compatibility.status`, `distribution`, and `keywords`.

The distribution type is currently `source-archive` or `hertz-bundle`. A Python wheel must not be relabeled as a Hertz bundle.

### versions.json

This records releases. Existing published version entries are immutable. Add a new entry for a new release; do not change an existing artifact URL or digest. To withdraw a release, set `yanked` to `true` with a reason.

## Validate locally

Python 3.10+ is required.

```bash
python -m pip install -r requirements.txt
python scripts/validate_packages.py
python scripts/generate_index.py --check
```

Use `--skip-artifact-check` for offline schema development only.

## Pull request review

The automated workflow is a first-pass validator, not an approval. Maintainers also review package provenance, source ownership, license, artifact content, compatibility evidence and suspicious install-time behavior.

Pull requests from forks run with read-only permissions and must not receive secrets or write tokens.

## Release policy

- Never overwrite a published artifact.
- Never reuse a version for different contents.
- Keep old release records.
- Yank rather than delete a release.
- Publish a new version for corrections.
- Keep package metadata and release history consistent.

## Package ownership

A repository maintainer submitting a package must be authorized to publish it. Ownership changes require maintainer review and evidence from the existing owner where possible.

## Questions and security

Open a discussion or issue for questions. Security reports should use GitHub's private vulnerability reporting, not a public issue.
