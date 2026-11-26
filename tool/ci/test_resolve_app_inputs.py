"""Resolver regression tests; CI runs these, not the developer workspace."""
from __future__ import annotations

import copy
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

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
        lock = {"nativeArtifacts": {"repository": "azurekiln2333/qflistudio-sql", "runId": 1, "artifacts": {"native-android-arm64-v8a": {"id": None}, "native-android-armeabi-v7a": {"id": None}}}}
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
        self.assertEqual(report["missing"], ["native-android-armeabi-v7a"])

    def test_required_v7a_cannot_silently_skip_missing_artifact(self):
        lock, run, job, artifact = self.fixture()
        with patch.object(resolver, "github_json", return_value=run), patch.object(resolver, "github_pages", side_effect=[[job], [artifact]]):
            with self.assertRaisesRegex(resolver.ResolutionError, "armeabi-v7a"):
                resolver.resolve_native(lock, 1, "android")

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


if __name__ == "__main__":
    unittest.main()
