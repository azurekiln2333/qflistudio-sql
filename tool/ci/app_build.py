#!/usr/bin/env python3
"""GitHub-hosted, source-bound SQL application builds and real installer packages.

No command other than ``plan`` may run outside a GitHub-hosted runner. This
module has no import-time side effects; its regression tests run on GitHub only.
The resolved input lock is a candidate, not an automatically trusted replacement:
every input is checked again before it is consumed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import plistlib
import re
import shlex
import shutil
import stat
import struct
import subprocess
import sys
import tarfile
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

import ohos_app_pack

ROOT = Path(__file__).resolve().parents[2]
PLATFORMS = ("android", "ios", "ohos", "linux", "windows", "macos")
ANDROID_TARGETS = {"arm64-v8a": "android-arm64", "x86_64": "android-x64"}
ANDROID_APPLICATION_ID = "com.azurekiln.qfli.sqlab"
OHOS_BUNDLE_NAME = "com.azurekiln.qfli.sql"
OHOS_ENTRY_MODULE = "entry"
OHOS_ABI = "arm64-v8a"
OHOS_REQUIRED_LIBRARIES = (
    "libqfli_mysql.so", "libqfli_mysql_server.so", "libqfli_mysql_launcher.so",
    "libqfli_mysql_server_proto.so", "libqfli_sql.so", "libqfli_git.so", "libflutter.so", "libapp.so",
)
IOS_SQLITE_REQUIRED_EXPORTS = (
    "_qfli_sql_execute", "_qfli_sql_result_free", "_sqlite3_open_v2", "_sqlite3_close",
    "_sqlite3_busy_timeout", "_sqlite3_set_authorizer", "_sqlite3_prepare_v2", "_sqlite3_step",
    "_sqlite3_finalize", "_sqlite3_bind_parameter_count", "_sqlite3_bind_null", "_sqlite3_bind_text",
    "_sqlite3_column_count", "_sqlite3_column_name", "_sqlite3_column_type", "_sqlite3_column_text",
    "_sqlite3_column_bytes", "_sqlite3_changes", "_sqlite3_errmsg", "_sqlite3_libversion",
)
OHOS_PERMISSIONS = ("ohos.permission.INTERNET", "ohos.permission.READ_PASTEBOARD")
MACHINES = {"armeabi-v7a": (1, 40), "arm64-v8a": (2, 183), "arm64": (2, 183), "x86_64": (2, 62), "x64": (2, 62)}
SIGNING = {
    "android": "debug_key_for_testing_not_store_release",
    "ios": "unsigned_requires_signing_before_device_installation",
    "ohos": "unsigned_requires_signing_before_device_installation",
    "windows": "unsigned_installer_and_executables",
    "linux": "unsigned_debian_package",
    "macos": "ad_hoc_application_not_notarized_unsigned_dmg",
}
PACKAGE_SUFFIXES = {"android": ".apk", "ohos": ".hap", "ios": ".xcarchive.zip", "windows": "-setup.exe", "linux": ".deb", "macos": ".dmg"}
PROTECTED_DIFF_MAX_BYTES = 256 * 1024
APPLE_INTEGRATION_FILE_MAX_BYTES = 64 * 1024
APPLE_INTEGRATION_TEXT_FILES = (
    "ios/Podfile",
    "ios/Podfile.lock",
    "ios/Runner.xcworkspace/contents.xcworkspacedata",
    "ios/Flutter/Debug.xcconfig",
    "ios/Flutter/Release.xcconfig",
    "macos/Podfile",
    "macos/Podfile.lock",
    "macos/Runner.xcworkspace/contents.xcworkspacedata",
    "macos/Flutter/Flutter-Debug.xcconfig",
    "macos/Flutter/Flutter-Release.xcconfig",
)
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


def plan(platform="all"):
    platform = platform or "all"
    if platform not in ("all", *PLATFORMS):
        raise ValueError(f"Unknown platform: {platform}")
    rows = [("android", abi, "ubuntu-24.04") for abi in ANDROID_TARGETS]
    rows += [("ios", "arm64", "macos-15"), ("ohos", "arm64", "ubuntu-24.04"),
             ("linux", "x64", "ubuntu-24.04"), ("windows", "x64", "windows-2025"),
             ("macos", "arm64", "macos-15"), ("macos", "x64", "macos-15-intel")]
    return {"include": [{"platform": p, "arch": a, "runner": r, "artifact": f"app-{p}-{a}"}
                        for p, a, r in rows if platform == "all" or p == platform]}


def require_runner():
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("Application builds, downloads, staging and packaging require a GitHub-hosted Actions runner; local execution is forbidden")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_lock(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("format") != 1:
        raise ValueError("Unsupported application input lock format")
    for key in ("core", "flutter"):
        if not HEX40.fullmatch(str(value.get(key, {}).get("commit", ""))):
            raise ValueError(f"Missing pinned {key} commit")
    flutter = value["flutter"]
    for key in ("engine", "ohosEngine"):
        if not HEX40.fullmatch(str(flutter.get(key, ""))):
            raise ValueError(f"Missing Flutter {key} revision")
    if not HEX40.fullmatch(str(flutter.get("tooling", {}).get("ref", ""))):
        raise ValueError("Missing Flutter tooling dependency revision")
    return value


def validate_blob(entry, name):
    if not HEX64.fullmatch(str(entry.get("sha256", ""))):
        raise ValueError(f"{name}: missing SHA-256; run the GitHub-only input resolver and supply QFLI_APP_INPUTS_LOCK")
    if type(entry.get("size")) is not int or entry["size"] <= 0:
        raise ValueError(f"{name}: missing positive locked size")
    url = urllib.parse.urlsplit(entry.get("url", ""))
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError(f"{name}: an HTTPS input URL without embedded credentials is required")
    return entry


def redact(text):
    for name in ("GITHUB_TOKEN", "GH_TOKEN"):
        token = os.environ.get(name)
        if token:
            text = text.replace(token, "[redacted]")
    text = re.sub(r"(?im)^.*(?:authorization\s*:|(?:password|token|secret|keypass|storepass)[\"']?\s*[:=]).*$", "[sensitive line redacted]", text)
    return re.sub(r"(https?://[^\s?]+)\?[^\s]+", r"\1?[redacted]", text)


def run(command, log, *, cwd=ROOT, env=None, timeout=3600):
    require_runner()
    command = [str(part) for part in command]
    # On Windows .bat/.cmd files need cmd.exe, with subprocess's Windows quoting.
    if os.name == "nt" and command[0].lower().endswith((".bat", ".cmd")):
        command = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/s", "/c", subprocess.list2cmdline(command)]
    log = Path(log)
    log.parent.mkdir(parents=True, exist_ok=True)
    print("+ " + redact(shlex.join(command)), flush=True)
    with log.open("w", encoding="utf-8") as stream:
        stream.write("Command: " + redact(repr(command)) + "\n\n")
        stream.flush()
        result = subprocess.run(command, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout, check=False)
    output = log.read_text(encoding="utf-8", errors="replace").split("\n\n", 1)[1]
    sanitized = redact(output)
    log.write_text("Command: " + redact(repr(command)) + "\n\n" + sanitized, encoding="utf-8")
    print(sanitized[-12000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}); see {log.name}")
    return output


def publish_environment(values, paths=()):
    for key, value in values.items():
        if "\n" in str(value) or "\r" in str(value):
            raise ValueError("Environment values cannot contain newlines")
        os.environ[key] = str(value)
    if paths:
        os.environ["PATH"] = os.pathsep.join(map(str, paths)) + os.pathsep + os.environ.get("PATH", "")
    if os.environ.get("GITHUB_ENV"):
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as stream:
            for key, value in values.items():
                stream.write(f"{key}={value}\n")
    if os.environ.get("GITHUB_PATH"):
        with open(os.environ["GITHUB_PATH"], "a", encoding="utf-8") as stream:
            for path in paths:
                stream.write(str(path) + "\n")


def required_file(path):
    path = Path(path)
    if not path.is_file() or path.stat().st_size == 0:
        raise RuntimeError(f"Missing or empty required file: {path}")
    return path


def required_directory(path):
    path = Path(path)
    if not path.is_dir() or not any(path.iterdir()):
        raise RuntimeError(f"Missing or empty required directory: {path}")
    return path


class Context:
    def __init__(self, args):
        self.args = args
        self.platform, self.arch = args.platform, args.arch
        self.artifact = f"app-{self.platform}-{self.arch}"
        self.output = args.output_dir.resolve()
        self.work = args.work_dir.resolve()
        self.reports = self.output / "reports"
        self.flutter_root = args.flutter_root.resolve()
        self.lock_path = args.lock.resolve()
        self.lock = load_lock(self.lock_path)
        self.reports.mkdir(parents=True, exist_ok=True)
        self.work.mkdir(parents=True, exist_ok=True)
        self.packages_owned = False
        manifest_path = self.output / "manifest.json"
        if manifest_path.exists():
            self.manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            run_id = os.environ.get("GITHUB_RUN_ID")
            attempt = os.environ.get("GITHUB_RUN_ATTEMPT")
            github = self.manifest.get("github", {})
            if (self.manifest.get("platform"), self.manifest.get("architecture"), self.manifest.get("inputLockSha256")) != (self.platform, self.arch, digest(self.lock_path)):
                raise RuntimeError("Refusing to reuse evidence for another platform or input lock")
            if github.get("runId") != run_id or github.get("runAttempt") != attempt or self.manifest.get("status") == "success":
                raise RuntimeError("Refusing to reuse another run's or successful run's application output")
        else:
            self.manifest = {
                "format": 1, "application": "QFLISQLab", "platform": self.platform,
                "architecture": self.arch, "artifact": self.artifact, "status": "pending",
                "sourceCommit": self.git_head(ROOT), "core": self.lock["core"],
                "coreMigrationFinal": self.lock["core"].get("migrationFinal", False),
                "inputLockSha256": digest(self.lock_path), "flutter": self.lock["flutter"],
                "github": {"repository": os.environ.get("GITHUB_REPOSITORY"), "runId": os.environ.get("GITHUB_RUN_ID"), "runAttempt": os.environ.get("GITHUB_RUN_ATTEMPT")},
                "runner": {key: os.environ.get(key) for key in ("RUNNER_OS", "RUNNER_ARCH", "ImageOS", "ImageVersion")},
                "signing": SIGNING[self.platform], "inputs": {}, "packages": [], "checksRun": [],
                "checksNotRun": ["device_or_emulator_execution", "installation_acceptance", "real_database_lifecycle_in_packaged_app", "store_signing_and_distribution"],
                "installable": self.platform not in ("ios", "ohos"),
            }
            self.save()
        expected_sha = os.environ.get("GITHUB_SHA")
        if expected_sha and self.manifest.get("sourceCommit") != expected_sha:
            raise RuntimeError("Application checkout HEAD differs from the GitHub event SHA")
        self.save()

    def save(self):
        write_json(self.output / "manifest.json", self.manifest)

    def git_head(self, directory):
        return run(["git", "rev-parse", "HEAD"], self.reports / ("core-head.log" if directory != ROOT else "source-head.log"), cwd=directory).strip()

    def command(self, command, name, **kwargs):
        return run(command, self.reports / (name + ".log"), **kwargs)

    def flutter(self, *parts, name, env=None):
        executable = self.flutter_root / "bin" / ("flutter.bat" if os.name == "nt" else "flutter")
        return self.command([executable, *parts], name, env=env)

    def receipt(self, name, entry):
        self.manifest["inputs"][name] = entry
        self.save()


class NoCredentialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https":
            raise RuntimeError("Refusing an insecure input download redirect")
        redirected = super().redirect_request(request, fp, code, msg, headers, newurl)
        if redirected and urllib.parse.urlsplit(request.full_url).netloc != urllib.parse.urlsplit(newurl).netloc:
            redirected.remove_header("Authorization")
        return redirected


def open_url(url, *, token=None):
    require_runner()
    headers = {"User-Agent": "qflistudio-sql-app-ci", "Accept": "application/vnd.github+json"}
    if token:
        if urllib.parse.urlsplit(url).netloc != "api.github.com":
            raise ValueError("GitHub credentials may only be sent to api.github.com")
        headers["Authorization"] = "Bearer " + token
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    request = urllib.request.Request(url, headers=headers)
    # Never leak a signed redirect URL in an exception or subprocess argument.
    try:
        return urllib.request.build_opener(NoCredentialRedirect()).open(request, timeout=180)
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"Input request failed with HTTP {error.code}; check permissions, expiry and locked input metadata") from None
    except urllib.error.URLError:
        raise RuntimeError("Input request failed; see the locked public input URL and retry on GitHub") from None


def api(path):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("Native artifact metadata/download requires GITHUB_TOKEN with actions:read")
    with open_url("https://api.github.com/" + path.lstrip("/"), token=token) as stream:
        return json.load(stream)


def download(entry, destination, name, *, token=None):
    validate_blob(entry, name)
    require_runner()
    destination = Path(destination)
    if destination.exists():
        if destination.stat().st_size == entry["size"] and digest(destination) == entry["sha256"]:
            return destination
        raise RuntimeError(f"Existing cached input differs from lock: {name}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".partial")
    try:
        with open_url(entry["url"], token=token) as source, partial.open("wb") as target:
            size = 0
            while chunk := source.read(1024 * 1024):
                size += len(chunk)
                if size > entry["size"]:
                    raise RuntimeError(f"Input exceeds locked size: {name}")
                target.write(chunk)
        if partial.stat().st_size != entry["size"] or digest(partial) != entry["sha256"]:
            raise RuntimeError(f"Input size/SHA-256 mismatch: {name}")
        partial.replace(destination)
    finally:
        partial.unlink(missing_ok=True)
    return destination


def relative_path(name):
    path = PurePosixPath(name)
    if not name or "\\" in name or path.is_absolute() or ".." in path.parts or ":" in name:
        raise ValueError(f"Unsafe archive/checksum path: {name}")
    return path


def extract_archive(archive, destination):
    destination = Path(destination)
    if destination.exists() and any(destination.iterdir()):
        raise RuntimeError(f"Extraction requires a fresh directory: {destination}")
    destination.mkdir(parents=True, exist_ok=True)
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as package:
            names = set()
            for item in package.infolist():
                relative_path(item.filename)
                if item.filename in names or stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("Duplicate or symlink ZIP member")
                names.add(item.filename)
            package.extractall(destination)
    else:
        with tarfile.open(archive, "r:*") as package:
            seen = {}
            for member in package:
                # Oracle archives can include a harmless './' root entry.
                if member.name.rstrip("/") in (".", "") and member.isdir():
                    continue
                relative_path(member.name)
                if member.name in seen:
                    previous = seen[member.name]
                    repeated_empty_directory = (
                        previous.type == tarfile.DIRTYPE
                        and previous.size == 0
                        and previous.linkname == ""
                        and member.type == tarfile.DIRTYPE
                        and member.size == 0
                        and member.linkname == ""
                    )
                    if repeated_empty_directory:
                        member_path = relative_path(member.name)
                        destination_root = destination.resolve(strict=True)
                        try:
                            destination_mode = destination.lstat().st_mode
                        except OSError:
                            destination_mode = 0
                        real_directory = stat.S_ISDIR(destination_mode) and not stat.S_ISLNK(destination_mode)
                        target = destination
                        for part in member_path.parts:
                            target = target / part
                            try:
                                mode = target.lstat().st_mode
                            except OSError:
                                real_directory = False
                                break
                            if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
                                real_directory = False
                                break
                        if real_directory:
                            try:
                                resolved_target = target.resolve(strict=True)
                            except OSError:
                                real_directory = False
                            else:
                                expected_target = destination_root.joinpath(*member_path.parts)
                                real_directory = (
                                    resolved_target == expected_target
                                    and resolved_target.is_relative_to(destination_root)
                                )
                        if real_directory:
                            # Keep the first directory extraction and its metadata.
                            continue
                    raise ValueError(
                        f"Duplicate tar member in {Path(archive).name}: {member.name!r}; "
                        f"previous(type={previous.type!r}, linkname={previous.linkname!r}, size={previous.size}); "
                        f"current(type={member.type!r}, linkname={member.linkname!r}, size={member.size})")
                seen[member.name] = member
                package.extract(member, destination, filter="data")
    return destination


def verify_checksums(root):
    root = Path(root).resolve()
    checksums = required_file(root / "SHA256SUMS")
    seen = set()
    for line in checksums.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        if not match:
            raise ValueError("Invalid SHA256SUMS entry")
        expected, name = match.groups()
        relative_path(name)
        path = (root / name).resolve()
        if name in seen or not path.is_relative_to(root) or not path.is_file() or digest(path) != expected:
            raise RuntimeError(f"Package checksum mismatch or unsafe target: {name}")
        seen.add(name)
    if not seen:
        raise RuntimeError("Empty SHA256SUMS")
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    if actual != seen:
        raise RuntimeError(f"SHA256SUMS does not cover every package file: {sorted(actual ^ seen)}")
    return seen


def setup_flutter(context):
    sdk, lock = context.flutter_root, context.lock["flutter"]
    sdk.mkdir(parents=True, exist_ok=True)
    if not (sdk / ".git").exists():
        context.command(["git", "init", sdk], "flutter-init")
        context.command(["git", "remote", "add", "origin", lock["repository"]], "flutter-origin", cwd=sdk)
    remote = context.command(["git", "remote", "get-url", "origin"], "flutter-origin-check", cwd=sdk).strip()
    if remote != lock["repository"]:
        raise RuntimeError("Flutter SDK origin differs from the input lock")
    tag = "refs/tags/" + lock["tag"]
    for attempt in range(3):
        try:
            context.command(["git", "fetch", "--depth", "1", "origin", f"{tag}:{tag}"], f"flutter-fetch-{attempt + 1}", cwd=sdk, timeout=900)
            break
        except (RuntimeError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(5)
    if context.command(["git", "rev-parse", tag + "^{commit}"], "flutter-tag", cwd=sdk).strip() != lock["commit"]:
        raise RuntimeError("Flutter release tag differs from the pinned commit")
    context.command(["git", "checkout", "--detach", tag], "flutter-checkout", cwd=sdk)
    for name, expected in (("engine.version", lock["engine"]), ("engine.ohos.version", lock["ohosEngine"]), ("engine.ohos.har.version", lock["ohosEngine"])):
        if (sdk / "bin/internal" / name).read_text(encoding="utf-8").strip() != expected:
            raise RuntimeError(f"Flutter engine mismatch: {name}")
    tooling = lock["tooling"]
    override = "dependency_overrides:\n"
    for package in tooling["packages"]:
        override += f"  {package}:\n    git:\n      url: {tooling['repository']}\n      path: pkgs/{package}\n      ref: {tooling['ref']}\n"
    (sdk / "packages/flutter_tools/pubspec_overrides.yaml").write_text(override, encoding="utf-8")
    publish_environment({"QFLI_FLUTTER_ROOT": sdk, "FLUTTER_SUPPRESS_ANALYTICS": "true"}, [sdk / "bin"])
    context.flutter("config", "--no-analytics", "--enable-ohos" if context.platform == "ohos" else "--no-enable-ohos", name="flutter-config")
    version = json.loads(context.flutter("--version", "--machine", name="flutter-version"))
    if (version.get("frameworkRevision") != lock["commit"] or version.get("frameworkVersion") != lock["tag"] or not version.get("dartSdkVersion", "").startswith(lock["dartPrefix"])):
        raise RuntimeError("Flutter/Dart version does not match the lock")
    if context.platform in ("windows", "linux", "macos"):
        context.flutter("config", "--enable-" + context.platform + "-desktop", name="flutter-desktop-config")
    context.flutter("precache", "--" + context.platform, name="flutter-precache")
    locks = []
    for index, path in enumerate((sdk / "pubspec.lock", sdk / "packages/flutter_tools/pubspec.lock")):
        if path.is_file():
            locks.append(path.read_text(encoding="utf-8"))
            shutil.copy2(path, context.reports / f"flutter-tooling-{index}.lock")
    for package in tooling["packages"]:
        blocks = [m.group(1) for text in locks for m in re.finditer(r"(?ms)^  " + re.escape(package) + r":\n(.*?)(?=^  [a-zA-Z_]|\Z)", text)]
        if not any(re.search(r"resolved-ref:\s*[\"']?" + tooling["ref"], block) for block in blocks):
            raise RuntimeError(f"Flutter tooling {package} did not resolve to its pinned revision")
    context.manifest["flutterVersion"] = version
    context.manifest["flutterReady"] = True
    context.save()


def setup_ohos(context):
    if context.platform != "ohos":
        raise ValueError("setup-ohos is only valid for OHOS")
    lock = context.lock["ohosTools"]
    archive = context.work / "ohos-tools.tar.gz"
    if archive.exists():
        raise RuntimeError("Use a fresh OHOS tools workspace")
    with archive.open("wb") as combined:
        for index, entry in enumerate(lock["parts"]):
            part = download(entry, context.work / f"ohos-tools.part{index}", f"OHOS tools part {index}")
            with part.open("rb") as stream:
                shutil.copyfileobj(stream, combined, 1024 * 1024)
            part.unlink()
    if digest(archive) != lock["sha256"]:
        raise RuntimeError("Combined OHOS tools SHA-256 mismatch")
    sdk = extract_archive(archive, context.work / "ohos-tools") / "command-line-tools"
    metadata = json.loads(required_file(sdk / "sdk/default/sdk-pkg.json").read_text(encoding="utf-8"))
    if str(metadata.get("data", {}).get("apiVersion")) != str(lock["apiVersion"]):
        raise RuntimeError("OHOS command-line tools SDK API differs from lock")
    write_json(context.reports / "ohos-sdk.json", metadata)
    publish_environment({"HOS_SDK_HOME": sdk / "sdk", "DEVECO_SDK_HOME": sdk / "sdk", "DEVECO_NODE_HOME": sdk / "tool/node"}, [sdk / "bin", sdk / "tool/node/bin"])
    context.command([sdk / "bin/ohpm", "--version"], "ohpm-version")
    context.command([sdk / "bin/hvigorw", "--version"], "hvigor-version")
    context.receipt("ohosTools", {"release": lock["release"], "sha256": lock["sha256"], "parts": lock["parts"], "apiVersion": lock["apiVersion"], "provenance": "third_party_repackaged_mirror"})


def sanitize_ohos_profiles(profile, entry):
    """Return sanitized fixture values without logging any signing material."""
    profile = json.loads(json.dumps(profile))
    entry = json.loads(json.dumps(entry))
    profile["app"]["signingConfigs"] = []
    for product in profile["app"]["products"]:
        product.pop("signingConfig", None)
        product.pop("compileSdkVersion", None)
    entry.setdefault("buildOption", {}).setdefault("externalNativeOptions", {})["abiFilters"] = ["arm64-v8a"]
    return profile, entry


def unsigned_ohos_checkout(context):
    require_runner()
    paths = ["ohos/build-profile.json5", "ohos/entry/build-profile.json5"]
    status = context.command(["git", "status", "--porcelain", "--", *paths], "ohos-clean-profiles")
    if status.strip():
        raise RuntimeError("Refusing to replace modified OHOS profiles")
    import json5
    profile, entry = (json5.loads((ROOT / path).read_text(encoding="utf-8")) for path in paths)
    profile, entry = sanitize_ohos_profiles(profile, entry)
    # No original profile or signing paths are copied into reports.
    for path, value in zip(paths, (profile, entry)):
        write_json(ROOT / path, value)
    context.manifest["ohosProfile"] = {"unsigned": True, "abiFilters": ["arm64-v8a"], "compileSdk": "verified_bundled_default"}
    context.save()


def validate_current_native_source(entry, container, run_metadata, job, metadata):
    """Authenticate the reusable application's API head and actual build source."""
    require_runner()
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    source = os.environ.get("GITHUB_SHA", "")
    attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    checks = {
        "repository_present": bool(repository),
        "repository_matches": container["repository"].lower() == repository.lower(),
        "run_id_matches": str(run_metadata.get("id")) == os.environ.get("GITHUB_RUN_ID"),
        "source_sha_valid": HEX40.fullmatch(source) is not None,
        "source_sha_matches": entry.get("sourceSha") == source,
        "run_attempt_positive_integer": type(entry.get("runAttempt")) is int and entry["runAttempt"] > 0,
        "environment_attempt_matches": str(entry.get("runAttempt")) == attempt,
        "run_api_attempt_matches": run_metadata.get("run_attempt") == entry.get("runAttempt"),
        "producer_attempt_matches": job.get("run_attempt") == entry.get("runAttempt"),
        "event_matches": run_metadata.get("event") == event_name,
        # GitHub may report the current parent as queued while the authenticated
        # reusable producer job is already complete. Producer identity/conclusion
        # and every run/attempt binding are checked independently below.
        "run_status_current": run_metadata.get("status") in ("queued", "in_progress", "completed"),
    }
    failed_checks = [name for name, passed in checks.items() if not passed]
    if failed_checks:
        raise RuntimeError("Reusable native input failed authenticated checks: " + ", ".join(failed_checks))
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    except (KeyError, OSError, ValueError) as error:
        raise RuntimeError("Reusable native input requires the authenticated event payload") from error
    event_repository = event.get("repository") if isinstance(event, dict) else None
    event_repository_name = event_repository.get("full_name") if isinstance(event_repository, dict) else None
    if not isinstance(event_repository_name, str):
        raise RuntimeError("Reusable native input requires an authenticated event repository")
    if event_repository_name.lower() != repository.lower():
        raise RuntimeError("Reusable native event repository differs from this application")
    if event_name == "pull_request":
        pull_request = event.get("pull_request")
        if not isinstance(pull_request, dict):
            raise RuntimeError("Reusable native input requires a valid pull request event")
        head = pull_request.get("head")
        base = pull_request.get("base")
        head_sha = head.get("sha") if isinstance(head, dict) else None
        base_sha = base.get("sha") if isinstance(base, dict) else None
        number = event.get("number")
        if (not isinstance(head_sha, str) or not HEX40.fullmatch(head_sha)
                or not isinstance(base_sha, str) or not HEX40.fullmatch(base_sha)
                or head_sha != run_metadata.get("head_sha") or head_sha != entry["headSha"]
                or type(number) is not int or number <= 0
                or type(pull_request.get("number")) is not int or pull_request["number"] != number
                or os.environ.get("GITHUB_REF") != f"refs/pull/{number}/merge"):
            raise RuntimeError("Reusable PR native event base/head or merge ref identity differs from the API")
        commit = api(f"repos/{repository}/git/commits/{source}")
        parents = commit.get("parents") if isinstance(commit, dict) else None
        if (not isinstance(commit, dict) or commit.get("sha") != source
                or not isinstance(parents, list)
                or [parent.get("sha") if isinstance(parent, dict) else None for parent in parents]
                != [base_sha, head_sha]):
            raise RuntimeError("Reusable PR built commit does not bind the event base and API head")
    elif event_name in ("push", "workflow_dispatch"):
        if entry["headSha"] != source or event_name == "push" and event.get("after") != source:
            raise RuntimeError("Reusable native API head differs from this push/dispatch build source")
    else:
        raise RuntimeError("Unsupported reusable native application event")
    try:
        checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.SubprocessError) as error:
        raise RuntimeError("Reusable native input requires the authenticated application checkout") from error
    if checkout != source:
        raise RuntimeError("Reusable native application checkout differs from GITHUB_SHA")
    # Artifacts survive reruns. Bind the selected bytes to this producer attempt,
    # not merely to the run ID shared by every attempt.
    try:
        created = datetime.fromisoformat(metadata["created_at"].replace("Z", "+00:00"))
        started = datetime.fromisoformat(job["started_at"].replace("Z", "+00:00"))
        completed = datetime.fromisoformat(job["completed_at"].replace("Z", "+00:00"))
        fresh = all(value.tzinfo is not None for value in (started, created, completed)) and started <= created <= completed
    except (KeyError, AttributeError, TypeError, ValueError) as error:
        raise RuntimeError("Reusable native input requires artifact and producer attempt timestamps") from error
    if not fresh:
        raise RuntimeError("Reusable native artifact was not created during this producer attempt")
    return source


