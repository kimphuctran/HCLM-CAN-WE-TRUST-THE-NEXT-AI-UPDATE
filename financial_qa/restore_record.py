#!/usr/bin/env python3
"""Verify and restore the complete frozen financial QA record using Python 3.10+."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
CHUNK_SIZE = 1024 * 1024


def digest(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            result.update(chunk)
    return result.hexdigest()


def safe_path(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if not name or path.is_absolute() or ".." in path.parts or "\\" in name or path.as_posix() != name:
        raise ValueError(f"Unsafe archive path: {name!r}")
    return path


def restore(destination: Path, verify_only: bool = False) -> dict:
    metadata = json.loads((HERE / "frozen_record/archive_manifest.json").read_text(encoding="utf-8"))
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    if metadata["experiment_file_count"] != 141:
        raise ValueError("Expected the complete 141-file frozen experiment.")
    part_names = [item["path"] for item in metadata["parts"]]
    if len(set(part_names)) != len(part_names):
        raise ValueError("Duplicate archive part names.")
    with tempfile.TemporaryDirectory(prefix=".restore-record-", dir=destination) as working:
        temporary = Path(working)
        assembled = temporary / "record.zip"
        archive_digest = hashlib.sha256()
        archive_size = 0
        with assembled.open("wb") as output:
            for item in metadata["parts"]:
                safe_path(item["path"])
                part = HERE / item["path"]
                if part.is_symlink() or not part.is_file() or not part.resolve().is_relative_to(HERE):
                    raise ValueError(f"Missing or unsafe archive part: {item['path']}")
                part_digest = hashlib.sha256()
                part_size = 0
                with part.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
                        output.write(chunk)
                        part_digest.update(chunk)
                        archive_digest.update(chunk)
                        part_size += len(chunk)
                        archive_size += len(chunk)
                if part_size != item["size_bytes"] or part_digest.hexdigest() != item["sha256"]:
                    raise ValueError(f"Archive part checksum mismatch: {item['path']}")
        if archive_size != metadata["archive_size_bytes"] or archive_digest.hexdigest() != metadata["archive_sha256"]:
            raise ValueError("Assembled archive checksum mismatch.")
        staging = temporary / "verified"
        with zipfile.ZipFile(assembled) as archive:
            manifest_bytes = archive.read("MANIFEST.json")
            if hashlib.sha256(manifest_bytes).hexdigest() != metadata["record_manifest_sha256"]:
                raise ValueError("Embedded record manifest checksum mismatch.")
            manifest = json.loads(manifest_bytes)
            if manifest["original_manifest_sha256"] != metadata["original_manifest_sha256"]:
                raise ValueError("Original source manifest identifier mismatch.")
            records = manifest["files"]
            expected_names = {item["path"] for item in records} | {"MANIFEST.json"}
            if len(records) != 141 or len(expected_names) != 142:
                raise ValueError("Invalid frozen record file count.")
            if len(archive.namelist()) != len(expected_names) or set(archive.namelist()) != expected_names:
                raise ValueError("Archive contains missing, duplicate or unexpected files.")
            for item in records:
                path = safe_path(item["path"])
                if not item["path"].startswith("experiment/"):
                    raise ValueError("Frozen files must remain beneath experiment/.")
                info = archive.getinfo(item["path"])
                if info.is_dir() or ((info.external_attr >> 16) & 0o170000) == 0o120000:
                    raise ValueError("Directories and symbolic links are not record files.")
                if info.file_size != item["size_bytes"]:
                    raise ValueError(f"Unexpected file size: {item['path']}")
                target = staging.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                file_digest = hashlib.sha256()
                file_size = 0
                with archive.open(info) as source, target.open("wb") as output:
                    for chunk in iter(lambda: source.read(CHUNK_SIZE), b""):
                        file_digest.update(chunk)
                        file_size += len(chunk)
                        output.write(chunk)
                if file_size != item["size_bytes"] or file_digest.hexdigest() != item["sha256"]:
                    raise ValueError(f"Frozen file checksum mismatch: {item['path']}")
        # Validate all existing files before installing any missing file.
        existing = []
        missing = []
        for item in records:
            target = destination / item["path"]
            for parent in (target, *target.parents):
                if parent == destination:
                    break
                if parent.is_symlink():
                    raise ValueError(f"Refusing a symbolic-link destination: {item['path']}")
            if target.exists():
                if not target.is_file() or target.stat().st_size != item["size_bytes"] or digest(target) != item["sha256"]:
                    raise ValueError(f"Existing file differs; use a clean destination: {item['path']}")
                existing.append(item)
            else:
                missing.append(item)
        if not verify_only:
            for item in missing:
                target = destination / item["path"]
                target.parent.mkdir(parents=True, exist_ok=True)
                # The verified staging directory is on the destination filesystem.
                # Linking is atomic and refuses to replace a newly created file.
                os.link(staging / item["path"], target)
        return {
            "status": "verified" if verify_only else "restored",
            "destination": str(destination),
            "archive_sha256": metadata["archive_sha256"],
            "verified_experiment_files": len(records),
            "existing_identical_files": len(existing),
            "files_installed": 0 if verify_only else len(missing),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=HERE, help="Root under which experiment/ is restored; defaults to this study directory.")
    parser.add_argument("--verify-only", action="store_true", help="Verify archive and existing files without installing missing files.")
    arguments = parser.parse_args()
    print(json.dumps(restore(arguments.destination, arguments.verify_only), indent=2))
