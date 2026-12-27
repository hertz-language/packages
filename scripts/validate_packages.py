#!/usr/bin/env python3
"""Validate Spectrum package manifests and immutable release metadata."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests
from jsonschema import Draft202012Validator, FormatChecker
from packaging.version import InvalidVersion, Version

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ROOT / "packages"
SCHEMA = ROOT / "schema"
TIMEOUT = (10, 30)
MAX_ARTIFACT_BYTES = 512 * 1024 * 1024


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.relative_to(ROOT)}: {exc}") from exc


def validate_schema(data, schema_path: Path, label: str, errors: list[str]) -> None:
    validator = Draft202012Validator(
        load_json(schema_path), format_checker=FormatChecker()
    )
    for error in sorted(validator.iter_errors(data), key=lambda e: str(e.absolute_path)):
        location = ".".join(str(part) for part in error.absolute_path) or "<root>"
        errors.append(f"{label}: {location}: {error.message}")


def artifact_digest(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("artifact URL must use HTTPS")
    digest = hashlib.sha256()
    total = 0
    with requests.get(url, stream=True, timeout=TIMEOUT, allow_redirects=True) as response:
        response.raise_for_status()
        if urlparse(response.url).scheme != "https":
            raise ValueError("artifact redirected away from HTTPS")
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if not chunk:
                continue
            total += len(chunk)
            if total > MAX_ARTIFACT_BYTES:
                raise ValueError(f"artifact exceeds {MAX_ARTIFACT_BYTES} byte limit")
            digest.update(chunk)
    if total == 0:
        raise ValueError("artifact is empty")
    return digest.hexdigest()


def validate() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-artifact-check", action="store_true")
    args = parser.parse_args()
    errors: list[str] = []
    seen: dict[str, str] = {}
    count = 0

    # Git does not track empty directories; an empty registry is valid.
    PACKAGES.mkdir(parents=True, exist_ok=True)

    for package_dir in sorted(path for path in PACKAGES.iterdir() if path.is_dir()):
        manifest_path = package_dir / "package.json"
        versions_path = package_dir / "versions.json"
        if not manifest_path.is_file() or not versions_path.is_file():
            errors.append(f"{package_dir.name}: package.json and versions.json are both required")
            continue
        try:
            manifest = load_json(manifest_path)
            history = load_json(versions_path)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        label = str(manifest_path.relative_to(ROOT))
        validate_schema(manifest, SCHEMA / "package.schema.json", label, errors)
        validate_schema(history, SCHEMA / "versions.schema.json", str(versions_path.relative_to(ROOT)), errors)
        name = manifest.get("name")
        if not isinstance(name, str) or not name:
            continue
        normalized = normalize_name(name)
        if normalized != package_dir.name:
            errors.append(f"{label}: directory must be named {normalized!r}")
        if normalized in seen:
            errors.append(f"{label}: duplicate normalized name also used by {seen[normalized]}")
        seen[normalized] = label
        try:
            Version(str(manifest.get("version", "")))
        except InvalidVersion:
            errors.append(f"{label}: version is not valid PEP 440")
        if history.get("name") != name:
            errors.append(f"{versions_path.relative_to(ROOT)}: name differs from manifest")

        releases = history.get("versions", [])
        release_versions: set[str] = set()
        for release in releases if isinstance(releases, list) else []:
            version = str(release.get("version", ""))
            try:
                Version(version)
            except InvalidVersion:
                errors.append(f"{versions_path.relative_to(ROOT)}: invalid release version {version!r}")
                continue
            if version in release_versions:
                errors.append(f"{versions_path.relative_to(ROOT)}: duplicate release {version}")
            release_versions.add(version)
            if version == manifest.get("version") and release.get("distribution") != manifest.get("distribution"):
                errors.append(f"{label}: current distribution differs from release history")
        if manifest.get("version") not in release_versions:
            errors.append(f"{versions_path.relative_to(ROOT)}: current manifest version missing from history")

        distribution = manifest.get("distribution", {})
        if not args.skip_artifact_check and isinstance(distribution, dict):
            expected = str(distribution.get("sha256", "")).lower()
            url = distribution.get("url")
            if url and re.fullmatch(r"[0-9a-f]{64}", expected):
                try:
                    actual = artifact_digest(url)
                    if actual != expected:
                        errors.append(f"{label}: SHA-256 mismatch for {url}")
                except (requests.RequestException, ValueError) as exc:
                    errors.append(f"{label}: artifact check failed: {exc}")
        count += 1

    if errors:
        print("Spectrum validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1
    print(f"Spectrum validation passed: {count} package(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(validate())
