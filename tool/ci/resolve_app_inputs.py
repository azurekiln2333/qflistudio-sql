#!/usr/bin/env python3
"""Resolve missing input hashes on GitHub-hosted runners, never on developer PCs.

The output is a candidate lock, not an edit to the checked-in lock. Native ZIPs
are not downloaded: their immutable IDs/digests come from GitHub's REST API.
Archive bytes are streamed only on the hosted runner and are not retained.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.parse
import urllib.request


class ResolutionError(RuntimeError):
    """An input cannot be resolved without weakening its trust anchor."""


NATIVE_TARGET_ARTIFACTS = {
    "all": ("native-android-arm64-v8a", "native-android-x86_64", "native-ohos-arm64"),
    "android": ("native-android-arm64-v8a", "native-android-x86_64"),
    "ohos": ("native-ohos-arm64",),
}


def require_hosted_runner() -> None:
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise ResolutionError("Input resolution is allowed only on GitHub-hosted Actions runners.")


def github_json(path: str) -> object:
    if not path.startswith("repos/") or ".." in path:
        raise ResolutionError("Invalid GitHub API path.")
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "qflistudio-sql-input-resolution"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)


def github_pages(path: str, key: str) -> list[dict]:
    result = []
    page = 1
    while True:
        separator = "&" if "?" in path else "?"
        payload = github_json(f"{path}{separator}per_page=100&page={page}")
        items = payload[key]
        result.extend(items)
        if len(items) < 100:
            return result
        page += 1


def valid_sha(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def release_anchor(url: str) -> dict | None:
    parsed = urllib.parse.urlparse(url)
    match = re.fullmatch(r"/([^/]+)/([^/]+)/releases/download/([^/]+)/([^/]+)", parsed.path)
    if parsed.hostname != "github.com" or not match:
        return None
    owner, repo, tag, name = match.groups()
    release = github_json(f"repos/{owner}/{repo}/releases/tags/{tag}")
    assets = [a for a in release["assets"] if a["name"] == urllib.parse.unquote(name)]
    if len(assets) != 1:
        raise ResolutionError(f"Release asset is missing or ambiguous: {name}")
    asset = assets[0]
    digest = str(asset.get("digest") or "").removeprefix("sha256:")
    if not valid_sha(digest):
        raise ResolutionError(f"GitHub has no SHA-256 trust anchor for SDK asset {name}.")
    return {"sha256": digest, "size": asset["size"], "assetId": asset["id"]}


def resolve_archive(name: str, entry: dict) -> dict:
    url = entry["url"]
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.username or parsed.password:
        raise ResolutionError(f"{name}: only HTTPS download URLs without credentials are allowed.")
    anchor = release_anchor(url) if not valid_sha(entry.get("sha256")) and not entry.get("md5") else None
    expected_sha = entry.get("sha256") or (anchor or {}).get("sha256")
    expected_size = entry.get("size") or (anchor or {}).get("size")
    expected_md5 = entry.get("md5")
    if not isinstance(expected_size, int) or expected_size <= 0:
        raise ResolutionError(f"{name}: a positive upstream size is required.")
    if not valid_sha(expected_sha) and not (isinstance(expected_md5, str) and re.fullmatch(r"[0-9a-f]{32}", expected_md5)):
        raise ResolutionError(f"{name}: missing SHA-256, upstream MD5, or GitHub release digest trust anchor.")
    sha256 = hashlib.sha256()
    md5 = hashlib.md5(usedforsecurity=False)
    size = 0
    request = urllib.request.Request(url, headers={"User-Agent": "qflistudio-sql-input-resolution"})
    with urllib.request.urlopen(request, timeout=180) as response:
        if urllib.parse.urlparse(response.url).scheme != "https":
            raise ResolutionError(f"{name}: insecure download redirect.")
        while chunk := response.read(1024 * 1024):
            size += len(chunk)
            if size > expected_size:
                raise ResolutionError(f"{name}: download exceeds locked size.")
            sha256.update(chunk)
            md5.update(chunk)
    if size != expected_size or (expected_md5 and md5.hexdigest() != expected_md5) or (expected_sha and sha256.hexdigest() != expected_sha):
        raise ResolutionError(f"{name}: upstream size or digest mismatch.")
    entry.update(size=size, sha256=sha256.hexdigest())
    return {"name": name, "url": url, "size": size, "sha256": sha256.hexdigest(), "trustAnchor": "locked SHA-256" if expected_sha else "locked upstream size and MD5 (bootstrap only)", "releaseAsset": anchor}


def current_app_source(run: dict, repository: str, run_id: int) -> tuple[str, int]:
    """Authenticate API head identity separately from the built event checkout."""
    require_hosted_runner()
    source = os.environ.get("GITHUB_SHA", "")
    attempt_text = os.environ.get("GITHUB_RUN_ATTEMPT", "")
    workflow_path = str(run.get("path", "")).split("@", 1)[0]
    if (workflow_path != ".github/workflows/app-build.yml"
            or str(run_id) != os.environ.get("GITHUB_RUN_ID") or run.get("id") != run_id
            or repository.lower() != os.environ.get("GITHUB_REPOSITORY", "").lower()
            or run.get("repository", {}).get("full_name", "").lower() != repository.lower()
            or not re.fullmatch(r"[0-9a-f]{40}", source)
            or not re.fullmatch(r"[0-9a-f]{40}", str(run.get("head_sha", "")))
            or not re.fullmatch(r"[1-9][0-9]*", attempt_text)
            or run.get("run_attempt") != int(attempt_text)
            or run.get("status") not in {"queued", "in_progress", "completed"}):
        raise ResolutionError("Current application run/repository/revision/attempt identity mismatch.")
    event_name = os.environ.get("GITHUB_EVENT_NAME")
    if run.get("event") != event_name:
        raise ResolutionError("Current application API event differs from the runner event.")
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    except (KeyError, OSError, ValueError) as error:
        raise ResolutionError("Cannot authenticate the application event payload.") from error
    if not isinstance(event, dict) or not isinstance(event.get("repository"), dict):
        raise ResolutionError("Invalid application event payload.")
    if event["repository"].get("full_name", "").lower() != repository.lower():
        raise ResolutionError("Application event repository mismatch.")
    if event_name == "pull_request":
        pull_request = event.get("pull_request")
        if not isinstance(pull_request, dict):
            raise ResolutionError("Invalid application pull request event.")
        head_metadata = pull_request.get("head")
        base_metadata = pull_request.get("base")
        head = head_metadata.get("sha") if isinstance(head_metadata, dict) else None
        base = base_metadata.get("sha") if isinstance(base_metadata, dict) else None
        number = event.get("number")
        if (not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head)
                or not isinstance(base, str) or not re.fullmatch(r"[0-9a-f]{40}", base)
                or head != run["head_sha"]
                or type(number) is not int or number <= 0
                or type(pull_request.get("number")) is not int or pull_request["number"] != number
                or os.environ.get("GITHUB_REF") != f"refs/pull/{number}/merge"):
            raise ResolutionError("Pull request API head, event base or merge ref identity mismatch.")
        # Event merge_commit_sha is asynchronous metadata, not the immutable checkout.
        # Bind the actual source commit to both authenticated event revisions instead.
        merge = github_json(f"repos/{repository}/git/commits/{source}")
        parents = merge.get("parents") if isinstance(merge, dict) else None
        if (not isinstance(merge, dict) or merge.get("sha") != source
                or not isinstance(parents, list)
                or [parent.get("sha") if isinstance(parent, dict) else None for parent in parents] != [base, head]):
            raise ResolutionError("Pull request built merge commit does not bind the event base and API head revisions.")
    elif event_name in {"push", "workflow_dispatch"}:
        if run["head_sha"] != source or event_name == "push" and event.get("after") != source:
            raise ResolutionError("Application event checkout and API head revision mismatch.")
    else:
        raise ResolutionError("Unsupported current application workflow event.")
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[2], text=True).strip()
    if checkout != source:
        raise ResolutionError("Application source checkout differs from its event revision.")
    return source, int(attempt_text)


def parse_timestamp(value: object) -> dt.datetime:
    try:
        result = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if result.tzinfo is None:
            raise ValueError("Missing timezone")
        return result
    except ValueError as error:
        raise ResolutionError("Missing or invalid native artifact/producer timestamp.") from error


def resolve_native(lock: dict, run_id: int, target: str, allow_current_run: bool = False) -> dict:
    native = lock["nativeArtifacts"]
    repository = native["repository"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ResolutionError("Invalid native artifact repository.")
    run = github_json(f"repos/{repository}/actions/runs/{run_id}")
    workflow_path = str(run["path"]).split("@")[0]
    native_workflow = workflow_path == ".github/workflows/native-build.yml" or workflow_path.endswith("/.github/workflows/native-build.yml")
    source_sha, run_attempt = run["head_sha"], None
    if allow_current_run:
        source_sha, run_attempt = current_app_source(run, repository, run_id)
    current_run = allow_current_run
    if not ((run["status"] == "completed" and native_workflow) or current_run):
        raise ResolutionError("Use a completed native-build.yml run, or this authenticated run after its native jobs finish.")
    jobs = github_pages(f"repos/{repository}/actions/runs/{run_id}/jobs", "jobs")
    artifacts = github_pages(f"repos/{repository}/actions/runs/{run_id}/artifacts", "artifacts")
    available = [a for a in artifacts if not a.get("expired")]
    by_name = {a["name"]: a for a in available}
    if len(by_name) != len(available):
        raise ResolutionError("Ambiguous duplicate native artifacts; start a fresh run.")
    records = {}
    missing = []
    # Historical locks retain unsupported targets; they do not define required producers.
    if target == "none":
        required_names = ()
    elif target == "available" or target in NATIVE_TARGET_ARTIFACTS:
        required_names = NATIVE_TARGET_ARTIFACTS["all" if target == "available" else target]
    else:
        raise ResolutionError(f"Unsupported native target: {target}")
    for name in required_names:
        artifact = by_name.get(name)
        if artifact is None:
            missing.append(name)
            # Never fall back to an older native package during a fresh build.
            native["artifacts"][name] = {"id": None, "size": None, "sha256": None, "runId": run_id}
            continue
        producer_name = "OHOS native (arm64)" if name == "native-ohos-arm64" else f"Android native ({name.removeprefix('native-android-')})"
        producers = [j for j in jobs if (j["name"] == producer_name or j["name"].endswith(" / " + producer_name)) and j["conclusion"] == "success"]
        if len(producers) != 1 or "self-hosted" in producers[0].get("labels", []) or not producers[0].get("runner_name", "").startswith("GitHub Actions"):
            raise ResolutionError(f"{name}: successful GitHub-hosted producer job not found.")
        producer = producers[0]
        if current_run:
            if (producer.get("status") != "completed" or producer.get("run_id") != run_id
                    or producer.get("run_attempt") != run_attempt
                    or producer.get("name") != "Fresh native inputs / " + producer_name):
                raise ResolutionError(f"{name}: producer belongs to another run or attempt, or is incomplete.")
            created = parse_timestamp(artifact.get("created_at"))
            if not parse_timestamp(producer.get("started_at")) <= created <= parse_timestamp(producer.get("completed_at")):
                raise ResolutionError(f"{name}: artifact was not created within the selected producer attempt.")
            if artifact.get("workflow_run", {}).get("id") != run_id:
                raise ResolutionError(f"{name}: artifact run identity mismatch.")
        digest = str(artifact.get("digest") or "").removeprefix("sha256:")
        if not valid_sha(digest) or artifact.get("workflow_run", {}).get("head_sha") != run["head_sha"]:
            raise ResolutionError(f"{name}: missing digest or artifact/source commit mismatch.")
        expires = parse_timestamp(artifact["expires_at"])
        if expires <= dt.datetime.now(dt.timezone.utc):
            raise ResolutionError(f"{name}: expired; rerun Mobile native builds.")
        entry = {"id": artifact["id"], "size": artifact["size_in_bytes"], "sha256": digest, "expiresAt": artifact["expires_at"], "headSha": run["head_sha"], "producerJobId": producer["id"], "runId": run_id}
        if current_run:
            entry.update(sourceSha=source_sha, runAttempt=run_attempt)
        native["artifacts"][name] = entry
        records[name] = entry
    if missing and target not in {"available", "none"}:
        raise ResolutionError(f"Native runtime artifacts missing: {', '.join(missing)}. Run Mobile native builds for this target.")
    native["runId"] = run_id
    if records:
        native["expiresAt"] = min(a["expiresAt"] for a in records.values())
    return {"repository": repository, "runId": run_id, "runUrl": run["html_url"], "headSha": run["head_sha"], "sourceSha": source_sha, "runAttempt": run_attempt, "aggregateConclusion": run["conclusion"], "artifacts": records, "missing": missing, "validation": "individual producer success; no artifact downloads" + ("; authenticated event checkout and API head/attempt" if current_run else "")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", type=Path, default=Path(__file__).with_name("app_inputs.lock.json"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--native-run-id", type=int)
    parser.add_argument("--allow-current-run", action="store_true", help="Resolve completed native producer jobs in this still-running authenticated workflow.")
    parser.add_argument("--native-target", choices=["available", "all", "android", "ohos", "none"], default="available")
    parser.add_argument("--archives", choices=["missing", "all", "none"], default="missing")
    args = parser.parse_args()
    require_hosted_runner()
    lock = copy.deepcopy(json.loads(args.lock.read_text(encoding="utf-8")))
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = {"schemaVersion": 1, "sourceCommit": os.environ.get("GITHUB_SHA"), "runId": os.environ.get("GITHUB_RUN_ID"), "runnerEnvironment": os.environ.get("RUNNER_ENVIRONMENT"), "archives": [], "checksNotRun": ["device execution", "package installation", "final core migration acceptance"], "status": "failure"}
    try:
        for name, entry in lock["archives"].items():
            if args.archives == "all" or args.archives == "missing" and not valid_sha(entry.get("sha256")):
                record = resolve_archive(name, entry)
                report["archives"].append(record)
                print(json.dumps(record), flush=True)
        for index, entry in enumerate(lock.get("ohosTools", {}).get("parts", [])):
            if args.archives == "all" or args.archives == "missing" and not valid_sha(entry.get("sha256")):
                record = resolve_archive(f"ohos-tools-part-{index}", entry)
                report["archives"].append(record)
                print(json.dumps(record), flush=True)
        if args.native_target != "none":
            report["native"] = resolve_native(lock, args.native_run_id or int(lock["nativeArtifacts"]["runId"]), args.native_target, args.allow_current_run)
            print(json.dumps(report["native"]), flush=True)
        candidate = output / "app_inputs.resolved.lock.json"
        candidate.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        report["status"] = "success"
    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        (output / "input-resolution.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(output.iterdir()) if p.is_file() and p.name != "SHA256SUMS"]
        (output / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ResolutionError as error:
        print(f"::error::{error}", file=sys.stderr)
        sys.exit(1)
