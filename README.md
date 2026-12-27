# Hertz Spectrum Packages

The community package index for the [Hertz programming language](https://github.com/hertz-language/hertz).

Spectrum is initially a **GitHub-native, static registry**. Package metadata is maintained in this repository, package source remains in its upstream repository, and versioned distribution artifacts are attached to immutable GitHub Releases. A generated JSON index is consumed by the Spectrum website and the `hz` CLI.

> **Compatibility policy:** Hertz targets Python-compatible source syntax, but it is not CPython and does not execute arbitrary CPython packages. A package must explicitly document and demonstrate compatibility with the Hertz compiler/runtime. A PyPI package or CPython wheel is not automatically a Hertz package.

## Repository layout

```text
packages/
├── packages/                 # One directory per registered package
│   └── example/
│       ├── package.json       # Current package metadata
│       └── versions.json      # Immutable release history
├── schema/                    # JSON Schema contracts
├── index/                     # Generated registry indexes (do not edit)
├── scripts/                   # Validation and index generation
└── .github/
    ├── ISSUE_TEMPLATE/        # Community submission form
    └── workflows/             # CI and index generation
```

## Submit a package

1. Publish your package source in a public GitHub repository.
2. Create a versioned GitHub Release and attach its distributable archive.
3. Calculate the artifact's SHA-256 digest.
4. Fork this repository and add `packages/<normalized-name>/package.json` and `versions.json`.
5. Open a pull request. The validation workflow checks metadata, package identity, release artifact availability and digest.
6. A Spectrum maintainer reviews and merges the contribution. The index is regenerated automatically.

Alternatively, open a [package submission issue](https://github.com/hertz-language/packages/issues/new?template=submit-package.yml); an issue is a request for review, not publication.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the complete contract.

## Registry endpoints

- `https://raw.githubusercontent.com/hertz-language/packages/main/index/index.json`
- `https://raw.githubusercontent.com/hertz-language/packages/main/index/search.json`
- `https://raw.githubusercontent.com/hertz-language/packages/main/index/packages.json`

The public website will be hosted separately at `https://packages.hertzlang.org`.

## Compatibility levels

- `verified`: tested against a published Hertz release with reproducible evidence.
- `experimental`: an integration exists, but compatibility is incomplete or not guaranteed.
- `source-only`: source is indexed for discovery or migration; it is not installable as a verified Hertz package.

Registry presence is not an endorsement or a guarantee of safety.

## Governance and security

- Published versions and artifacts are immutable.
- Use a new version for every release.
- Withdraw a release by yanking it; do not silently replace or delete it.
- Never execute contributor-controlled code in a privileged pull-request workflow.
- Report vulnerabilities privately using [GitHub Security Advisories](https://github.com/hertz-language/packages/security/advisories/new).

The registry schema and GitHub-based contribution workflow are the initial MVP. It does not yet claim compatibility with the full PyPI Simple API or arbitrary Python packages.
