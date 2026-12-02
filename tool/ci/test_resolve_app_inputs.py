"""Resolver regression tests; CI runs these, not the developer workspace."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import call, patch

import resolve_app_inputs as resolver


class ResolverTests(unittest.TestCase):
    def test_local_resolution_is_rejected(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(resolver.ResolutionError):
                resolver.require_hosted_runner()

    def test_self_hosted_resolution_is_rejected(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "self-hosted"}, clear=True):
            with self.assertRaises(resolver.ResolutionError):
                resolver.require_hosted_runner()

    def test_hosted_resolution_is_allowed(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted"}, clear=True):
            resolver.require_hosted_runner()

    def test_md5_bootstrap_checks_bytes_before_recording_sha256(self):
        data = b"official archive fixture"
        response = io.BytesIO(data)
        response.url = "https://cdn.mysql.com/archives/mysql-8.4/fixture.tar.gz"
        entry = {"url": response.url, "size": len(data), "md5": hashlib.md5(data, usedforsecurity=False).hexdigest(), "sha256": None}
        with patch.object(resolver.urllib.request, "urlopen", return_value=response):
            report = resolver.resolve_archive("fixture", entry)
        self.assertEqual(entry["sha256"], hashlib.sha256(data).hexdigest())
        self.assertIn("bootstrap only", report["trustAnchor"])

    def test_bad_size_cannot_create_a_new_pin(self):
        response = io.BytesIO(b"untrusted")
        response.url = "https://cdn.mysql.com/fixture"
        entry = {"url": response.url, "size": 1, "md5": "0" * 32, "sha256": None}
        with patch.object(resolver.urllib.request, "urlopen", return_value=response):
            with self.assertRaises(resolver.ResolutionError):
                resolver.resolve_archive("fixture", entry)
        self.assertIsNone(entry["sha256"])

    def test_missing_trust_anchor_does_not_download(self):
        with patch.object(resolver.urllib.request, "urlopen") as download:
            with self.assertRaises(resolver.ResolutionError):
                resolver.resolve_archive("fixture", {"url": "https://cdn.mysql.com/fixture", "size": 100, "sha256": None})
        download.assert_not_called()

    def fixture(self):
        sha = "a" * 40
        lock = {"nativeArtifacts": {"repository": "azurekiln2333/qflistudio-sql", "runId": 1, "artifacts": {
            "native-android-arm64-v8a": {"id": None}, "native-android-x86_64": {"id": None},
            "native-ohos-arm64": {"id": None}, "native-android-armeabi-v7a": {"id": None}}}}
        run = {"status": "completed", "conclusion": "failure", "path": ".github/workflows/native-build.yml", "head_sha": sha, "html_url": "https://github.com/azurekiln2333/qflistudio-sql/actions/runs/1"}
        job = {"name": "Android native (arm64-v8a)", "conclusion": "success", "id": 100, "labels": ["ubuntu-24.04"], "runner_name": "GitHub Actions 1"}
        artifact = {"name": "native-android-arm64-v8a", "id": 200, "size_in_bytes": 50, "digest": "sha256:" + "b" * 64, "expires_at": "2099-01-01T00:00:00Z", "expired": False, "workflow_run": {"head_sha": sha}}
        return lock, run, job, artifact

    def test_successful_job_is_valid_in_failed_aggregate_run(self):
        lock, run, job, artifact = self.fixture()
        with patch.object(resolver, "github_json", return_value=run), patch.object(resolver, "github_pages", side_effect=[[job], [artifact]]):
            report = resolver.resolve_native(lock, 1, "available")
        self.assertEqual(report["aggregateConclusion"], "failure")
        self.assertEqual(lock["nativeArtifacts"]["artifacts"]["native-android-arm64-v8a"]["id"], 200)
        self.assertEqual(report["missing"], ["native-android-x86_64", "native-ohos-arm64"])
        self.assertEqual(lock["nativeArtifacts"]["artifacts"]["native-android-armeabi-v7a"], {"id": None})

    def complete_fixture(self):
        lock, run, job, artifact = self.fixture()
        jobs = [job, dict(job, id=101, name="Android native (x86_64)"),
                dict(job, id=102, name="OHOS native (arm64)")]
        artifacts = [artifact, dict(artifact, id=201, name="native-android-x86_64"),
                     dict(artifact, id=202, name="native-ohos-arm64")]
        return lock, run, jobs, artifacts

    def test_required_targets_exclude_historical_armv7_and_preserve_receipts(self):
        targets = {"android": {"native-android-arm64-v8a", "native-android-x86_64"},
                   "ohos": {"native-ohos-arm64"}}
        targets["all"] = targets["android"] | targets["ohos"]
        for target, expected in targets.items():
            lock, run, jobs, artifacts = self.complete_fixture()
            historical = copy.deepcopy(lock["nativeArtifacts"]["artifacts"]["native-android-armeabi-v7a"])
            artifacts.append({"name": "native-android-armeabi-v7a", "expired": False})
            jobs.append(dict(jobs[0], id=103, name="Android native (armeabi-v7a)", conclusion="failure"))
            with self.subTest(target=target), patch.object(resolver, "github_json", return_value=run), \
                    patch.object(resolver, "github_pages", side_effect=[jobs, artifacts]):
                report = resolver.resolve_native(lock, 1, target)
            self.assertEqual(set(report["artifacts"]), expected)
            self.assertEqual(report["missing"], [])
            self.assertEqual(lock["nativeArtifacts"]["artifacts"]["native-android-armeabi-v7a"], historical)
            for name in expected:
                entry = report["artifacts"][name]
                self.assertEqual(entry["headSha"], run["head_sha"])
                self.assertEqual(entry["runId"], 1)
                self.assertEqual(entry["producerJobId"], jobs[[a["name"] for a in artifacts].index(name)]["id"])

    def test_every_supported_producer_artifact_is_required(self):
        targets = {"android": ("native-android-arm64-v8a", "native-android-x86_64"),
                   "ohos": ("native-ohos-arm64",)}
        targets["all"] = targets["android"] + targets["ohos"]
        for target, required in targets.items():
            for missing in required:
                lock, run, jobs, artifacts = self.complete_fixture()
                available = [artifact for artifact in artifacts if artifact["name"] != missing]
                with self.subTest(target=target, missing=missing), patch.object(resolver, "github_json", return_value=run), \
                        patch.object(resolver, "github_pages", side_effect=[jobs, available]):
                    with self.assertRaisesRegex(resolver.ResolutionError, missing):
                        resolver.resolve_native(lock, 1, target)
                self.assertIsNone(lock["nativeArtifacts"]["artifacts"][missing]["id"])

    def test_required_producer_cannot_disappear_with_a_removed_lock_entry(self):
        lock, run, jobs, artifacts = self.complete_fixture()
        del lock["nativeArtifacts"]["artifacts"]["native-android-x86_64"]
        artifacts = [artifact for artifact in artifacts if artifact["name"] != "native-android-x86_64"]
        with patch.object(resolver, "github_json", return_value=run), \
                patch.object(resolver, "github_pages", side_effect=[jobs, artifacts]):
            with self.assertRaisesRegex(resolver.ResolutionError, "native-android-x86_64"):
                resolver.resolve_native(lock, 1, "android")

    def test_each_supported_failed_producer_is_rejected(self):
        for index in range(3):
            lock, run, jobs, artifacts = self.complete_fixture()
            jobs[index]["conclusion"] = "failure"
            with self.subTest(producer=jobs[index]["name"]), patch.object(resolver, "github_json", return_value=run), \
                    patch.object(resolver, "github_pages", side_effect=[jobs, artifacts]):
                with self.assertRaisesRegex(resolver.ResolutionError, "producer"):
                    resolver.resolve_native(lock, 1, "all")

    def test_failed_producer_is_rejected(self):
        lock, run, job, artifact = self.fixture()
        job["conclusion"] = "failure"
        with patch.object(resolver, "github_json", return_value=run), patch.object(resolver, "github_pages", side_effect=[[job], [artifact]]):
            with self.assertRaisesRegex(resolver.ResolutionError, "producer"):
                resolver.resolve_native(lock, 1, "available")

    def test_expired_artifact_is_rejected(self):
        lock, run, job, artifact = self.fixture()
        artifact["expired"] = True
        with patch.object(resolver, "github_json", return_value=run), patch.object(resolver, "github_pages", side_effect=[[job], [artifact]]):
            with self.assertRaisesRegex(resolver.ResolutionError, "missing"):
                resolver.resolve_native(lock, 1, "android")

    def test_artifact_source_commit_mismatch_is_rejected(self):
        lock, run, job, artifact = self.fixture()
        artifact["workflow_run"]["head_sha"] = "c" * 40
        with patch.object(resolver, "github_json", return_value=run), patch.object(resolver, "github_pages", side_effect=[[job], [artifact]]):
            with self.assertRaisesRegex(resolver.ResolutionError, "commit mismatch"):
                resolver.resolve_native(lock, 1, "available")


@unittest.skipUnless(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "CI-only provenance tests")
class CurrentApplicationProvenanceTests(unittest.TestCase):
    BASE_SHA = "b" * 40

    def fixture(self, event_name="pull_request"):
        head, source = "a" * 40, "c" * 40
        if event_name != "pull_request":
            source = head
        repository = "azurekiln2333/qflistudio-sql"
        name = "native-android-arm64-v8a"
        lock = {"nativeArtifacts": {"repository": repository, "runId": 1, "artifacts": {
            name: {"id": None}, "native-android-x86_64": {"id": None}}}}
        run = {"id": 1, "run_attempt": 2, "status": "in_progress", "conclusion": None,
               "path": ".github/workflows/app-build.yml", "head_sha": head, "event": event_name,
               "repository": {"full_name": repository}, "html_url": "https://github.com/fixture/actions/runs/1"}
        job = {"id": 100, "run_id": 1, "run_attempt": 2, "status": "completed", "conclusion": "success",
               "name": "Fresh native inputs / Android native (arm64-v8a)", "labels": ["ubuntu-24.04"],
               "runner_name": "GitHub Actions 1", "started_at": "2026-11-27T01:00:00Z", "completed_at": "2026-11-27T01:10:00Z"}
        artifact = {"id": 200, "name": name, "size_in_bytes": 50, "digest": "sha256:" + "b" * 64,
                    "created_at": "2026-11-27T01:09:00Z", "expires_at": "2099-01-01T00:00:00Z",
                    "expired": False, "workflow_run": {"id": 1, "head_sha": head}}
        event = {"repository": {"full_name": repository}, "after": source, "number": 7,
                 "pull_request": {"number": 7, "head": {"sha": head}, "base": {"sha": self.BASE_SHA},
                                  "merge_commit_sha": source}}
        environment = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted", "GITHUB_RUN_ID": "1",
                       "GITHUB_RUN_ATTEMPT": "2", "GITHUB_REPOSITORY": repository, "GITHUB_SHA": source,
                       "GITHUB_EVENT_NAME": event_name, "GITHUB_EVENT_PATH": "event.json",
                       "GITHUB_REF": "refs/pull/7/merge" if event_name == "pull_request" else "refs/heads/main"}
        return lock, run, job, artifact, event, environment

    def resolve(self, fixture, *, checkout=None, duplicate=False, missing=None, commit=...):
        lock, run, job, artifact, event, environment = fixture
        jobs = [job, dict(job, id=101, name="Fresh native inputs / Android native (x86_64)")]
        artifacts = [artifact, dict(artifact, id=201, name="native-android-x86_64")]
        if duplicate:
            artifacts.append(copy.deepcopy(artifact))
        artifacts = [item for item in artifacts if item["name"] != missing]
        if commit is ...:
            commit = {"sha": environment["GITHUB_SHA"], "parents": [
                {"sha": self.BASE_SHA}, {"sha": run["head_sha"]}]}
        prefix = f"repos/{lock['nativeArtifacts']['repository']}"
        run_path = f"{prefix}/actions/runs/1"
        commit_path = f"{prefix}/git/commits/{environment['GITHUB_SHA']}"

        def response(path):
            if path == run_path:
                return run
            if path == commit_path:
                if isinstance(commit, Exception):
                    raise commit
                return commit
            raise AssertionError(f"Unexpected API request: {path}")

        with patch.dict(os.environ, environment, clear=True), patch.object(resolver, "github_json", side_effect=response) as api, \
                patch.object(resolver, "github_pages", side_effect=[jobs, artifacts]), \
                patch.object(resolver.Path, "read_text", return_value=json.dumps(event)), \
                patch.object(resolver.subprocess, "check_output", return_value=checkout or environment["GITHUB_SHA"]):
            report = resolver.resolve_native(lock, 1, "android", allow_current_run=True)
        expected_calls = [call(run_path)]
        if environment["GITHUB_EVENT_NAME"] == "pull_request":
            expected_calls.append(call(commit_path))
        self.assertEqual(api.call_args_list, expected_calls)
        return report

    def test_pr_merge_source_and_api_head_are_distinct_and_bound(self):
        fixture = self.fixture()
        report = self.resolve(fixture)
        entry = fixture[0]["nativeArtifacts"]["artifacts"]["native-android-arm64-v8a"]
        self.assertNotEqual(entry["sourceSha"], entry["headSha"])
        self.assertEqual(entry["sourceSha"], fixture[-1]["GITHUB_SHA"])
        self.assertEqual(entry["headSha"], fixture[1]["head_sha"])
        self.assertEqual(entry["runAttempt"], 2)
        self.assertEqual(report["sourceSha"], entry["sourceSha"])
        self.assertEqual(set(report["artifacts"]), {"native-android-arm64-v8a", "native-android-x86_64"})
        for record in report["artifacts"].values():
            self.assertEqual((record["sourceSha"], record["headSha"], record["runId"], record["runAttempt"]),
                             (entry["sourceSha"], entry["headSha"], 1, 2))

    def test_queued_parent_accepts_authenticated_provenance_for_each_event(self):
        for event_name in ("pull_request", "push", "workflow_dispatch"):
            fixture = self.fixture(event_name)
            fixture[1]["status"] = "queued"
            with self.subTest(event=event_name):
                report = self.resolve(fixture)
            self.assertEqual(report["headSha"], fixture[1]["head_sha"])
            self.assertEqual(report["sourceSha"], fixture[5]["GITHUB_SHA"])
            self.assertEqual(report["runAttempt"], 2)
            self.assertEqual(set(report["artifacts"]),
                             {"native-android-arm64-v8a", "native-android-x86_64"})
            for record in report["artifacts"].values():
                self.assertEqual((record["runId"], record["runAttempt"], record["sourceSha"], record["headSha"]),
                                 (1, 2, report["sourceSha"], report["headSha"]))

    def test_queued_parent_does_not_bypass_source_and_event_identity(self):
        cases = (("run", "head_sha", "d" * 40),
                 ("run", "id", 2),
                 ("run", "run_attempt", 1),
                 ("run", "repository", {"full_name": "foreign/repository"}),
                 ("run", "path", ".github/workflows/native-build.yml"),
                 ("event", "repository", {"full_name": "foreign/repository"}),
                 ("event", "number", 8),
                 ("pr", "base", {"sha": "d" * 40}),
                 ("pr", "head", {"sha": "d" * 40}),
                 ("env", "GITHUB_REF", "refs/pull/8/merge"))
        for section, key, value in cases:
            fixture = self.fixture()
            fixture[1]["status"] = "queued"
            target = {"run": fixture[1], "event": fixture[4], "pr": fixture[4]["pull_request"],
                      "env": fixture[5]}[section]
            target[key] = value
            with self.subTest(section=section, key=key), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)
        with self.assertRaisesRegex(resolver.ResolutionError, "source checkout"):
            fixture = self.fixture()
            fixture[1]["status"] = "queued"
            self.resolve(fixture, checkout="d" * 40)
        fixture = self.fixture()
        fixture[1]["status"] = "queued"
        with self.assertRaisesRegex(resolver.ResolutionError, "built merge commit"):
            self.resolve(fixture, commit={"sha": "c" * 40, "parents": [
                {"sha": "a" * 40}, {"sha": self.BASE_SHA}]})

    def test_only_queued_in_progress_or_completed_parent_statuses_are_allowed(self):
        for status in (None, "", "pending", "waiting", "requested", "cancelled"):
            fixture = self.fixture()
            fixture[1]["status"] = status
            with self.subTest(status=status), self.assertRaisesRegex(resolver.ResolutionError, "identity mismatch"):
                self.resolve(fixture)

    def test_queued_parent_does_not_bypass_completed_producer_attempt(self):
        for change in (("status", "in_progress"), ("conclusion", "failure"), ("run_id", 2),
                       ("run_attempt", 1), ("labels", ["self-hosted"]),
                       ("name", "Other parent / Android native (arm64-v8a)")):
            fixture = self.fixture()
            fixture[1]["status"] = "queued"
            fixture[2][change[0]] = change[1]
            with self.subTest(change=change), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_queued_parent_does_not_bypass_artifact_identity_or_digest(self):
        for section, key, value in (("workflow_run", "id", 2),
                                    ("workflow_run", "head_sha", "d" * 40),
                                    ("artifact", "digest", "sha256:not-a-digest"),
                                    ("artifact", "expired", True),
                                    ("artifact", "created_at", "2026-11-27T00:59:59Z")):
            fixture = self.fixture()
            fixture[1]["status"] = "queued"
            target = fixture[3] if section == "artifact" else fixture[3][section]
            target[key] = value
            with self.subTest(section=section, key=key), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_queued_parent_does_not_bypass_missing_supported_artifacts(self):
        fixture = self.fixture()
        fixture[1]["status"] = "queued"
        with self.assertRaisesRegex(resolver.ResolutionError, "native-android-x86_64"):
            self.resolve(fixture, missing="native-android-x86_64")

    def test_current_run_requires_both_supported_android_artifacts(self):
        with self.assertRaisesRegex(resolver.ResolutionError, "native-android-x86_64"):
            self.resolve(self.fixture(), missing="native-android-x86_64")

    def test_push_and_dispatch_bind_api_head_to_checkout(self):
        for event_name in ("push", "workflow_dispatch"):
            with self.subTest(event=event_name):
                fixture = self.fixture(event_name)
                self.assertEqual(self.resolve(fixture)["sourceSha"], fixture[1]["head_sha"])

    def test_advisory_merge_metadata_does_not_replace_authenticated_merge_parents(self):
        for metadata in (None, "d" * 40, "missing"):
            fixture = self.fixture()
            if metadata == "missing":
                del fixture[4]["pull_request"]["merge_commit_sha"]
            else:
                fixture[4]["pull_request"]["merge_commit_sha"] = metadata
            with self.subTest(metadata=metadata):
                report = self.resolve(fixture)
            self.assertEqual(report["headSha"], "a" * 40)
            self.assertEqual(report["sourceSha"], "c" * 40)
            self.assertEqual(report["runAttempt"], 2)

    def test_pr_event_base_or_head_tampering_is_rejected(self):
        for part in ("head", "base"):
            for value in ("d" * 40, None, "not-a-sha", "A" * 40, int("1" * 40)):
                fixture = self.fixture()
                fixture[4]["pull_request"][part]["sha"] = value
                with self.subTest(part=part, value=value), self.assertRaises(resolver.ResolutionError):
                    self.resolve(fixture)

    def test_malformed_event_identity_objects_are_rejected(self):
        for field in ("event", "repository", "pull_request", "head", "base"):
            fixture = list(self.fixture())
            if field == "event":
                fixture[4] = []
            elif field in {"repository", "pull_request"}:
                fixture[4][field] = None
            else:
                fixture[4]["pull_request"][field] = None
            with self.subTest(field=field), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_pr_number_and_merge_ref_must_identify_the_same_pull_request(self):
        cases = (("number", None), ("number", 0), ("number", True), ("number", "7"),
                 ("pr_number", None), ("pr_number", 8), ("pr_number", True), ("pr_number", "7"),
                 ("ref", None), ("ref", "refs/heads/main"), ("ref", "refs/pull/8/merge"),
                 ("ref", "refs/pull/7/head"))
        for field, value in cases:
            fixture = self.fixture()
            if field == "number":
                fixture[4]["number"] = value
            elif field == "pr_number":
                fixture[4]["pull_request"]["number"] = value
            elif value is None:
                fixture[5].pop("GITHUB_REF")
            else:
                fixture[5]["GITHUB_REF"] = value
            with self.subTest(field=field, value=value), self.assertRaisesRegex(resolver.ResolutionError, "merge ref identity"):
                self.resolve(fixture)

    def test_immutable_source_commit_must_have_exact_ordered_event_parents(self):
        base, head, source = self.BASE_SHA, "a" * 40, "c" * 40
        commits = (None, [], {}, {"sha": source, "parents": None},
                   {"sha": "d" * 40, "parents": [{"sha": base}, {"sha": head}]},
                   {"sha": source, "parents": []},
                   {"sha": source, "parents": [{"sha": head}]},
                   {"sha": source, "parents": [{"sha": head}, {"sha": base}]},
                   {"sha": source, "parents": [{"sha": "d" * 40}, {"sha": head}]},
                   {"sha": source, "parents": [{"sha": base}, {"sha": "d" * 40}]},
                   {"sha": source, "parents": [{"sha": base}, {"sha": head}, {"sha": "d" * 40}]},
                   {"sha": source, "parents": [base, head]})
        for commit in commits:
            with self.subTest(commit=commit), self.assertRaisesRegex(resolver.ResolutionError, "built merge commit"):
                self.resolve(self.fixture(), commit=commit)

    def test_commit_api_failure_does_not_fall_back_to_event_merge_metadata(self):
        with self.assertRaisesRegex(OSError, "commit API unavailable"):
            self.resolve(self.fixture(), commit=OSError("commit API unavailable"))

    def test_event_merge_metadata_cannot_authorize_an_unrelated_source_commit(self):
        fixture = self.fixture()
        self.assertEqual(fixture[4]["pull_request"]["merge_commit_sha"], fixture[5]["GITHUB_SHA"])
        with self.assertRaisesRegex(resolver.ResolutionError, "built merge commit"):
            self.resolve(fixture, commit={"sha": "c" * 40, "parents": [{"sha": "d" * 40}, {"sha": "a" * 40}]})

    def test_event_repository_and_workflow_path_are_not_interchangeable(self):
        for part in ("event_repository", "api_repository", "workflow_path"):
            fixture = self.fixture()
            if part == "event_repository":
                fixture[4]["repository"]["full_name"] = "other/repo"
            elif part == "api_repository":
                fixture[1]["repository"]["full_name"] = "other/repo"
            else:
                fixture[1]["path"] = ".github/workflows/unrelated.yml"
            with self.subTest(part=part), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_actual_checkout_must_match_event_source(self):
        with self.assertRaisesRegex(resolver.ResolutionError, "source checkout"):
            self.resolve(self.fixture(), checkout="d" * 40)

    def test_push_payload_after_must_match_checkout(self):
        fixture = self.fixture("push")
        fixture[4]["after"] = "d" * 40
        with self.assertRaisesRegex(resolver.ResolutionError, "API head revision"):
            self.resolve(fixture)

    def test_previous_run_or_producer_attempt_is_rejected(self):
        for index in (1, 2):
            fixture = self.fixture()
            fixture[index]["run_attempt"] = 1
            with self.subTest(index=index), self.assertRaisesRegex(resolver.ResolutionError, "attempt"):
                self.resolve(fixture)

    def test_stale_retry_artifact_outside_producer_interval_is_rejected(self):
        for created in ("2026-11-27T00:59:59Z", "2026-11-27T01:10:01Z", None):
            fixture = self.fixture()
            fixture[3]["created_at"] = created
            with self.subTest(created=created), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_incomplete_or_self_hosted_producer_is_rejected(self):
        for part in ("status", "labels", "run_id"):
            fixture = self.fixture()
            fixture[2][part] = {"status": "in_progress", "labels": ["self-hosted"], "run_id": 2}[part]
            with self.subTest(part=part), self.assertRaises(resolver.ResolutionError):
                self.resolve(fixture)

    def test_artifact_run_identity_must_match(self):
        fixture = self.fixture()
        fixture[3]["workflow_run"]["id"] = 2
        with self.assertRaisesRegex(resolver.ResolutionError, "run identity"):
            self.resolve(fixture)

    def test_duplicate_live_artifact_names_fail_closed(self):
        with self.assertRaisesRegex(resolver.ResolutionError, "duplicate"):
            self.resolve(self.fixture(), duplicate=True)


if __name__ == "__main__":
    unittest.main()
