#!/usr/bin/env python3
"""Retain one bounded Android Flutter AOT intermediate, never a build directory."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess


ANDROID = {"armeabi-v7a": (1, 40), "arm64-v8a": (2, 183), "x86_64": (2, 62)}
MAX_BYTES = 256 * 1024 * 1024


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def validate_build_evidence(evidence: dict, revision: str, lock_sha: str, arch: str) -> None:
    identity = {key: os.environ[name] for key, name in (
        ("repository", "GITHUB_REPOSITORY"), ("runId", "GITHUB_RUN_ID"),
        ("runAttempt", "GITHUB_RUN_ATTEMPT"),
    )}
    if (evidence.get("built") is not True or evidence.get("platform") != "android"
            or evidence.get("sourceCommit") != revision
            or evidence.get("inputLockSha256") != lock_sha
            or evidence.get("architecture") != arch
            or any(evidence.get("github", {}).get(key) != value for key, value in identity.items())):
        raise RuntimeError("Flutter intermediate evidence differs from this platform, revision, lock or GitHub run identity")


def main() -> None:
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("Flutter intermediate collection requires a GitHub-hosted runner")
    arch = os.environ["QFLI_ARCH"]
    if os.environ.get("QFLI_PLATFORM") != "android" or arch not in ANDROID:
        raise RuntimeError("Only explicitly selected Android AOT intermediates are supported")
    root = Path(__file__).resolve().parents[2]
    relative = Path("build/app/intermediates/flutter/release") / arch / "app.so"
    source = root / relative
    if source.is_symlink() or not source.is_file() or source.resolve() != root / relative:
        raise RuntimeError("Expected a regular, non-symlink Flutter AOT intermediate")
    size = source.stat().st_size
    if not 64 <= size <= MAX_BYTES:
        raise RuntimeError("Flutter AOT intermediate is empty or exceeds the 256 MiB limit")
    with source.open("rb") as stream:
        header = stream.read(64)
    elf_class, machine = ANDROID[arch]
    if header[:6] != bytes((0x7F, 69, 76, 70, elf_class, 1)) or struct.unpack_from("<HH", header, 16) != (3, machine):
        raise RuntimeError("Flutter intermediate architecture does not match this job")
    lock_path = Path(os.environ["QFLI_APP_INPUTS_LOCK"])
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    if lock["core"].get("migrationFinal") is not False:
        raise RuntimeError("Final core migration is not accepted")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    if revision != os.environ["GITHUB_SHA"]:
        raise RuntimeError("Flutter intermediate checkout differs from the workflow event revision")
    evidence = json.loads((root / f"build/app-artifacts/app-android-{arch}/manifest.json").read_text(encoding="utf-8"))
    validate_build_evidence(evidence, revision, sha256(lock_path), arch)
    output = Path(os.environ["RUNNER_TEMP"]).resolve() / f"flutter-intermediate-android-{arch}"
    output.mkdir(exist_ok=False)
    target = output / "app.so"
    shutil.copyfile(source, target)
    report = {
        "format": 1, "kind": "Flutter release AOT intermediate, not an installable application",
        "sourceCommit": revision, "core": lock["core"], "flutter": lock["flutter"],
        "platform": "android", "architecture": arch, "target": "lib/main.dart",
        "runId": os.environ["GITHUB_RUN_ID"], "runAttempt": os.environ["GITHUB_RUN_ATTEMPT"],
        "inputLockSha256": sha256(lock_path), "maxBytes": MAX_BYTES,
        "files": [{"path": "app.so", "source": relative.as_posix(), "size": size, "sha256": sha256(target)}],
        "checksNotRun": ["device execution", "application installation"],
    }
    manifest = output / "manifest.json"
    manifest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (output / "SHA256SUMS").write_text("".join(f"{sha256(path)}  {path.name}\n" for path in (target, manifest)), encoding="utf-8")
    if {path.name for path in output.iterdir()} != {"app.so", "manifest.json", "SHA256SUMS"}:
        raise RuntimeError("Unexpected Flutter intermediate output; upload refused")
    print(f"Selected Flutter intermediate: {relative.as_posix()} ({size} bytes)")


if __name__ == "__main__":
    main()