def validate_native_metadata(name, entry, container, metadata, run_metadata, job):
    expected_run = entry.get("runId", container["runId"])
    head = entry.get("headSha")
    if type(entry.get("id")) is not int or not HEX64.fullmatch(str(entry.get("sha256", ""))):
        raise ValueError(f"{name}: unresolved artifact id or SHA-256; regenerate native inputs on GitHub")
    if not HEX40.fullmatch(str(head or "")):
        raise ValueError(f"{name}: producer source commit is required")
    if metadata.get("expired") or datetime.fromisoformat(metadata["expires_at"].replace("Z", "+00:00")) <= datetime.now(timezone.utc):
        raise RuntimeError(f"{name}: artifact expired; run Mobile native builds and resolve fresh native inputs")
    workflow = metadata.get("workflow_run", {})
    repository = container["repository"].lower()
    workflow_path = str(run_metadata.get("path", "")).split("@", 1)[0]
    native_path = ".github/workflows/native-build.yml"
    app_path = ".github/workflows/app-build.yml"
    standalone = workflow_path in (native_path, repository + "/" + native_path)
    current_app = workflow_path == app_path
    checks = (metadata.get("id") == entry["id"], metadata.get("name") == name,
              metadata.get("size_in_bytes") == entry.get("size"), metadata.get("digest") == "sha256:" + entry["sha256"],
              workflow.get("id") == expected_run, workflow.get("head_sha") == head,
              run_metadata.get("id") == expected_run, run_metadata.get("head_sha") == head,
              run_metadata.get("repository", {}).get("full_name", "").lower() == repository,
              job.get("id") == entry.get("producerJobId"), job.get("run_id") == expected_run,
              job.get("status") == "completed", job.get("conclusion") == "success",
              "self-hosted" not in job.get("labels", []),
              str(job.get("runner_name", "")).startswith("GitHub Actions"))
    if not all(checks):
        raise RuntimeError(f"{name}: artifact/producer provenance differs from the resolved lock")
    if name == "native-ohos-arm64":
        expected_job = "OHOS native (arm64)"
    elif name.removeprefix("native-android-") in ANDROID_TARGETS and name.startswith("native-android-"):
        expected_job = "Android native (" + name.removeprefix("native-android-") + ")"
    else:
        raise RuntimeError(f"{name}: unsupported native artifact target")
    job_name = str(job.get("name", ""))
    if job_name != expected_job and not job_name.endswith(" / " + expected_job):
        raise RuntimeError(f"{name}: artifact producer job has the wrong target")
    if entry.get("expiresAt") and metadata["expires_at"] != entry["expiresAt"]:
        raise RuntimeError(f"{name}: artifact expiry metadata changed")
    if current_app:
        if job_name != "Fresh native inputs / " + expected_job:
            raise RuntimeError(f"{name}: expected the current application's reusable native producer")
        return validate_current_native_source(entry, container, run_metadata, job, metadata)
    # Historical standalone native runs can have a failed aggregate conclusion;
    # the selected target must still have completed successfully.
    if not standalone or run_metadata.get("status") != "completed":
        raise RuntimeError(f"{name}: expected a completed native workflow or this authenticated application parent")
    if entry.get("sourceSha", head) != head:
        raise RuntimeError(f"{name}: standalone native build source differs from its API head")
    return head


