#!/usr/bin/env python3
"""Generate deterministic static indexes for Spectrum website and CLI."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from packaging.version import InvalidVersion, Version

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ROOT / "packages"
INDEX = ROOT / "index"


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_indexes() -> dict[str, dict]:
    # Git does not track empty directories; an empty registry is valid.
    PACKAGES.mkdir(parents=True, exist_ok=True)
    records = []
    for package_dir in sorted(path for path in PACKAGES.iterdir() if path.is_dir()):
        manifest_path = package_dir / "package.json"
        history_path = package_dir / "versions.json"
        if not manifest_path.exists() or not history_path.exists():
            continue
        manifest = read_json(manifest_path)
        history = read_json(history_path)
        available = []
        for release in history.get("versions", []):
            if release.get("yanked", False):
                continue
            try:
                available.append((Version(release["version"]), release))
            except (InvalidVersion, KeyError):
                continue
        latest = max(available, key=lambda item: item[0]) if available else None
        records.append({
            "name": manifest["name"],
            "normalized_name": normalize_name(manifest["name"]),
            "description": manifest["description"],
            "latest_version": str(latest[0]) if latest else None,
            "compatibility": manifest["compatibility"],
            "keywords": sorted(manifest.get("keywords", []), key=str.casefold),
            "manifest": f"packages/{package_dir.name}/package.json",
            "versions": f"packages/{package_dir.name}/versions.json",
            "repository": manifest["repository"],
        })
    records.sort(key=lambda item: item["normalized_name"])
    return {
        "index.json": {"registry": "spectrum", "schema_version": 1, "packages": records},
        "search.json": {
            "registry": "spectrum",
            "schema_version": 1,
            "packages": [{
                "name": item["name"],
                "normalized_name": item["normalized_name"],
                "description": item["description"],
                "version": item["latest_version"],
                "compatibility": item["compatibility"]["status"],
                "keywords": item["keywords"],
            } for item in records],
        },
        "packages.json": {
            "registry": "spectrum",
            "schema_version": 1,
            "package_names": [item["name"] for item in records],
        },
    }


def encode(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    INDEX.mkdir(parents=True, exist_ok=True)
    stale = []
    for filename, payload in build_indexes().items():
        path = INDEX / filename
        expected = encode(payload)
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                stale.append(filename)
        else:
            path.write_text(expected, encoding="utf-8")
    if stale:
        print("Generated index is stale: " + ", ".join(stale), file=sys.stderr)
        print("Run: python scripts/generate_index.py", file=sys.stderr)
        return 1
    print("Spectrum indexes are up to date." if args.check else "Generated Spectrum indexes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
