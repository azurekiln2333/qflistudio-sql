#!/usr/bin/env python3
"""Package only reviewed native build sources, and inspect every archive member.

Run on GitHub-hosted runners only. Upstream MySQL/OpenSSL source archives are
verified and uploaded alongside this repository source archive by native-build.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile


# Exact files, never directory recursion or glob expansion. Keep all scripts,
# patches, headers and source files reached by the three native producer jobs.
SOURCE_FILES = (
    "LICENSE",
    ".github/workflows/native-build.yml",
    "native/CI.md",
    "native/README.md",
    "native/SQLITE_PLATFORMS.md",
    "native/CMakeLists.txt",
    "native/runtime/CMakeLists.txt",
    "native/third_party/sqlite/sqlite3.c",
    "native/third_party/sqlite/sqlite3.h",
    "native/third_party/sqlite/sqlite3ext.h",
    "native/src/qfli_sql_bridge.c",
    "native/src/qfli_sql_bridge.h",
    "native/src/qfli_mysql_client.cpp",
    "native/src/qfli_mysql_client.h",
    "native/src/qfli_mysql_ffi.cpp",
    "native/src/qfli_mysql_ffi.h",
    "native/src/qfli_mysql_unavailable.cpp",
    "native/mysql/README.md",
    "native/mysql/build-host-tools.sh",
    "native/mysql/build-mysql-ohos.sh",
    "native/mysql/build-openssl-ohos.sh",
    "native/mysql/prepare-source.sh",
    "native/mysql/openssl-link-smoke.c",
    "native/mysql/ohos-targets.cmake",
    "native/mysql/ohos-toolchain.cmake",
    "native/mysql/package-runtime.cmake",
    "native/mysql/patches/0001-ohos-platform.patch",
    "native/mysql/qfli_mysql_host.cpp",
    "native/mysql/qfli_mysql_host.h",
    "native/mysql/qfli_mysql_launcher.cpp",
    "native/mysql/qfli_mysql_server.cpp",
    "native/mysql/qfli_mysql_server.map",
    "native/mysql/qfli_mysql_server_proto.cpp",
    "native/mysql/qfli_mysql_server_proto.map",
    "native/mysql/qfli_mysql_stdio_protocol.h",
    "native/mysql/desktop/launcher.cpp",
    "native/mysql/android/README.md",
    "native/mysql/android/0001-android-platform.patch",
    "native/mysql/android/0002-android-types.patch",
    "native/mysql/android/android-targets.cmake",
    "native/mysql/android/android-toolchain.cmake",
    "native/mysql/android/build-openssl.sh",
    "native/mysql/android/configure.sh",
    "native/mysql/android/export-runtime.sh",
    "native/mysql/android/stage.ps1",
    "ohos/entry/src/main/cpp/qfli_mysql_napi.cpp",
    "ohos/entry/src/main/cpp/qfli_mysql_proto_probe.cpp",
    "ohos/entry/src/main/cpp/qfli_mysql_proto_probe.h",
    "ohos/entry/src/main/cpp/qfli_sql_napi.cpp",
    "ohos/entry/src/main/cpp/qfli_sql_validation.cpp",
    "ohos/entry/src/main/cpp/qfli_sql_validation.h",
    "tool/ci/audit_android_native.sh",
    "tool/ci/audit_ohos_native.sh",
    "tool/ci/build_android_native.sh",
    "tool/ci/build-ios-sqlite.sh",
    "tool/ci/package_native.py",
    "tool/ci/package_native_sources.py",
)
FORBIDDEN_PARTS = {
    ".git", ".trellis", ".dart_tool", ".gradle", ".cxx", ".hvigor", ".ohpm",
    "build", "builds", "logs", "device-logs", "node_modules", "oh_modules",
    "signing", "credentials", "secrets", "runtime-state",
}
FORBIDDEN_NAME = re.compile(
    r"(?:build-profile\.json5|local\.properties|\.env(?:\..*)?|id_rsa|id_ed25519|"
    r".*\.(?:log|pem|key|p12|pfx|jks|keystore|cer|crt|hap|apk|zip|so|a|o))$",
    re.IGNORECASE,
)


def check_name(name: str) -> None:
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or "\\" in name or ".." in path.parts
            or any(part.lower() in FORBIDDEN_PARTS for part in path.parts)
            or FORBIDDEN_NAME.fullmatch(path.name)):
        raise RuntimeError("Forbidden source archive member; upload refused")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("Native source packaging requires a GitHub-hosted runner")
    root = Path(__file__).resolve().parents[2]
    output = args.output.resolve()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve()
    if not output.is_relative_to(temporary) or output.exists():
        raise RuntimeError("Use a fresh source archive path inside RUNNER_TEMP")
    allowed = set(SOURCE_FILES)
    if len(allowed) != len(SOURCE_FILES):
        raise RuntimeError("Duplicate source allowlist entry")
    for name in allowed:
        check_name(name)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    if commit != os.environ["GITHUB_SHA"]:
        raise RuntimeError("Source checkout differs from the workflow event revision")
    tree = subprocess.check_output(["git", "ls-tree", "-rz", "HEAD", "--", *SOURCE_FILES], cwd=root)
    tracked = set()
    for record in tree.split(b"\0"):
        if not record:
            continue
        metadata, raw_name = record.split(b"\t", 1)
        mode, kind, _ = metadata.split()
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            raise RuntimeError("Source allowlist contains a link or non-file; upload refused")
        tracked.add(raw_name.decode("utf-8"))
    if tracked != allowed:
        raise RuntimeError("Native source allowlist differs from tracked files; upload refused")
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "archive", "--format=tar.gz", f"--output={output}", "HEAD", "--", *SOURCE_FILES], cwd=root, check=True)
    directories = {str(parent) for name in allowed for parent in PurePosixPath(name).parents if str(parent) != "."}
    seen = set()
    files = {}
    with tarfile.open(output, "r:gz") as archive:
        for member in archive:
            name = member.name.rstrip("/")
            check_name(name)
            if name in seen:
                raise RuntimeError("Duplicate source archive member; upload refused")
            seen.add(name)
            if member.isdir() and name in directories:
                continue
            if not member.isfile() or name not in allowed:
                raise RuntimeError("Unapproved source archive member; upload refused")
            stream = archive.extractfile(member)
            if stream is None:
                raise RuntimeError("Cannot inspect native source archive member")
            files[name] = {"size": member.size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}
    if set(files) != allowed:
        raise RuntimeError("Native source archive is incomplete; upload refused")
    report = {"commit": commit, "allowlistVersion": 1, "memberCount": len(files), "files": files,
              "checks": ["exact tracked regular-file allowlist", "every tar member inspected", "no signing profiles, credentials, keys, device logs, Trellis state or build outputs"]}
    output.with_name("source-members.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Native source archive passed exact allowlist and exclusion checks: {len(files)} files")


if __name__ == "__main__":
    main()