def validate_native_manifest(name, entry, manifest, source):
    if (manifest.get("target") != name or manifest.get("commit") != source
            or str(manifest.get("runId")) != str(entry["runId"])):
        raise RuntimeError("Native package internal manifest does not match the locked producer/build source")


def fetch_native(context, name):
    container = context.lock["nativeArtifacts"]
    entry = container["artifacts"].get(name, {})
    if type(entry.get("id")) is not int or type(entry.get("producerJobId")) is not int:
        raise ValueError(f"{name}: unresolved native input; run native workflow plus input resolver on GitHub")
    repository = container["repository"]
    prefix = f"repos/{repository}/actions"
    metadata = api(f"{prefix}/artifacts/{entry['id']}")
    run_metadata = api(f"{prefix}/runs/{entry.get('runId', container['runId'])}")
    job = api(f"{prefix}/jobs/{entry['producerJobId']}")
    source = validate_native_metadata(name, entry, container, metadata, run_metadata, job)
    blob = dict(entry, url=f"https://api.github.com/{prefix}/artifacts/{entry['id']}/zip")
    archive = download(blob, context.work / (name + ".zip"), name, token=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
    outer = extract_archive(archive, context.work / (name + "-outer"))
    verify_checksums(outer)
    inner = required_file(outer / (name + ".tar.gz"))
    package = extract_archive(inner, context.work / (name + "-package"))
    verify_checksums(package)
    manifest = json.loads(required_file(package / "manifest.json").read_text(encoding="utf-8"))
    validate_native_manifest(name, {**entry, "runId": entry.get("runId", container["runId"])}, manifest, source)
    context.receipt(name, {**entry, "repository": repository, "runId": entry.get("runId", container["runId"]), "outerAndInnerChecksumsVerified": True})
    return package


def archive_input(context, name):
    entry = context.lock["archives"][name]
    filename = Path(urllib.parse.urlsplit(entry["url"]).path).name
    archive = download(entry, context.work / "downloads" / filename, name)
    context.receipt(name, entry)
    return archive


def one_root(path):
    children = [p for p in Path(path).iterdir() if p.name not in ("__MACOSX",)]
    if len(children) != 1 or not children[0].is_dir():
        raise RuntimeError("Expected one top-level Oracle archive directory")
    return children[0]


def record_apple_integration_text():
    emitted = 0
    for name in APPLE_INTEGRATION_TEXT_FILES:
        path = ROOT / name
        try:
            current = ROOT
            missing = False
            for part in Path(name).parts:
                current = current / part
                try:
                    mode = current.lstat().st_mode
                except FileNotFoundError:
                    missing = True
                    break
                if stat.S_ISLNK(mode):
                    raise RuntimeError("path contains a symbolic link")
            if missing:
                continue
            if not stat.S_ISREG(mode):
                raise RuntimeError("not a regular public text file")
            with path.open("rb") as stream:
                contents = stream.read(APPLE_INTEGRATION_FILE_MAX_BYTES + 1)
            if len(contents) > APPLE_INTEGRATION_FILE_MAX_BYTES:
                raise RuntimeError(f"exceeds {APPLE_INTEGRATION_FILE_MAX_BYTES}-byte limit")
            text = redact(contents.decode("utf-8"))
            if not text.endswith("\n"):
                text += "\n"
            heading = f"--- Apple integration text: {name} ---\n"
            size = len((heading + text).encode("utf-8"))
            if emitted + size > PROTECTED_DIFF_MAX_BYTES:
                raise RuntimeError(f"Apple integration text exceeds {PROTECTED_DIFF_MAX_BYTES}-byte total limit")
            print(heading + text, end="", flush=True)
            emitted += size
        except Exception as error:
            print(f"Could not record Apple integration text {name}: {redact(str(error))}", file=sys.stderr)


def record_protected_source_diff(context, name, phase):
    report = f"protected-source-diff-{phase}-{Path(name).stem}"
    try:
        output = context.command(["git", "diff", "--no-ext-diff", "--", name], report)
        safe_output = redact(output or "")
        rendered = f"--- Protected source diff: {name} ({phase}) ---\n" + safe_output
        if not rendered.endswith("\n"):
            rendered += "\n"
        if len(rendered.encode("utf-8")) > PROTECTED_DIFF_MAX_BYTES:
            raise RuntimeError(f"protected-source diff exceeds {PROTECTED_DIFF_MAX_BYTES}-byte limit")
        print(rendered, end="", flush=True)
    except Exception as error:
        print(f"Could not record protected source diff for {name}: {redact(str(error))}", file=sys.stderr)
    if getattr(context, "platform", None) in ("ios", "macos"):
        record_apple_integration_text()


def stage(context):
    core = ROOT.parent / "qflistudio-core"
    if context.git_head(core) != context.lock["core"]["commit"]:
        raise RuntimeError("Shared core checkout differs from core.commit")
    if not re.search(r"(?m)^name:\s*qfli_studio_core\s*$", (core / "pubspec.yaml").read_text(encoding="utf-8")):
        raise RuntimeError("Shared core Dart package must remain qfli_studio_core")
    app_spec = (ROOT / "pubspec.yaml").read_text(encoding="utf-8")
    if "../qflistudio-core" not in app_spec or "../qfli_studio_core" in app_spec:
        raise RuntimeError("Application path dependencies must use canonical sibling ../qflistudio-core")
    context.manifest["coreCommit"] = context.lock["core"]["commit"]
    context.manifest["coreCheckout"] = str(core)
    context.manifest["protectedSources"] = {name: digest(ROOT / name) for name in ("macos/Runner.xcodeproj/project.pbxproj", "ios/Runner.xcodeproj/project.pbxproj")}
    if context.platform == "android":
        package = fetch_native(context, "native-android-" + context.arch)
        readelf = shutil.which("llvm-readelf-18") or shutil.which("llvm-readelf")
        if not readelf:
            raise RuntimeError("Production Android stager requires llvm-readelf-18")
        context.command(["pwsh", "-NoProfile", "-File", "native/mysql/android/stage.ps1", "-Abi", context.arch, "-Runtime", package / "mysql", "-ReadElf", readelf], "android-native-stage")
    elif context.platform == "ohos":
        package = fetch_native(context, "native-ohos-arm64")
        destination = ROOT / "build/mysql-port/package"
        # Never clear a potentially source-bound developer package. A hosted
        # checkout must start fresh, and conflicting files fail closed.
        if destination.exists() and any(destination.iterdir()):
            raise RuntimeError("OHOS runtime staging destination already contains files")
        for directory in ("libs", "rawfile"):
            source = required_directory(package / directory)
            shutil.copytree(source, destination / directory, ignore=lambda folder, names: ["libqfli_sql.so"] if Path(folder).name == "arm64-v8a" and "libqfli_sql.so" in names else [])
        unsigned_ohos_checkout(context)
    elif context.platform in ("windows", "linux", "macos"):
        source_archive = archive_input(context, "mysql-source")
        source = one_root(extract_archive(source_archive, context.work / "mysql-source"))
        required_file(source / "extra/rapidjson/include/rapidjson/document.h")
        values = {"QFLI_MYSQL_SOURCE": source}
        archive = archive_input(context, f"mysql-{context.platform}-{context.arch}")
        if context.platform == "windows":
            destination = context.work / "mysql-windows"
            context.command(["pwsh", "-NoProfile", "-File", "native/mysql/desktop/stage-windows.ps1", "-Archive", archive, "-Destination", destination], "windows-native-stage")
            oracle = destination / "mysql-8.4.6-winx64"
        else:
            oracle = one_root(extract_archive(archive, context.work / "mysql-binary"))
        for name in ("include/mysql.h", "LICENSE", "bin/mysqld.exe" if context.platform == "windows" else "bin/mysqld"):
            required_file(oracle / name)
        required_directory(oracle / "share")
        values["QFLI_ORACLE_HOME"] = oracle
        if context.platform == "linux":
            required_directory(oracle / "lib/plugin")
            required_file(oracle / "lib/libmysqlclient.so")
            # Oracle's minimal generic tarball can omit pkg-config metadata.
            # Generate metadata for this verified SDK, never discover host MySQL.
            pc = oracle / "lib/pkgconfig/mysqlclient.pc"
            pc.parent.mkdir(parents=True, exist_ok=True)
            pc.write_text(f"prefix={oracle}\nlibdir=${{prefix}}/lib\nincludedir=${{prefix}}/include\n\nName: mysqlclient\nDescription: Pinned Oracle MySQL client\nVersion: 8.4.6\nLibs: -L${{libdir}} -lmysqlclient\nCflags: -I${{includedir}}\n", encoding="utf-8")
            values["PKG_CONFIG_PATH"] = str(pc.parent)
            # MySQL 8.4 generic binaries need libaio.so.1; Ubuntu 24.04 t64
            # exposes libaio.so.1t64. Keep any compatibility symlink runner-only.
            candidates = list(Path("/usr/lib/x86_64-linux-gnu").glob("libaio.so.1t64*"))
            if candidates and not (oracle / "lib/libaio.so.1").exists():
                (oracle / "lib/libaio.so.1").symlink_to(candidates[0].resolve())
                # The package must not retain an absolute runner-only symlink.
                target = (oracle / "lib/libaio.so.1").resolve()
                (oracle / "lib/libaio.so.1").unlink()
                shutil.copy2(target, oracle / "lib/libaio.so.1")
            values["LD_LIBRARY_PATH"] = str(oracle / "lib") + os.pathsep + str(oracle / "lib/private")
        elif context.platform == "macos":
            architecture = "x86_64" if context.arch == "x64" else "arm64"
            minimums = []
            native_count = 0
            for path in sorted(oracle.rglob("*")):
                if not path.is_file():
                    continue
                with path.open("rb") as stream:
                    magic = stream.read(4)
                if magic not in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):
                    continue
                native_count += 1
                output = context.command(["xcrun", "vtool", "-show-build", path], f"oracle-minimum-{native_count}")
                versions = re.findall(r"\bminos\s+(\d+(?:\.\d+){0,2})", output)
                if not versions:
                    raise RuntimeError(f"Cannot read Oracle minimum macOS: {path.name}")
                minimums.extend(versions)
            if not minimums:
                raise RuntimeError("No Oracle macOS native inputs were inspected")
            key = lambda value: tuple((list(map(int, value.split("."))) + [0, 0])[:3])
            oracle_minimum = max(minimums, key=key)
            deployment = max(("10.15", oracle_minimum), key=key)
            values.update({"QFLI_MYSQL_MACOS_" + context.arch.upper(): oracle,
                           "FLUTTER_XCODE_ARCHS": architecture, "FLUTTER_XCODE_ONLY_ACTIVE_ARCH": "YES",
                           "FLUTTER_XCODE_CODE_SIGN_IDENTITY": "-", "FLUTTER_XCODE_CODE_SIGN_STYLE": "Manual",
                           "FLUTTER_XCODE_CODE_SIGNING_REQUIRED": "YES", "FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET": deployment})
            context.manifest["macos"] = {"oracleMinimumOS": oracle_minimum, "appliedDeploymentTarget": deployment, "trackedProjectTargetUnchanged": True}
        publish_environment(values)
        context.manifest["buildEnvironment"] = {key: str(value) for key, value in values.items()}
    elif context.platform == "ios":
        context.manifest["databaseEngines"] = ["SQLite"]
        context.manifest["checksNotRun"].append("iOS_MySQL_host_not_implemented")
    context.manifest["staged"] = True
    context.save()


def build(context):
    if not context.manifest.get("staged") or not context.manifest.get("flutterReady"):
        raise RuntimeError("Build requires verified Flutter setup and native staging")
    env = os.environ.copy()
    env.update(context.manifest.get("buildEnvironment", {}))
    context.flutter("pub", "get", name="pub-get", env=env)
    package_file = ROOT / ".dart_tool/package_config.json"
    package_config = json.loads(required_file(package_file).read_text(encoding="utf-8"))
    packages = {entry["name"]: entry for entry in package_config.get("packages", [])}
    for name, expected in (("qfli_studio_core", ROOT.parent / "qflistudio-core"),
                           ("re_editor", ROOT.parent / "qflistudio-core/vendor/re_editor"),
                           ("xterm", ROOT.parent / "qflistudio-core/vendor/xterm")):
        entry = packages.get(name)
        if not entry:
            raise RuntimeError(f"Resolved Dart package is missing: {name}")
        uri = urllib.parse.urljoin(package_file.as_uri(), entry["rootUri"])
        parsed = urllib.parse.urlsplit(uri)
        if parsed.scheme != "file":
            raise RuntimeError(f"Dart path dependency unexpectedly resolves remotely: {name}")
        resolved = Path(urllib.request.url2pathname(parsed.path)).resolve()
        if resolved != expected.resolve():
            raise RuntimeError(f"Dart package resolves outside the pinned canonical sibling: {name}")
    context.manifest["corePackageBindingVerified"] = True
    common = ["--release", "--target", "lib/main.dart"]
    command = {
        "android": ["apk", *common, "--pub", "--target-platform", ANDROID_TARGETS.get(context.arch, "invalid")],
        "ohos": ["hap", *common, "--no-pub", "--no-codesign", "--target-platform", "ohos-arm64"],
        "ios": ["ipa", *common, "--no-pub", "--no-codesign"],
    }.get(context.platform, [context.platform, *common, "--no-pub"])
    context.flutter("build", *command, name="application-build", env=env)
    if context.platform == "ohos":
        app_path = build_ohos_app(context, env)
        hap_path = ROOT / "ohos/entry/build/default/outputs/default/entry-default-unsigned.hap"
        required_file(hap_path)
        frozen_hap = context.manifest["ohosAppBuild"]["finalPack"]["hap"]
        frozen_app = context.manifest["ohosAppBuild"]["finalPack"]["output"]
        if digest(hap_path) != frozen_hap["sha256"] or hap_path.stat().st_size != frozen_hap["size"]:
            raise RuntimeError("Unsigned OHOS HAP changed after the frozen final-pack input")
        if digest(app_path) != frozen_app["sha256"] or app_path.stat().st_size != frozen_app["size"]:
            raise RuntimeError("Unsigned OHOS APP changed after final packing")
        context.manifest["ohosOutputs"] = {
            "hap": frozen_hap,
            "app": frozen_app,
            "unsigned": True,
        }
    for name, expected in context.manifest.get("protectedSources", {}).items():
        if digest(ROOT / name) != expected:
            record_protected_source_diff(context, name, "build")
            raise RuntimeError(f"Build unexpectedly changed protected source: {name}")
    context.manifest["built"] = True
    context.save()


def inspect_elf(data, abi, *, android=False, member=None):
    expected_class, machine = MACHINES[abi]
    if len(data) < 52 or data[:4] != b"\x7fELF" or data[4:6] != bytes((expected_class, 1)):
        raise RuntimeError(f"Expected matching little-endian ELF for {abi}")
    kind, actual_machine = struct.unpack_from("<HH", data, 16)
    if actual_machine != machine or kind not in (2, 3):
        type_names = {0: "ET_NONE", 1: "ET_REL", 2: "ET_EXEC", 3: "ET_DYN", 4: "ET_CORE"}
        machine_names = {40: "EM_ARM", 62: "EM_X86_64", 183: "EM_AARCH64"}
        actual_type = f"{type_names.get(kind, 'unknown')}({kind})"
        actual_machine_name = f"{machine_names.get(actual_machine, 'unknown')}({actual_machine})"
        expected_machine_name = f"{machine_names.get(machine, 'unknown')}({machine})"
        location = f" in {member!r}" if member is not None else ""
        raise RuntimeError(
            f"Wrong ELF machine/type for {abi}{location}: "
            f"expected type ET_EXEC(2) or ET_DYN(3), machine {expected_machine_name}; "
            f"actual type {actual_type}, machine {actual_machine_name}")
    if expected_class == 2:
        if len(data) < 64:
            raise RuntimeError("Truncated ELF64 header")
        offset = struct.unpack_from("<Q", data, 32)[0]
        size, count = struct.unpack_from("<HH", data, 54)
        minimum, offset_at, address_at, alignment_at = 56, 8, 16, 48
        number = "<Q"
    else:
        offset = struct.unpack_from("<I", data, 28)[0]
        size, count = struct.unpack_from("<HH", data, 42)
        minimum, offset_at, address_at, alignment_at = 32, 4, 8, 28
        number = "<I"
    if size < minimum or count == 0 or offset + size * count > len(data):
        raise RuntimeError("Invalid ELF program header table")
    loads = 0
    for index in range(count):
        entry = offset + index * size
        if struct.unpack_from("<I", data, entry)[0] == 1:
            loads += 1
            file_offset = struct.unpack_from(number, data, entry + offset_at)[0]
            address = struct.unpack_from(number, data, entry + address_at)[0]
            alignment = struct.unpack_from(number, data, entry + alignment_at)[0]
            if android and (alignment < 16384 or file_offset % 16384 != address % 16384):
                raise RuntimeError("Android ELF lacks 16-KiB LOAD compatibility")
    if not loads:
        raise RuntimeError("ELF has no LOAD segments")
    return {"class": expected_class * 32, "machine": machine, "loadSegments": loads}


def inspect_pe(path):
    data = required_file(path).read_bytes()
    if len(data) < 64 or data[:2] != b"MZ":
        raise RuntimeError(f"Expected PE executable: {path.name}")
    offset = struct.unpack_from("<I", data, 60)[0]
    if len(data) < offset + 6 or data[offset:offset + 4] != b"PE\0\0" or struct.unpack_from("<H", data, offset + 4)[0] != 0x8664:
        raise RuntimeError(f"Expected Windows x64 executable: {path.name}")


def version_from_pubspec(text):
    match = re.search(r"(?m)^version:\s*[\"']?([0-9]+\.[0-9]+\.[0-9]+)(?:\+([0-9]+))?[\"']?\s*$", text)
    if not match:
        raise ValueError("App version must be a numeric semantic version with optional numeric build")
    return match.group(1), match.group(2) or "1"


def declared_flutter_assets(root):
    """Read the pinned pubspec's scalar asset lists and explicit font assets.

    This intentionally supports the checked-in declaration form, not arbitrary
    YAML. A new declaration form must be reviewed rather than silently skipped.
    Directory declarations include immediate files, not nested skill sources.
    """
    text = required_file(root / "pubspec.yaml").read_text(encoding="utf-8")
    flutter = re.search(r"(?ms)^flutter:[ \t]*\n(.*?)(?=^[^\s#]|\Z)", text)
    if not flutter:
        raise RuntimeError("Missing Flutter asset declarations")
    declarations = []
    section = None
    for line in flutter.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.match(r"^  \S", line):
            section = line.strip().split(":", 1)[0]
            if section in ("assets", "fonts") and line.strip() != section + ":":
                raise RuntimeError("Unsupported inline Flutter asset/font declarations")
            continue
        match = None
        if section == "assets":
            match = re.fullmatch(r"    - (.+?)\s*", line)
            if not match:
                raise RuntimeError("Unsupported Flutter asset declaration")
        elif section == "fonts":
            match = re.fullmatch(r"        - asset:\s*(.+?)\s*", line)
            if not match and re.search(r"\basset:", line):
                raise RuntimeError("Unsupported Flutter font asset declaration")
        if match:
            value = match.group(1).split(" #", 1)[0].strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            try:
                relative_path(value)
            except ValueError as error:
                raise RuntimeError("Unsupported Flutter asset path") from error
            if not re.fullmatch(r"[A-Za-z0-9_./-]+", value):
                raise RuntimeError("Unsupported Flutter asset path")
            declarations.append(value)
    expected = {}
    for name in declarations:
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()):
            raise RuntimeError("Flutter asset resolves outside its source package")
        if name.endswith("/"):
            if not path.is_dir():
                raise RuntimeError(f"Missing declared Flutter asset directory: {name}")
            sources = [p for p in sorted(path.iterdir()) if p.is_file()]
            # Flutter includes resolution variants, but does not recurse through
            # arbitrary nested directories such as assets/skills/*/SKILL.md.
            for variant in sorted(path.iterdir()):
                if variant.is_dir() and re.fullmatch(r"\d+(?:\.\d+)?x", variant.name):
                    sources.extend(p for p in sorted(variant.iterdir()) if p.is_file())
        else:
            sources = [required_file(path)]
        for source in sources:
            if not source.resolve().is_relative_to(root.resolve()):
                raise RuntimeError("Flutter asset resolves outside its source package")
            expected[source.relative_to(root).as_posix()] = source
    return expected


def inspect_assets(context, names, read):
    expected = declared_flutter_assets(ROOT)
    core = ROOT.parent / "qflistudio-core"
    expected.update({"packages/qfli_studio_core/" + name: source
                     for name, source in declared_flutter_assets(core).items()})
    receipts = []
    for name, source in expected.items():
        matches = [item for item in names if item.endswith("flutter_assets/" + name)]
        if len(matches) != 1 or hashlib.sha256(read(matches[0])).hexdigest() != digest(source):
            raise RuntimeError(f"Missing, duplicate or source-mismatched Flutter asset: {name}")
        receipts.append(name)
    context.manifest["assetCountVerified"] = len(receipts)


def android_application_id(badging):
    match = re.search(r"(?m)^package: name='([^']+)'(?:\s|$)", badging)
    if not match:
        raise RuntimeError("Android APK manifest has no parseable package ID")
    package_id = match.group(1)
    if package_id != ANDROID_APPLICATION_ID:
        raise RuntimeError(f"Android APK package ID differs from the release ID: {package_id}")
    return package_id


def inspect_zip_entries(package, label):
    infos = package.infolist()
    names = []
    for info in infos:
        raw_name = getattr(info, "orig_filename", None)
        name = info.filename
        if not isinstance(raw_name, str) or raw_name != name:
            raise RuntimeError(
                f"Unsafe archive entry in {label}: raw name {raw_name!r} normalized to {name!r}")
        names.append(raw_name)
    if len(names) != len(set(names)):
        raise RuntimeError(f"Duplicate entries in {label}")
    for info, name in zip(infos, names):
        trimmed = name[:-1] if name.endswith("/") else name
        if not trimmed or any(part in ("", ".", "..") for part in trimmed.split("/")):
            raise RuntimeError(f"Unsafe archive entry in {label}: {name}")
        try:
            relative_path(name)
        except ValueError as error:
            raise RuntimeError(f"Unsafe archive entry in {label}: {name}") from error
        if stat.S_ISLNK(info.external_attr >> 16):
            raise RuntimeError(f"Symlink archive entry in {label}: {name}")
    damaged = package.testzip()
    if damaged:
        raise RuntimeError(f"Corrupt archive entry in {label}: {damaged}")
    return names


def inspect_ohos_hap(context, package):
    names = inspect_zip_entries(package, "OHOS HAP")
    if ".pages.info" in names:
        raise RuntimeError("OHOS HAP contains signing metadata; an unsigned HAP is required")
    if names.count("module.json") != 1 or names.count("pack.info") != 1:
        raise RuntimeError("OHOS HAP must contain exactly one module.json and pack.info")
    module = json.loads(package.read("module.json"))
    application = module.get("app", {})
    module_info = module.get("module", {})
    if application.get("bundleName") != OHOS_BUNDLE_NAME:
        raise RuntimeError("OHOS HAP bundle name differs from the SQL application ID")
    if module_info.get("name") != OHOS_ENTRY_MODULE or module_info.get("type") != OHOS_ENTRY_MODULE:
        raise RuntimeError("OHOS HAP does not identify the expected entry module")
    if application.get("debug") is not False or application.get("buildMode") != "release":
        raise RuntimeError("OHOS HAP is not an unsigned release build")
    packed_identity = json.loads(package.read("pack.info"))
    if packed_identity.get("summary", {}).get("app", {}).get("bundleName") != OHOS_BUNDLE_NAME:
        raise RuntimeError("OHOS HAP pack.info bundle name differs from module.json")
    permission_items = module_info.get("requestPermissions")
    if not isinstance(permission_items, list) or any(not isinstance(item, dict) or not isinstance(item.get("name"), str) for item in permission_items):
        raise RuntimeError("OHOS HAP permission declarations are malformed")
    permissions = sorted(item["name"] for item in permission_items)
    if permissions != list(OHOS_PERMISSIONS):
        raise RuntimeError("OHOS HAP permission set differs from the offline product contract")

    libraries = {}
    abis = set()
    for name in names:
        if not name.startswith("libs/") or not name.endswith(".so"):
            continue
        parts = name.split("/")
        if len(parts) != 3:
            raise RuntimeError(f"Unexpected OHOS native library path: {name}")
        _, abi, filename = parts
        abis.add(abi)
        data = package.read(name)
        libraries[name] = {
            **inspect_elf(data, "arm64", member=name),
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    if abis != {OHOS_ABI}:
        raise RuntimeError(f"OHOS HAP native ABI set differs from {OHOS_ABI}: {sorted(abis)}")
    for filename in OHOS_REQUIRED_LIBRARIES:
        path = f"libs/{OHOS_ABI}/{filename}"
        if path not in libraries:
            raise RuntimeError(f"Required OHOS native library absent: {path}")
    runtimes = [name for name in names if name.endswith("resources/rawfile/mysql/runtime.json")]
    if len(runtimes) != 1:
        raise RuntimeError("OHOS HAP must contain exactly one Oracle runtime manifest")
    inspect_assets(context, names, package.read)
    return {"bundleName": OHOS_BUNDLE_NAME, "module": OHOS_ENTRY_MODULE, "abi": OHOS_ABI,
            "permissions": permissions, "nativeLibraries": libraries,
            "assetCountVerified": context.manifest["assetCountVerified"], "entryCount": len(names)}


OHOS_HAP_DIAGNOSTIC_MAX_BYTES = 256 * 1024
OHOS_HAP_DIAGNOSTIC_PREFIX = "QFLI_OHOS_HAP_MISMATCH "


def _ohos_diagnostic_member_name(name):
    safe = redact(name)
    safe = re.sub(r"(?i)(token|secret|password|key|storepass)([=:])[^/\\\\]+", r"\1\2[redacted]", safe)
    safe = re.sub(r"(?i)([a-z][a-z0-9+.-]*://)[^/\\s@]+@", r"\1[redacted]@", safe)
    return "".join(char if ord(char) >= 32 and ord(char) != 127 else "?" for char in safe)[:200]


def _ohos_hap_archive_snapshot(package, *, size, sha256):
    # Call inspect_zip_entries first. It rejects unsafe, duplicate, linked and
    # corrupt entries before this helper reads member data for diagnostics.
    members = []
    for info in package.infolist():
        with package.open(info) as stream:
            member_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        mode = info.external_attr >> 16
        file_type = stat.S_IFMT(mode)
        entry_type = {
            stat.S_IFREG: "regular-file", stat.S_IFDIR: "directory",
            stat.S_IFLNK: "symlink",
        }.get(file_type, ("directory" if info.is_dir() else "file") if file_type == 0 else "other")
        member_name_bytes = info.orig_filename.encode("utf-8", errors="replace")
        members.append({
            "name": _ohos_diagnostic_member_name(info.orig_filename),
            "nameSha256": hashlib.sha256(member_name_bytes).hexdigest(),
            "type": entry_type,
            "crc32": f"{info.CRC:08x}",
            "compressedSize": info.compress_size,
            "uncompressedSize": info.file_size,
            "memberSha256": member_sha256,
            "compressionMethod": info.compress_type,
            "flags": info.flag_bits,
            "dateTime": list(info.date_time),
            "createdBySystem": info.create_system,
            "createdByVersion": info.create_version,
            "minimumExtractVersion": info.extract_version,
            "internalAttributes": info.internal_attr,
            "externalAttributes": f"0x{info.external_attr:08x}",
            "headerOffset": info.header_offset,
            "extra": {"size": len(info.extra), "sha256": hashlib.sha256(info.extra).hexdigest()},
            "comment": {"size": len(info.comment), "sha256": hashlib.sha256(info.comment).hexdigest()},
        })
    order_hash = hashlib.sha256()
    for info in package.infolist():
        encoded_name = info.orig_filename.encode("utf-8", errors="replace")
        order_hash.update(len(encoded_name).to_bytes(4, "big"))
        order_hash.update(encoded_name)
    archive_comment = package.comment
    return {
        "size": size,
        "sha256": sha256,
        "entryCount": len(members),
        "entryOrderSha256": order_hash.hexdigest(),
        "centralDirectoryOffset": package.start_dir,
        "archiveComment": {"size": len(archive_comment), "sha256": hashlib.sha256(archive_comment).hexdigest()},
        "members": members,
    }


def _ohos_hap_mismatch_report(standalone, embedded):
    standalone_members = {member["nameSha256"]: member for member in standalone["members"]}
    embedded_members = {member["nameSha256"]: member for member in embedded["members"]}
    standalone_names, embedded_names = set(standalone_members), set(embedded_members)
    added = [embedded_members[key] for key in sorted(embedded_names - standalone_names)]
    removed = [standalone_members[key] for key in sorted(standalone_names - embedded_names)]
    comparisons = []
    content_changes = metadata_changes = 0
    for name in sorted(standalone_names & embedded_names):
        first, second = standalone_members[name], embedded_members[name]
        meaningful_first = {key: value for key, value in first.items() if key != "headerOffset"}
        meaningful_second = {key: value for key, value in second.items() if key != "headerOffset"}
        if meaningful_first == meaningful_second:
            continue
        same_payload = (first["memberSha256"], first["uncompressedSize"], first["type"]) == (
            second["memberSha256"], second["uncompressedSize"], second["type"])
        if not same_payload:
            content_changes += 1
            change = "payload-or-type-changed"
        else:
            metadata_changes += 1
            change = "metadata-only"
        comparisons.append({"change": change, "name": first["name"], "nameSha256": name,
                            "standalone": first, "embedded": second})
    comparisons.sort(key=lambda item: (item["change"] == "metadata-only", item["name"], item["nameSha256"]))
    archive_metadata_changes = {
        key: {"standalone": standalone[key], "embedded": embedded[key]}
        for key in ("size", "entryCount", "entryOrderSha256", "centralDirectoryOffset", "archiveComment")
        if standalone[key] != embedded[key]
    }
    if added or removed or content_changes:
        classification = "member-content-difference"
    elif metadata_changes:
        classification = "metadata-only-difference"
    elif archive_metadata_changes:
        classification = "archive-only-byte-difference"
    else:
        classification = "unclassified-archive-byte-difference"
    return {
        "schema": 1,
        "classification": classification,
        "acceptance": "rejected-exact-byte-mismatch",
        "memberPayloadsEqual": not (added or removed or content_changes),
        "standalone": {key: value for key, value in standalone.items() if key != "members"},
        "embedded": {key: value for key, value in embedded.items() if key != "members"},
        "addedMemberCount": len(added),
        "removedMemberCount": len(removed),
        "addedMembers": added,
        "removedMembers": removed,
        "changedPayloadCount": content_changes,
        "metadataOnlyMemberCount": metadata_changes,
        "archiveMetadataChanges": archive_metadata_changes,
        "totalComparedMembers": len(standalone_names & embedded_names),
        "memberComparisons": comparisons,
    }


def _emit_ohos_hap_mismatch_diagnostic(report):
    # Keep hosted logs useful but bounded even if an archive contains many
    # changed members. Names and metadata hashes are safe; payload bytes are not emitted.
    full_comparisons = len(report["memberComparisons"])
    full_added = len(report["addedMembers"])
    full_removed = len(report["removedMembers"])
    while True:
        report["omittedMemberComparisons"] = full_comparisons - len(report["memberComparisons"])
        report["omittedAddedMembers"] = full_added - len(report["addedMembers"])
        report["omittedRemovedMembers"] = full_removed - len(report["removedMembers"])
        rendered = json.dumps(report, separators=(",", ":"), ensure_ascii=True)
        if len((OHOS_HAP_DIAGNOSTIC_PREFIX + rendered + "\n").encode("utf-8")) <= OHOS_HAP_DIAGNOSTIC_MAX_BYTES:
            print(OHOS_HAP_DIAGNOSTIC_PREFIX + rendered, flush=True)
            return
        if report["memberComparisons"]:
            report["memberComparisons"] = report["memberComparisons"][:len(report["memberComparisons"]) // 2]
        elif report["addedMembers"]:
            report["addedMembers"] = report["addedMembers"][:len(report["addedMembers"]) // 2]
        elif report["removedMembers"]:
            report["removedMembers"] = report["removedMembers"][:len(report["removedMembers"]) // 2]
        else:
            minimal = {
                "schema": 1,
                "classification": report["classification"],
                "acceptance": "rejected-exact-byte-mismatch",
                "memberPayloadsEqual": report["memberPayloadsEqual"],
                "standalone": report["standalone"],
                "embedded": report["embedded"],
                "addedMemberCount": report["addedMemberCount"],
                "removedMemberCount": report["removedMemberCount"],
                "changedPayloadCount": report["changedPayloadCount"],
                "metadataOnlyMemberCount": report["metadataOnlyMemberCount"],
                "totalComparedMembers": report["totalComparedMembers"],
                "diagnosticTruncated": True,
            }
            rendered = json.dumps(minimal, separators=(",", ":"), ensure_ascii=True)
            if len((OHOS_HAP_DIAGNOSTIC_PREFIX + rendered + "\n").encode("utf-8")) > OHOS_HAP_DIAGNOSTIC_MAX_BYTES:
                raise RuntimeError("OHOS HAP diagnostic limit is too small for its summary")
            print(OHOS_HAP_DIAGNOSTIC_PREFIX + rendered, flush=True)
            return


def inspect_ohos_app(context, app_path, expected_hap):
    required_file(app_path)
    if not zipfile.is_zipfile(app_path):
        raise RuntimeError("Hvigor assembleApp output is not a ZIP .app archive")
    with zipfile.ZipFile(app_path) as package:
        names = inspect_zip_entries(package, "OHOS APP")
        if ".pages.info" in names:
            raise RuntimeError("OHOS APP contains signing metadata; an unsigned APP is required")
        pack_infos = [name for name in names if PurePosixPath(name).name == "pack.info"]
        if len(pack_infos) != 1:
            raise RuntimeError("OHOS APP must contain exactly one pack.info")
        packed_identity = json.loads(package.read(pack_infos[0]))
        if packed_identity.get("summary", {}).get("app", {}).get("bundleName") != OHOS_BUNDLE_NAME:
            raise RuntimeError("OHOS APP bundle name differs from the SQL application ID")
        hap_names = [name for name in names if name.lower().endswith(".hap")]
        if len(hap_names) != 1:
            raise RuntimeError("OHOS APP must contain exactly one entry HAP")
        embedded_hap = package.read(hap_names[0])
        standalone_path = required_file(expected_hap)
        standalone_sha256 = digest(standalone_path)
        standalone_size = standalone_path.stat().st_size
        embedded_sha256 = hashlib.sha256(embedded_hap).hexdigest()
        if embedded_sha256 != standalone_sha256:
            # Validate both HAPs before diagnostic member reads. Unsafe names,
            # duplicates, symlinks and CRC errors retain their own failures.
            with zipfile.ZipFile(io.BytesIO(embedded_hap)) as hap, zipfile.ZipFile(standalone_path) as standalone:
                inspect_zip_entries(hap, "embedded OHOS HAP")
                inspect_zip_entries(standalone, "standalone OHOS HAP")
                try:
                    embedded_snapshot = _ohos_hap_archive_snapshot(
                        hap, size=len(embedded_hap), sha256=embedded_sha256)
                    standalone_snapshot = _ohos_hap_archive_snapshot(
                        standalone, size=standalone_size, sha256=standalone_sha256)
                    _emit_ohos_hap_mismatch_diagnostic(
                        _ohos_hap_mismatch_report(standalone_snapshot, embedded_snapshot))
                except Exception:
                    # Do not print exception text: it can include raw ZIP names.
                    fallback = OHOS_HAP_DIAGNOSTIC_PREFIX + json.dumps({
                        "schema": 1, "diagnosticUnavailable": "snapshot-or-render-failed",
                        "standalone": {"size": standalone_size, "sha256": standalone_sha256},
                        "embedded": {"size": len(embedded_hap), "sha256": embedded_sha256},
                    }, separators=(",", ":"))
                    try:
                        if len((fallback + "\n").encode("utf-8")) <= OHOS_HAP_DIAGNOSTIC_MAX_BYTES:
                            print(fallback, flush=True)
                    except Exception:
                        pass
            raise RuntimeError("OHOS APP entry HAP differs from the standalone unsigned HAP")
        with zipfile.ZipFile(io.BytesIO(embedded_hap)) as hap:
            hap_report = inspect_ohos_hap(context, hap)
        standalone_report = context.manifest.get("ohosHapInspection")
        if not isinstance(standalone_report, dict) or hap_report != standalone_report:
            raise RuntimeError("OHOS APP entry HAP differs from the standalone HAP inspection")
    return {"bundleName": OHOS_BUNDLE_NAME, "nestedHap": hap_names[0],
            "nestedHapSha256": hashlib.sha256(embedded_hap).hexdigest(),
            "standaloneHapSha256": standalone_sha256,
            "nestedHapInspection": hap_report, "entryCount": len(names)}


def copy_ohos_packages(context, hap_source, app_source, destination, base):
    destination = Path(destination)
    expected = context.manifest.get("ohosOutputs", {})
    sources = {"hap": Path(hap_source), "app": Path(app_source)}
    extensions = {"hap": ".hap", "app": ".app"}
    inventory = {}
    for kind, source in sources.items():
        required_file(source)
        expected_digest = expected.get(kind, {}).get("sha256")
        if not HEX64.fullmatch(str(expected_digest or "")) or digest(source) != expected_digest:
            raise RuntimeError(f"Unsigned OHOS {kind.upper()} changed after inspection")
        target = destination / f"{base}-unsigned{extensions[kind]}"
        if target.exists():
            raise RuntimeError(f"Refusing to overwrite an OHOS package output: {target.name}")
        shutil.copy2(source, target)
        copied_digest = digest(target)
        if copied_digest != expected_digest:
            raise RuntimeError(f"Copied OHOS {kind.upper()} differs from the inspected output")
        inventory[kind] = {"path": "packages/" + target.name, "size": target.stat().st_size, "sha256": copied_digest}
    if set(inventory) != {"hap", "app"}:
        raise RuntimeError("OHOS release package inventory must contain exactly one HAP and one APP")
    context.manifest.setdefault("ohosOutputs", {})["packages"] = inventory
    return inventory


def ohos_app_outputs():
    root = ROOT / "build/ohos/app"
    if not root.is_dir():
        return []
    return sorted(path for path in root.glob("*.app") if path.is_file())


def build_ohos_app(context, env):
    if context.manifest.get("ohosProfile", {}).get("unsigned") is not True:
        raise RuntimeError("OHOS APP build requires the sanitized unsigned profiles")
    toolchain_receipt = context.manifest.get("inputs", {}).get("ohosTools", {})
    if toolchain_receipt.get("sha256") != context.lock["ohosTools"]["sha256"]:
        raise RuntimeError("OHOS APP build requires the pinned command-line tools receipt")
    toolchain_root = context.work / "ohos-tools/command-line-tools"
    sdk_home = toolchain_root / "sdk"
    if Path(os.environ.get("HOS_SDK_HOME", "")).resolve() != sdk_home.resolve():
        raise RuntimeError("OHOS SDK environment differs from the pinned application toolchain")
    project_hvigor = ROOT / "ohos/hvigorw"
    if project_hvigor.exists() or project_hvigor.is_symlink():
        raise RuntimeError("Unexpected project-local hvigorw wrapper could override the pinned OHOS tool")
    hvigor = toolchain_root / "bin/hvigorw"
    selected_hvigor = shutil.which("hvigorw")
    if not hvigor.is_file() or not selected_hvigor or Path(selected_hvigor).resolve() != hvigor.resolve():
        raise RuntimeError("PATH does not select hvigorw from the pinned OHOS command-line tools")
    if ohos_app_outputs():
        raise RuntimeError("Refusing to use or overwrite a pre-existing OHOS APP output")
    context.flutter("build", "app", "--release", "--target", "lib/main.dart", "--no-pub", "--no-codesign",
                    "--target-platform", "ohos-arm64", name="ohos-assemble-app", env=env)
    outputs = ohos_app_outputs()
    expected_output = ROOT / "build/ohos/app/ohos-default-unsigned.app"
    if outputs != [expected_output]:
        raise RuntimeError(f"Expected only the current unsigned APP at {expected_output.relative_to(ROOT)}, found {len(outputs)} candidates")
    app = required_file(expected_output)
    if app.is_symlink():
        raise RuntimeError("Hvigor APP output must be a regular file, not a symlink")
    if not zipfile.is_zipfile(app):
        raise RuntimeError("Hvigor assembleApp output is not a ZIP .app archive")
    final_pack = ohos_app_pack.finish_ohos_app(
        context, env, app, root=ROOT, inspect_zip_entries=inspect_zip_entries)
    context.manifest["ohosAppBuild"] = {
        "task": "assembleApp", "invocation": "flutter build app --release --target lib/main.dart --no-pub --no-codesign --target-platform ohos-arm64",
        "tool": str(hvigor), "toolchainRoot": str(toolchain_root), "output": str(app), "unsigned": True,
        "finalPack": final_pack,
    }
    context.save()
    return app


def inspect_mobile(context):
    if context.platform == "android":
        source = required_file(ROOT / "build/app/outputs/flutter-apk/app-release.apk")
        libraries = ("libqfli_mysqld_exec.so", "libqfli_mysql_launcher_exec.so", "libqfli_mysql_bridge.so", "libc++_shared.so", "libflutter.so", "libapp.so", "libqfli_sqlite.so")
        prefix = f"lib/{context.arch}/"
    else:
        source = required_file(ROOT / "ohos/entry/build/default/outputs/default/entry-default-unsigned.hap")
        app_path = Path(context.manifest.get("ohosAppBuild", {}).get("output", ""))
        if not app_path.is_file():
            raise RuntimeError("Inspected OHOS APP output is missing")
        if digest(source) != context.manifest.get("ohosOutputs", {}).get("hap", {}).get("sha256"):
            raise RuntimeError("Unsigned OHOS HAP changed after the application build")
        if digest(app_path) != context.manifest.get("ohosOutputs", {}).get("app", {}).get("sha256"):
            raise RuntimeError("Unsigned OHOS APP changed after assembleApp")
        with zipfile.ZipFile(source) as hap:
            hap_inspection = inspect_ohos_hap(context, hap)
        context.manifest["ohosHapInspection"] = hap_inspection
        app_inspection = inspect_ohos_app(context, app_path, source)
        context.manifest["ohosAppInspection"] = app_inspection
        context.manifest["checksRun"] += ["ohos_unsigned_release_hap_identity_native_assets_permissions",
                                           "ohos_unsigned_app_identity_nested_hap"]
        context.manifest["ohosUnsigned"] = True
        context.manifest["ohosBundleName"] = OHOS_BUNDLE_NAME
        context.manifest["nativeLibraries"] = [
            {"path": path, **inspection}
            for path, inspection in hap_inspection["nativeLibraries"].items()
        ]
        write_json(context.reports / "native-libraries.json", context.manifest["nativeLibraries"])
        return source, app_path

    receipts = []
    with zipfile.ZipFile(source) as package:
        names = package.namelist()
        if len(names) != len(set(names)):
            raise RuntimeError("Duplicate entries in Android APK")
        for name in names:
            if name.startswith("lib/") and name.endswith(".so") and not name.startswith(prefix):
                raise RuntimeError(f"Unexpected packaged ABI: {name}")
        for name in libraries:
            target = prefix + name
            if target not in names:
                raise RuntimeError(f"Required native library absent: {target}")
            receipts.append({"path": target, **inspect_elf(package.read(target), context.arch, android=True)})
        for suffix in (f"assets/mysql-{context.arch}.json", f"assets/mysql-{context.arch}.zip"):
            if suffix not in names:
                raise RuntimeError(f"Missing Android Oracle resources: {suffix}")
        sdk = Path(os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT", ""))
        tools = sorted((sdk / "build-tools").glob("*/apksigner*"))
        if not tools:
            raise RuntimeError("Android build-tools apksigner is required")
        aapt = tools[-1].parent / "aapt"
        if not aapt.is_file():
            raise RuntimeError("Android build-tools aapt is required to verify the APK package ID")
        badging = context.command([aapt, "dump", "badging", source], "apk-package-id")
        package_id = android_application_id(badging)
        context.manifest["androidApplicationId"] = package_id
        context.command([tools[-1], "verify", "--verbose", "--print-certs", source], "apk-signature")
        inspect_assets(context, names, package.read)
    write_json(context.reports / "native-libraries.json", receipts)
    context.manifest["nativeLibraries"] = receipts
    return source


def desktop_required(platform):
    common = ("data/icudtl.dat", "qfli_mysql/LICENSE", "qfli_mysql/share/english/errmsg.sys")
    if platform == "windows":
        return common + ("qfli_sql.exe", "flutter_windows.dll", "qfli_sqlite.dll", "data/app.so", "qfli_mysql/bin/mysqld.exe", "qfli_mysql/bin/qfli_mysql_launcher.exe", "qfli_mysql/bin/qfli_mysql_bridge.dll", "qfli_mysql/bin/libmysql.dll", "qfli_mysql/runtime.json")
    if platform == "linux":
        return common + ("qfli_sql", "lib/libflutter_linux_gtk.so", "lib/libapp.so", "lib/libqfli_sqlite.so", "qfli_mysql/bin/mysqld", "qfli_mysql/bin/qfli_mysql_launcher", "qfli_mysql/lib/libqfli_mysql_bridge.so", "qfli_mysql/lib/libmysqlclient.so")
    raise ValueError("Not a flat desktop platform")


def inspect_linux_dependencies(context, bundle, env):
    checked = []
    bridge = "qfli_mysql/lib/libqfli_mysql_bridge.so"
    dependencies = context.command(["ldd", bundle / bridge], "linux-bridge-dependencies", env=env)
    if "not found" in dependencies:
        raise RuntimeError("Packaged Linux bridge has unresolved dependencies")
    client_lines = [line for line in dependencies.splitlines() if "libmysqlclient" in line]
    if not client_lines or not all(str(bundle / "qfli_mysql") in line for line in client_lines):
        raise RuntimeError("Linux bridge resolves Oracle MySQL outside the application bundle")
    checked.append(bridge)
    for name in ("qfli_mysql/bin/mysqld", "qfli_mysql/bin/qfli_mysql_launcher"):
        output = context.command(["ldd", bundle / name], "linux-dependencies-" + Path(name).name, env=env)
        if "not found" in output:
            raise RuntimeError(f"Packaged Linux executable has unresolved dependencies: {name}")
        checked.append(name)
    context.manifest["linuxDependencyInspectionPaths"] = checked
    context.manifest["linuxDependencyInspectionCount"] = len(checked)
    context.manifest["checksNotRun"].append("linux_full_bundle_dependency_closure")


def inspect_desktop(context, bundle):
    for name in desktop_required(context.platform):
        required_file(bundle / name)
    for name in ("data/flutter_assets", "qfli_mysql/lib/plugin"):
        required_directory(bundle / name)
    paths = [path for path in bundle.rglob("*") if path.is_file()]
    inspect_assets(context, [p.relative_to(bundle).as_posix() for p in paths], lambda name: (bundle / name).read_bytes())
    if context.platform == "windows":
        for name in ("qfli_sql.exe", "flutter_windows.dll", "qfli_sqlite.dll", "qfli_mysql/bin/mysqld.exe", "qfli_mysql/bin/qfli_mysql_launcher.exe", "qfli_mysql/bin/qfli_mysql_bridge.dll", "qfli_mysql/bin/libmysql.dll"):
            inspect_pe(bundle / name)
        mysqld = bundle / "qfli_mysql/bin/mysqld.exe"
        env = os.environ.copy()
    else:
        for name in ("qfli_sql", "lib/libflutter_linux_gtk.so", "lib/libapp.so", "lib/libqfli_sqlite.so", "qfli_mysql/bin/mysqld", "qfli_mysql/bin/qfli_mysql_launcher", "qfli_mysql/lib/libqfli_mysql_bridge.so"):
            inspect_elf((bundle / name).read_bytes(), "x64")
        for name in ("qfli_sql", "qfli_mysql/bin/mysqld", "qfli_mysql/bin/qfli_mysql_launcher"):
            if not os.access(bundle / name, os.X_OK):
                raise RuntimeError(f"Packaged executable has no executable mode: {name}")
        mysqld = bundle / "qfli_mysql/bin/mysqld"
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"] = str(bundle / "qfli_mysql/lib") + os.pathsep + str(bundle / "qfli_mysql/lib/private")
        inspect_linux_dependencies(context, bundle, env)
    output = context.command([mysqld, "--no-defaults", "--version"], "packaged-mysql-version", env=env)
    if not re.search(r"\b8\.4\.6\b", output):
        raise RuntimeError("Packaged Oracle mysqld does not report 8.4.6")
    context.manifest["checksRun"].append("packaged_mysqld_version_8.4.6")


def windows_installer(context, bundle, destination, version):
    iscc = shutil.which("ISCC.exe") or shutil.which("iscc")
    if not iscc:
        candidates = [Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)")) / "Inno Setup 6/ISCC.exe"]
        iscc = next((str(p) for p in candidates if p.is_file()), None)
    if not iscc:
        raise RuntimeError("Inno Setup 6 ISCC.exe is required; a ZIP is not an installer")
    # The installer embeds the complete inspected bundle, preserves user data,
    # creates Start Menu entries, and provides the native uninstall registration.
    destination = Path(destination)
    script = context.work / "QFLISQLab.iss"
    quote = lambda value: str(value).replace('"', '""')
    script.write_text(
        '[Setup]\nAppId={{DDE01E68-1388-489F-9A3C-835DDF4AC048}\n'
        f'AppName=QFLISQLab\nAppVersion={version}\nAppPublisher=QFLIStudio\n'
        'DefaultDirName={localappdata}\\Programs\\QFLISQLab\nPrivilegesRequired=lowest\n'
        'ArchitecturesAllowed=x64compatible\nArchitecturesInstallIn64BitMode=x64compatible\n'
        'UninstallDisplayIcon={app}\\qfli_sql.exe\nDefaultGroupName=QFLISQLab\n'
        f'OutputDir={quote(destination.parent)}\nOutputBaseFilename={destination.stem}\n'
        'Compression=lzma2\nSolidCompression=yes\nWizardStyle=modern\n'
        f'LicenseFile={quote(ROOT / "LICENSE")}\n[Files]\n'
        f'Source: "{quote(bundle)}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs\n'
        '[Icons]\nName: "{group}\\QFLISQLab"; Filename: "{app}\\qfli_sql.exe"\n'
        '[Run]\nFilename: "{app}\\qfli_sql.exe"; Description: "Launch QFLISQLab"; Flags: nowait postinstall skipifsilent\n', encoding="utf-8")
    context.command([iscc, script], "windows-installer")
    required_file(destination)
    # A 64-bit target installer may legitimately use a 32-bit setup bootstrap.
    if destination.read_bytes()[:2] != b"MZ":
        raise RuntimeError("Inno Setup did not create a PE installer")
    context.manifest["prerequisites"] = ["Microsoft Visual C++ 2015-2022 x64 runtime", "Windows x64"]
    context.manifest["checksRun"].append("inno_setup_compilation_of_complete_inspected_bundle")
    context.manifest["checksNotRun"].append("Windows_installer_execution_and_SmartScreen_acceptance")


def linux_installer(context, bundle, destination, version, build_number):
    root = context.work / "deb-root"
    if root.exists():
        raise RuntimeError("Debian packaging requires a fresh staging root")
    app = root / "opt/qflisqlab"
    shutil.copytree(bundle, app, symlinks=True)
    (root / "DEBIAN").mkdir()
    (root / "DEBIAN/control").write_text(
        f"Package: qflisqlab\nVersion: {version}-{build_number}\nSection: devel\nPriority: optional\nArchitecture: amd64\n"
        "Maintainer: QFLIStudio <noreply@qfli.studio>\n"
        "Depends: libc6 (>= 2.39), libgtk-3-0t64, libstdc++6, libgcc-s1, libnuma1, zlib1g\n"
        "Description: QFLISQLab offline SQL workbench\n Includes Oracle MySQL 8.4.6 and SQLite. Unsigned CI installer.\n", encoding="utf-8")
    (root / "usr/bin").mkdir(parents=True)
    launcher = root / "usr/bin/qflisqlab"
    launcher.write_text('#!/bin/sh\nexec /opt/qflisqlab/qfli_sql "$@"\n', encoding="utf-8")
    launcher.chmod(0o755)
    applications = root / "usr/share/applications"
    applications.mkdir(parents=True)
    (applications / "qflisqlab.desktop").write_text("[Desktop Entry]\nType=Application\nName=QFLISQLab\nExec=qflisqlab\nIcon=qflisqlab\nTerminal=false\nCategories=Development;Database;\n", encoding="utf-8")
    icons = root / "usr/share/icons/hicolor/512x512/apps"
    icons.mkdir(parents=True)
    shutil.copy2(ROOT / "assets/app_icon.png", icons / "qflisqlab.png")
    docs = root / "usr/share/doc/qflisqlab"
    docs.mkdir(parents=True)
    shutil.copy2(ROOT / "LICENSE", docs / "copyright")
    context.command(["dpkg-deb", "--root-owner-group", "--build", root, destination], "linux-deb-build")
    context.command(["dpkg-deb", "--info", destination], "linux-deb-info")
    extracted = context.work / "deb-roundtrip"
    context.command(["dpkg-deb", "--extract", destination, extracted], "linux-deb-extract")
    verify_tree(bundle, extracted / "opt/qflisqlab")
    required_file(extracted / "usr/share/applications/qflisqlab.desktop")
    if not os.access(extracted / "usr/bin/qflisqlab", os.X_OK):
        raise RuntimeError("Debian launcher is not executable")
    context.manifest["prerequisites"] = ["Ubuntu 24.04 amd64 or compatible glibc 2.39/GTK3 t64 host", "dependencies declared in DEBIAN/control"]
    context.manifest["checksRun"].append("debian_archive_extraction_and_complete_bundle_roundtrip")


def verify_tree(source, destination):
    source, destination = Path(source), Path(destination)
    paths = [p for p in source.rglob("*") if p.is_file() or p.is_symlink()]
    for path in paths:
        target = destination / path.relative_to(source)
        if path.is_symlink():
            if not target.is_symlink() or os.readlink(path) != os.readlink(target):
                raise RuntimeError(f"Packaged symlink changed: {path.relative_to(source)}")
        elif not target.is_file() or digest(path) != digest(target):
            raise RuntimeError(f"Packaged file differs: {path.relative_to(source)}")
        elif os.name != "nt" and (path.stat().st_mode & 0o111) != (target.stat().st_mode & 0o111):
            raise RuntimeError(f"Packaged executable mode changed: {path.relative_to(source)}")
    expected = {p.relative_to(source).as_posix() for p in paths}
    actual = {p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file() or p.is_symlink()}
    if expected != actual:
        raise RuntimeError("Packaged bundle has extra or missing files")


def inspect_ios_sqlite_exports(context, executable):
    # The static pod links into Runner, and Dart uses DynamicLibrary.process().
    # Inspect the runtime export trie after the configured non-global strip.
    # Default executable stripping can prune this trie as well as nlist symbols.
    output = context.command(
        ["xcrun", "dyld_info", "-arch", "arm64", "-exports", executable], "ios-sqlite-exports")
    lines = [line.strip() for line in output.splitlines() if line.strip()] if isinstance(output, str) else []
    if (len(lines) < 3 or lines[0] != f"{executable} [arm64]:"
            or lines[1] != "-exports:" or lines[2].split() != ["offset", "symbol"]):
        raise RuntimeError("Malformed iOS Runner arm64 dyld export list")
    defined = []
    for line in lines[3:]:
        # dyld_info may print additional sections such as -rpaths after exports.
        if re.fullmatch(r"-[a-z_]+:", line):
            break
        entry = re.fullmatch(r"0x([0-9a-fA-F]{1,16})[ \t]+(\S+)(?:[ \t]+(\[[^\r\n]+\]))?", line)
        if entry:
            # Require a regular definition, not a weak/absolute/TLS/resolver entry.
            if entry.group(3) is None and int(entry.group(1), 16) != 0:
                defined.append(entry.group(2))
        elif not re.fullmatch(r"\[re-export\][ \t]+\S+[ \t]+\(.+\)", line):
            raise RuntimeError("Malformed iOS Runner arm64 dyld export list")
    for symbol in IOS_SQLITE_REQUIRED_EXPORTS:
        if defined.count(symbol) != 1:
            raise RuntimeError(f"iOS application has no linked SQLite bridge export: {symbol}")


def inspect_apple(context):
    architecture = "x86_64" if context.arch == "x64" else "arm64"
    if context.platform == "ios":
        source = ROOT / "build/ios/archive/Runner.xcarchive"
        app = source / "Products/Applications/Runner.app"
        info = plistlib.loads(required_file(app / "Info.plist").read_bytes())
        executable = required_file(app / info["CFBundleExecutable"])
        context.command(["lipo", executable, "-verify_arch", "arm64"], "ios-architecture")
        inspect_ios_sqlite_exports(context, executable)
        if any(app.rglob("embedded.mobileprovision")):
            raise RuntimeError("Unsigned iOS package unexpectedly contains a provisioning profile")
        context.command(["xcrun", "vtool", "-show-build", executable], "ios-minimum-os")
    else:
        source = ROOT / "build/macos/Build/Products/Release/QFLISQLab.app"
        app = source
        info = plistlib.loads(required_file(app / "Contents/Info.plist").read_bytes())
        executable = required_file(app / "Contents/MacOS" / info["CFBundleExecutable"])
        helper = app / f"Contents/Helpers/QfliMySql-{context.arch}.app"
        for path in (executable, helper / "Contents/MacOS/mysqld", helper / "Contents/MacOS/qfli_mysql_launcher", helper / "Contents/Frameworks/libqfli_mysql_bridge.dylib"):
            context.command(["lipo", required_file(path), "-verify_arch", architecture], "macos-arch-" + path.name)
        required_file(app / "Contents/Resources/qfli-mysql-runtime.json")
        context.command(["codesign", "--verify", "--deep", "--strict", app], "macos-signature")
        actual_minimum = info.get("LSMinimumSystemVersion")
        if actual_minimum != context.manifest["macos"]["appliedDeploymentTarget"]:
            raise RuntimeError("Packaged macOS minimum version differs from the recorded deployment target")
    paths = [p for p in app.rglob("*") if p.is_file()]
    inspect_assets(context, [p.relative_to(app).as_posix() for p in paths], lambda name: (app / name).read_bytes())
    return source


def macos_installer(context, app, destination):
    staging = context.work / "dmg-root"
    staging.mkdir()
    copied = staging / app.name
    shutil.copytree(app, copied, symlinks=True)
    (staging / "Applications").symlink_to("/Applications")
    (staging / "INSTALLATION.txt").write_text("Drag QFLISQLab.app to Applications. This CI application is ad hoc signed, not notarized. Gatekeeper approval may be required. Do not disable platform security globally.\n", encoding="utf-8")
    context.command(["hdiutil", "create", "-volname", "QFLISQLab", "-srcfolder", staging, "-ov", "-format", "UDZO", destination], "macos-dmg-create")
    context.command(["hdiutil", "verify", destination], "macos-dmg-verify")
    mount = context.work / "dmg-mount"
    mount.mkdir()
    context.command(["hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", mount, destination], "macos-dmg-attach")
    try:
        verify_tree(app, mount / app.name)
        context.command(["codesign", "--verify", "--deep", "--strict", mount / app.name], "macos-dmg-signature")
        if not (mount / "Applications").is_symlink():
            raise RuntimeError("DMG has no Applications install shortcut")
    finally:
        context.command(["hdiutil", "detach", mount], "macos-dmg-detach")
    context.manifest["checksRun"].append("dmg_readonly_mount_complete_bundle_and_signature_roundtrip")
    context.manifest["checksNotRun"].append("macOS_notarization_and_Gatekeeper_acceptance")


def inspect(context):
    if not context.manifest.get("built"):
        raise RuntimeError("Inspection requires a completed application build")
    if (context.output / "packages").exists():
        raise RuntimeError("Refusing to replace previous application packages")
    version, build_number = version_from_pubspec((ROOT / "pubspec.yaml").read_text(encoding="utf-8"))
    context.manifest["version"] = version + "+" + build_number
    temporary = context.work / "inspected-packages"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir()
    base = f"QFLISQLab-{version}-{context.platform}-{context.arch}"
    if context.platform == "android":
        source = inspect_mobile(context)
        shutil.copy2(source, temporary / (base + PACKAGE_SUFFIXES[context.platform]))
    elif context.platform == "ohos":
        hap_source, app_source = inspect_mobile(context)
        copy_ohos_packages(context, hap_source, app_source, temporary, base)
    elif context.platform == "ios":
        source = inspect_apple(context)
        destination = temporary / (base + "-unsigned.xcarchive.zip")
        context.command(["ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", source, destination], "ios-archive-package")
        roundtrip = context.work / "ios-roundtrip"
        context.command(["ditto", "-x", "-k", destination, roundtrip], "ios-archive-extract")
        verify_tree(source, roundtrip / source.name)
    elif context.platform == "macos":
        macos_installer(context, inspect_apple(context), temporary / (base + ".dmg"))
    else:
        bundle = ROOT / ("build/windows/x64/runner/Release" if context.platform == "windows" else "build/linux/x64/release/bundle")
        inspect_desktop(context, bundle)
        if context.platform == "windows":
            windows_installer(context, bundle, temporary / (base + "-setup.exe"), version)
        else:
            linux_installer(context, bundle, temporary / (base + ".deb"), version, build_number)
    for name, expected in context.manifest.get("protectedSources", {}).items():
        if digest(ROOT / name) != expected:
            record_protected_source_diff(context, name, "inspect")
            raise RuntimeError(f"Inspection detected a changed Xcode project: {name}")
    files = list(temporary.iterdir())
    if not files or any(not p.is_file() or p.stat().st_size == 0 for p in files):
        raise RuntimeError("No real installer/application archive was produced")
    (context.output / "packages").mkdir()
    context.packages_owned = True
    context.manifest["packages"] = []
    for path in files:
        target = context.output / "packages" / path.name
        shutil.move(str(path), target)
        context.manifest["packages"].append({"path": "packages/" + target.name, "size": target.stat().st_size, "sha256": digest(target)})
    licenses = context.output / "licenses"
    licenses.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "LICENSE", licenses / "LICENSE")
    context.manifest["checksRun"] += ["required_native_files_and_architecture", "source_bound_flutter_assets", "protected_xcode_projects_unchanged", "package_structure_inspection"]
    context.manifest["inspectionComplete"] = True
    context.save()


def write_checksums(output):
    output = Path(output)
    files = [p for p in sorted(output.rglob("*")) if p.is_file() and p.name != "SHA256SUMS"]
    (output / "SHA256SUMS").write_text("".join(f"{digest(path)}  {path.relative_to(output).as_posix()}\n" for path in files), encoding="utf-8", newline="\n")


def cleanup_packages(context):
    """Remove only package output owned by this run's manifest."""
    packages = context.output / "packages"
    owned = context.packages_owned or bool(context.manifest.get("inspectionComplete")) or bool(context.manifest.get("packages"))
    if packages.exists() and owned:
        shutil.rmtree(packages)
    if owned:
        (context.output / "SHA256SUMS").unlink(missing_ok=True)


def finalize(context, job_status):
    good = job_status == "success" and context.manifest.get("inspectionComplete") is True
    try:
        if good:
            packages = context.manifest.get("packages", [])
            if not packages:
                raise RuntimeError("Successful finalization requires inspected application packages")
            actual = {p.relative_to(context.output).as_posix() for p in (context.output / "packages").rglob("*") if p.is_file()}
            if actual != {p["path"] for p in packages}:
                raise RuntimeError("Package inventory changed after inspection")
            if context.platform == "ohos":
                ohos_packages = context.manifest.get("ohosOutputs", {}).get("packages", {})
                if set(ohos_packages) != {"hap", "app"}:
                    raise RuntimeError("Successful OHOS finalization requires one HAP and one APP")
                for kind, entry in ohos_packages.items():
                    if entry not in packages:
                        raise RuntimeError(f"OHOS {kind.upper()} is absent from the application package inventory")
            for entry in packages:
                path = required_file(context.output / entry["path"])
                if path.stat().st_size != entry["size"] or digest(path) != entry["sha256"]:
                    raise RuntimeError("Package changed after inspection")
            for name, expected in context.manifest.get("protectedSources", {}).items():
                if digest(ROOT / name) != expected:
                    record_protected_source_diff(context, name, "finalize")
                    raise RuntimeError(f"Protected Xcode project changed: {name}")
        else:
            raise RuntimeError(f"Application package is incomplete (job={job_status}, inspection={context.manifest.get('inspectionComplete', False)})")
    except Exception:
        cleanup_packages(context)
        context.manifest.update(status="failure", packages=[], applicationPackage=False)
        context.save()
        raise
    context.manifest.update(status="success", applicationPackage=True, finalizedAt=datetime.now(timezone.utc).isoformat())
    # Store only the public resolved lock, not environment variables or tokens.
    shutil.copy2(context.lock_path, context.reports / "app_inputs.used.lock.json")
    context.save()
    write_checksums(context.output)
    verified_files = verify_checksums(context.output)
    package_paths = {entry["path"] for entry in context.manifest["packages"]}
    if not package_paths <= verified_files:
        raise RuntimeError("Final checksum verification omitted application package inventory")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(f"### {context.artifact}\n\nInspected CI package, not device acceptance.\n\nSigning: `{SIGNING[context.platform]}`.\n\n")
            if context.platform in ("ios", "ohos"):
                stream.write("**Not installable until signed and provisioned with your own credentials.**\n\n")
            for entry in context.manifest["packages"]:
                stream.write(f"- `{entry['path']}` — SHA-256 `{entry['sha256']}`\n")
            if context.platform == "macos":
                stream.write(f"\nRequires macOS {context.manifest['macos']['appliedDeploymentTarget']} or later. Not notarized.\n")
    github = context.manifest["github"]
    package_receipt = {
        "schema": 1,
        "artifact": context.manifest["artifact"],
        "platform": context.manifest["platform"],
        "sourceCommit": context.manifest["sourceCommit"],
        "coreCommit": context.manifest["core"]["commit"],
        "runId": github["runId"],
        "runAttempt": github["runAttempt"],
        "packages": [dict(entry) for entry in context.manifest["packages"]],
    }
    print("QFLI_PACKAGE_RECEIPT " + json.dumps(package_receipt, separators=(",", ":"), ensure_ascii=False), flush=True)
    return context.manifest


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "setup-flutter", "setup-ohos", "stage", "build", "inspect", "finalize"))
    parser.add_argument("--platform", default=os.environ.get("QFLI_PLATFORM", "all"))
    parser.add_argument("--arch", default=os.environ.get("QFLI_ARCH"))
    parser.add_argument("--lock", type=Path, default=Path(os.environ.get("QFLI_APP_INPUTS_LOCK", ROOT / "tool/ci/app_inputs.lock.json")))
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--flutter-root", type=Path)
    parser.add_argument("--job-status", default=os.environ.get("JOB_STATUS", "failure"))
    args = parser.parse_args(argv)
    if args.command == "plan":
        return args
    if not any(row["platform"] == args.platform and row["arch"] == args.arch for row in plan()["include"]):
        parser.error("A supported --platform and --arch (or QFLI_PLATFORM/QFLI_ARCH) are required")
    temporary = Path(os.environ.get("RUNNER_TEMP", ROOT / "build/ci-runner-required"))
    args.output_dir = args.output_dir or ROOT / "build/app-artifacts" / f"app-{args.platform}-{args.arch}"
    args.work_dir = args.work_dir or temporary / f"qfli-app-{args.platform}-{args.arch}"
    args.flutter_root = args.flutter_root or Path(os.environ.get("QFLI_FLUTTER_ROOT", temporary / "qfli-flutter-oh"))
    return args


def main(argv=None):
    args = parse_args(argv)
    if args.command == "plan":
        matrix = plan(args.platform)
        compact = json.dumps(matrix, separators=(",", ":"))
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
                stream.write("matrix=" + compact + "\n")
        print(compact)
        return 0
    context = None
    try:
        require_runner()
        context = Context(args)
        operations = {"setup-flutter": setup_flutter, "setup-ohos": setup_ohos, "stage": stage, "build": build, "inspect": inspect}
        if args.command == "finalize":
            finalize(context, args.job_status)
        else:
            operations[args.command](context)
        return 0
    except Exception as error:
        if context is not None:
            cleanup_packages(context)
            context.manifest.update(status="failure", failedCommand=args.command, error=redact(str(error)), applicationPackage=False, packages=[])
            context.save()
            (context.reports / (args.command + "-failure.log")).write_text(redact(traceback.format_exc()), encoding="utf-8")
        print(redact(str(error)), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
