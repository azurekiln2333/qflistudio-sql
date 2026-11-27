"""Hosted-only regression tests for the application build helper.

These tests deliberately skip on developer machines. They do not build, download,
install, invoke Flutter, or call the GitHub API. The cloud workflow is the only
place that executes them.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import app_build


HOSTED = os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class AppBuildContractTests(unittest.TestCase):
    def test_plan_covers_all_requested_platforms_and_android_abis(self):
        matrix = app_build.plan()
        rows = {(row["platform"], row["arch"], row["runner"]) for row in matrix["include"]}
        self.assertEqual({"armeabi-v7a", "arm64-v8a", "x86_64"},
                         {arch for platform, arch, _ in rows if platform == "android"})
        self.assertIn(("ios", "arm64", "macos-15"), rows)
        self.assertIn(("ohos", "arm64", "ubuntu-24.04"), rows)
        self.assertIn(("linux", "x64", "ubuntu-24.04"), rows)
        self.assertIn(("windows", "x64", "windows-2025"), rows)
        self.assertIn(("macos", "arm64", "macos-15"), rows)
        self.assertIn(("macos", "x64", "macos-15-intel"), rows)

    def test_plan_filter_is_single_platform(self):
        matrix = app_build.plan("android")
        self.assertEqual({"android"}, {row["platform"] for row in matrix["include"]})
        self.assertEqual({"app-android-armeabi-v7a", "app-android-arm64-v8a", "app-android-x86_64"},
                         {row["artifact"] for row in matrix["include"]})
        self.assertEqual({"ios"}, {row["platform"] for row in app_build.plan("ios")["include"]})

    def test_checked_in_lock_is_resolved_with_published_final_core(self):
        lock = app_build.load_lock(Path(__file__).with_name("app_inputs.lock.json"))
        self.assertEqual("8e031313ffc8d531c5a6b4d131f721f35da04c86", lock["core"]["commit"])
        self.assertTrue(lock["core"]["migrationFinal"])
        self.assertEqual("final_core_published_consumer_validation_pending", lock["core"]["migrationStatus"])
        expected_archives = {
            "mysql-macos-arm64": "56ac9150b9d8fc757a36a2661a1214f5b09e5352d0a220e7a6c302685a5fca10",
            "mysql-macos-x64": "257d36d7ae26c4d1cc616dacf58cd1498c9b3b6dc592f90a63d7e7ecd83be844",
            "mysql-linux-x64": "f284b17b9e038adbe77f0dd5fb11ed30262286b23a390b8b4e367abc3574c42e",
        }
        for name, expected in expected_archives.items():
            self.assertEqual(expected, lock["archives"][name]["sha256"])
            self.assertRegex(expected, r"^[0-9a-f]{64}$")
        expected_native = {
            "native-android-arm64-v8a": (14263552429, 32407113, "eededcc8538f1dbb73e75eccf2c2d553660514926a7524cc6df311a541d5acfc", 133546525343),
            "native-android-x86_64": (14263699238, 32652998, "629ab1bfa4b430f8cbec168ecb2ca3cc54555685a4bda4009b738b7ef134512a", 133546525295),
            "native-ohos-arm64": (14263878450, 48668593, "1f78023c51866b193d323e98b86270ddda91037a0719e4fdbd04783297f643ee", 133546524864),
        }
        for name, (artifact_id, size, sha, producer) in expected_native.items():
            entry = lock["nativeArtifacts"]["artifacts"][name]
            self.assertEqual((artifact_id, size, sha, producer),
                             (entry["id"], entry["size"], entry["sha256"], entry["producerJobId"]))
            self.assertEqual(43937691966, entry["runId"])
            self.assertEqual("5a83aea2ac85230f870d00b06ace2f34e10f8635", entry["headSha"])
            self.assertRegex(entry["expiresAt"], r"^2026-11-30T\d{2}:\d{2}:\d{2}Z$")
        unresolved = lock["nativeArtifacts"]["artifacts"]["native-android-armeabi-v7a"]
        self.assertEqual({"id": None, "size": None, "sha256": None, "expiresAt": None,
                          "headSha": None, "producerJobId": None, "runId": None}, unresolved)

    def test_archive_path_rejects_traversal(self):
        for value in ("../outside", "/absolute", "C:/absolute", "a\\b"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    app_build.relative_path(value)

    def test_verify_checksums_covers_every_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "package.bin").write_bytes(b"package")
            (root / "manifest.json").write_text("{}\n", encoding="utf-8")
            lines = []
            for name in ("manifest.json", "package.bin"):
                lines.append(f"{app_build.digest(root / name)}  {name}")
            (root / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertEqual({"manifest.json", "package.bin"}, app_build.verify_checksums(root))

    def test_verify_checksums_rejects_unlisted_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "package.bin").write_bytes(b"package")
            (root / "extra.bin").write_bytes(b"extra")
            (root / "SHA256SUMS").write_text(
                f"{app_build.digest(root / 'package.bin')}  package.bin\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                app_build.verify_checksums(root)

    def test_inspect_elf_accepts_arm32_and_arm64_headers(self):
        arm32 = bytearray(128)
        arm32[:6] = b"\x7fELF\x01\x01"
        struct.pack_into("<HH", arm32, 16, 3, 40)
        struct.pack_into("<I", arm32, 28, 52)
        struct.pack_into("<HH", arm32, 42, 32, 1)
        struct.pack_into("<I", arm32, 52, 1)
        struct.pack_into("<I", arm32, 56, 0)
        struct.pack_into("<I", arm32, 60, 0)
        struct.pack_into("<I", arm32, 80, 4096)
        self.assertEqual(40, app_build.inspect_elf(arm32, "armeabi-v7a")["machine"])

        arm64 = bytearray(160)
        arm64[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HH", arm64, 16, 3, 183)
        struct.pack_into("<Q", arm64, 32, 64)
        struct.pack_into("<HH", arm64, 54, 56, 1)
        struct.pack_into("<I", arm64, 64, 1)
        struct.pack_into("<Q", arm64, 72, 0)
        struct.pack_into("<Q", arm64, 80, 0)
        struct.pack_into("<Q", arm64, 112, 4096)
        self.assertEqual(183, app_build.inspect_elf(arm64, "arm64-v8a")["machine"])

    def test_ohos_profile_sanitizer_removes_signing_and_compile_sdk(self):
        profile = {"app": {"signingConfigs": [{"name": "secret"}], "products": [{"signingConfig": "default", "compileSdkVersion": 26}]}}
        entry = {"buildOption": {"externalNativeOptions": {"abiFilters": ["x86_64"]}}}
        sanitized, sanitized_entry = app_build.sanitize_ohos_profiles(profile, entry)
        self.assertEqual([], sanitized["app"]["signingConfigs"])
        self.assertNotIn("signingConfig", sanitized["app"]["products"][0])
        self.assertNotIn("compileSdkVersion", sanitized["app"]["products"][0])
        self.assertEqual(["arm64-v8a"], sanitized_entry["buildOption"]["externalNativeOptions"]["abiFilters"])
        self.assertEqual("secret", profile["app"]["signingConfigs"][0]["name"])

    def test_runner_gate_refuses_non_hosted_environment(self):
        with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "false", "RUNNER_ENVIRONMENT": ""}, clear=False):
            with self.assertRaises(RuntimeError):
                app_build.require_runner()


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class NativeProvenanceTests(unittest.TestCase):
    def native_fixture(self):
        name = "native-android-arm64-v8a"
        head = "a" * 40
        entry = {"id": 200, "size": 50, "sha256": "b" * 64,
                 "expiresAt": "2099-01-01T00:00:00Z", "headSha": head,
                 "producerJobId": 300, "runId": 100}
        metadata = {"id": 200, "name": name, "size_in_bytes": 50,
                    "digest": "sha256:" + entry["sha256"], "expired": False,
                    "expires_at": entry["expiresAt"], "created_at": "2026-11-27T01:05:00Z",
                    "workflow_run": {"id": 100, "head_sha": head}}
        container = {"repository": "azurekiln2333/qflistudio-sql", "runId": 100,
                     "artifacts": {name: entry}}
        run = {"id": 100, "head_sha": head, "path": ".github/workflows/native-build.yml",
               "repository": {"full_name": container["repository"]},
               "status": "completed", "conclusion": "failure", "run_attempt": 2}
        job = {"id": 300, "run_id": 100, "run_attempt": 2,
               "name": "Android native (arm64-v8a)", "status": "completed",
               "conclusion": "success", "runner_name": "GitHub Actions 1",
               "labels": ["ubuntu-24.04"], "started_at": "2026-11-27T01:00:00Z",
               "completed_at": "2026-11-27T01:10:00Z"}
        return {"name": name, "entry": entry, "container": container,
                "metadata": metadata, "run": run, "job": job}

    def validate(self, fixture):
        return app_build.validate_native_metadata(
            fixture["name"], fixture["entry"], fixture["container"],
            fixture["metadata"], fixture["run"], fixture["job"])

    @contextmanager
    def current_parent(self, event_name="push"):
        fixture = self.native_fixture()
        source = "c" * 40 if event_name == "pull_request" else fixture["entry"]["headSha"]
        fixture["entry"].update(sourceSha=source, runAttempt=2)
        fixture["run"].update(path=".github/workflows/app-build.yml", status="in_progress",
                              conclusion=None, event=event_name)
        fixture["job"]["name"] = "Fresh native inputs / Android native (arm64-v8a)"
        payload = {"repository": {"full_name": fixture["container"]["repository"]},
                   "after": source,
                   "pull_request": {"head": {"sha": fixture["entry"]["headSha"]},
                                    "merge_commit_sha": source}}
        with tempfile.TemporaryDirectory() as temporary:
            event_path = Path(temporary) / "event.json"
            event_path.write_text(json.dumps(payload), encoding="utf-8")
            env = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted",
                   "GITHUB_REPOSITORY": fixture["container"]["repository"], "GITHUB_RUN_ID": "100",
                   "GITHUB_RUN_ATTEMPT": "2", "GITHUB_SHA": source,
                   "GITHUB_EVENT_NAME": event_name, "GITHUB_EVENT_PATH": str(event_path)}
            with mock.patch.dict(os.environ, env, clear=False):
                yield fixture, payload, event_path

    def test_successful_producer_in_failed_historical_aggregate_is_accepted(self):
        fixture = self.native_fixture()
        self.assertEqual(fixture["entry"]["headSha"], self.validate(fixture))

    def test_current_push_and_dispatch_parent_are_accepted(self):
        for event_name in ("push", "workflow_dispatch"):
            with self.subTest(event=event_name), self.current_parent(event_name) as (fixture, _, _):
                self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))

    def test_current_pr_parent_keeps_api_head_and_merge_build_source_distinct(self):
        with self.current_parent("pull_request") as (fixture, _, _):
            self.assertNotEqual(fixture["entry"]["headSha"], fixture["entry"]["sourceSha"])
            self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))
            manifest = {"target": fixture["name"], "commit": fixture["entry"]["sourceSha"], "runId": "100"}
            # The producer manifest has no runAttempt; API and timestamp evidence binds the attempt.
            app_build.validate_native_manifest(fixture["name"], fixture["entry"], manifest, self.validate(fixture))
            manifest["commit"] = fixture["entry"]["headSha"]
            with self.assertRaisesRegex(RuntimeError, "build source"):
                app_build.validate_native_manifest(fixture["name"], fixture["entry"], manifest, self.validate(fixture))

    def test_current_ohos_producer_uses_the_confirmed_target_name(self):
        with self.current_parent() as (fixture, _, _):
            fixture["name"] = fixture["metadata"]["name"] = "native-ohos-arm64"
            fixture["job"]["name"] = "Fresh native inputs / OHOS native (arm64)"
            self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))

    def test_artifact_run_job_and_source_mismatches_are_rejected(self):
        cases = (
            ("metadata", ("id",), 201), ("metadata", ("name",), "native-ohos-arm64"),
            ("metadata", ("size_in_bytes",), 51), ("metadata", ("digest",), "sha256:" + "d" * 64),
            ("metadata", ("workflow_run", "id"), 101),
            ("metadata", ("workflow_run", "head_sha"), "d" * 40),
            ("run", ("id",), 101), ("run", ("head_sha",), "d" * 40),
            ("run", ("repository", "full_name"), "foreign/repository"),
            ("job", ("id",), 301), ("job", ("run_id",), 101),
            ("job", ("status",), "in_progress"), ("job", ("conclusion",), "failure"),
            ("job", ("runner_name",), "private-runner"), ("job", ("labels",), ["self-hosted"]),
            ("job", ("name",), "Unrelated Android native (arm64-v8a)"),
            ("job", ("name",), "Android native (x86_64)"),
            ("run", ("path",), ".github/workflows/unrelated.yml"),
            ("run", ("path",), "foreign/repo/.github/workflows/native-build.yml"),
            ("run", ("status",), "in_progress"),
        )
        for section, keys, value in cases:
            with self.subTest(section=section, keys=keys, value=value):
                fixture = self.native_fixture()
                target = fixture[section]
                for key in keys[:-1]:
                    target = target[key]
                target[keys[-1]] = value
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_expired_or_changed_expiry_is_rejected(self):
        for updates in ({"expired": True}, {"expires_at": "2000-01-01T00:00:00Z"},
                        {"expires_at": "2099-01-02T00:00:00Z"}):
            with self.subTest(updates=updates):
                fixture = self.native_fixture()
                fixture["metadata"].update(updates)
                with self.assertRaisesRegex(RuntimeError, "expir"):
                    self.validate(fixture)

    def test_current_parent_rejects_foreign_environment_and_attempt(self):
        cases = ({"GITHUB_RUN_ID": "101"}, {"GITHUB_REPOSITORY": "foreign/repository"},
                 {"GITHUB_SHA": "d" * 40}, {"GITHUB_RUN_ATTEMPT": "1"},
                 {"GITHUB_EVENT_NAME": "pull_request_target"}, {"GITHUB_ACTIONS": "false"},
                 {"RUNNER_ENVIRONMENT": "self-hosted"})
        for changes in cases:
            with self.subTest(changes=changes), self.current_parent() as (fixture, _, _):
                with mock.patch.dict(os.environ, changes, clear=False), self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_parent_rejects_stale_job_record_and_artifact(self):
        cases = (("entry", "sourceSha", "d" * 40), ("entry", "runAttempt", 1),
                 ("entry", "runAttempt", None), ("run", "run_attempt", 1),
                 ("job", "run_attempt", 1),
                 ("job", "name", "Other parent / Android native (arm64-v8a)"),
                 ("metadata", "created_at", "2026-11-27T00:59:59Z"),
                 ("metadata", "created_at", "2026-11-27T01:10:01Z"),
                 ("metadata", "created_at", "2026-11-27T01:05:00"),
                 ("run", "path", "foreign/repo/.github/workflows/app-build.yml"))
        for section, key, value in cases:
            with self.subTest(section=section, key=key, value=value), self.current_parent() as (fixture, _, _):
                fixture[section][key] = value
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_pr_rejects_wrong_payload_repository_head_or_merge(self):
        for field in ("repository", "head", "merge"):
            with self.subTest(field=field), self.current_parent("pull_request") as (fixture, payload, path):
                if field == "repository":
                    payload["repository"]["full_name"] = "foreign/repository"
                elif field == "head":
                    payload["pull_request"]["head"]["sha"] = "d" * 40
                else:
                    payload["pull_request"]["merge_commit_sha"] = "d" * 40
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_push_rejects_wrong_event_checkout(self):
        with self.current_parent() as (fixture, payload, path):
            payload["after"] = "d" * 40
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                self.validate(fixture)

    def test_current_parent_rejects_missing_dual_source_or_event(self):
        with self.current_parent("pull_request") as (fixture, _, path):
            del fixture["entry"]["sourceSha"]
            with self.assertRaises(RuntimeError):
                self.validate(fixture)
        with self.current_parent("pull_request") as (fixture, _, path):
            path.unlink()
            with self.assertRaises(RuntimeError):
                self.validate(fixture)

    def test_artifact_creation_at_producer_boundaries_is_accepted(self):
        for timestamp_key in ("started_at", "completed_at"):
            with self.subTest(boundary=timestamp_key), self.current_parent() as (fixture, _, _):
                fixture["metadata"]["created_at"] = fixture["job"][timestamp_key]
                self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))

    def test_native_manifest_rejects_wrong_target_run_or_build_commit(self):
        fixture = self.native_fixture()
        source = self.validate(fixture)
        manifest = {"target": fixture["name"], "commit": source, "runId": "100"}
        app_build.validate_native_manifest(fixture["name"], fixture["entry"], manifest, source)
        for key, value in (("target", "native-ohos-arm64"), ("runId", "101"), ("commit", "d" * 40)):
            with self.subTest(field=key), self.assertRaises(RuntimeError):
                app_build.validate_native_manifest(fixture["name"], fixture["entry"], {**manifest, key: value}, source)

    def test_fetch_uses_authenticated_merge_source_not_api_head(self):
        with self.current_parent("pull_request") as (fixture, _, _), tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outer, package = root / "outer", root / "package"
            outer.mkdir()
            package.mkdir()
            (outer / (fixture["name"] + ".tar.gz")).write_bytes(b"mock-archive")
            (package / "manifest.json").write_text(json.dumps({
                "target": fixture["name"], "commit": fixture["entry"]["sourceSha"], "runId": "100"}), encoding="utf-8")
            context = SimpleNamespace(lock={"nativeArtifacts": fixture["container"]}, work=root, receipt=mock.Mock())
            with mock.patch.object(app_build, "api", side_effect=[fixture["metadata"], fixture["run"], fixture["job"]]), \
                    mock.patch.object(app_build, "download", return_value=root / "mock.zip"), \
                    mock.patch.object(app_build, "extract_archive", side_effect=[outer, package]), \
                    mock.patch.object(app_build, "verify_checksums") as checksums:
                self.assertEqual(package, app_build.fetch_native(context, fixture["name"]))
                self.assertEqual(2, checksums.call_count)
                context.receipt.assert_called_once()


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class AssetAndLinuxEvidenceTests(unittest.TestCase):
    def make_asset_fixture(self, temporary):
        root = Path(temporary)
        root.joinpath("pubspec.yaml").write_text(
            "name: fixture\nflutter:\n  assets:\n    - assets/skills/\n    - assets/product_icons/\n"
            "    - assets/fonts/OFL.txt\n  fonts:\n    - family: Fixture\n      fonts:\n"
            "        - asset: assets/fonts/regular.ttf\n          weight: 400\n", encoding="utf-8")
        for name in ("assets/skills/index.json", "assets/skills/nested/SKILL.md", "assets/product_icons/sql.png",
                     "assets/product_icons/2.0x/sql.png", "assets/fonts/OFL.txt", "assets/fonts/regular.ttf",
                     "assets/fonts/undeclared.ttf"):
            source = root / name
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(name.encode("utf-8"))
        return root

    def test_declared_assets_are_nonrecursive_and_bind_icons_fonts_and_variants(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_asset_fixture(temporary)
            self.assertEqual({"assets/skills/index.json", "assets/product_icons/sql.png",
                              "assets/product_icons/2.0x/sql.png", "assets/fonts/OFL.txt", "assets/fonts/regular.ttf"},
                             set(app_build.declared_flutter_assets(root)))

    def test_declared_asset_omission_or_unsupported_form_fails_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_asset_fixture(temporary)
            (root / "assets/fonts/regular.ttf").unlink()
            with self.assertRaises(RuntimeError):
                app_build.declared_flutter_assets(root)
            (root / "pubspec.yaml").write_text("flutter:\n  assets:\n    - path: assets/product_icons/\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                app_build.declared_flutter_assets(root)
            (root / "pubspec.yaml").write_text("flutter:\n  assets:\n    - ../outside/\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                app_build.declared_flutter_assets(root)

    def test_inspection_rejects_missing_duplicate_or_changed_product_icon(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = self.make_asset_fixture(temporary)
            expected = app_build.declared_flutter_assets(root)
            prefix = "data/flutter_assets/packages/qfli_studio_core/"
            names = [prefix + name for name in expected]
            content = {prefix + name: source.read_bytes() for name, source in expected.items()}
            context = SimpleNamespace(manifest={})
            with mock.patch.object(app_build, "ROOT", root), mock.patch.object(
                    app_build, "declared_flutter_assets", side_effect=[{}, expected]):
                app_build.inspect_assets(context, names, content.__getitem__)
            self.assertEqual(len(expected), context.manifest["assetCountVerified"])
            icon = prefix + "assets/product_icons/sql.png"
            for case in ("missing", "duplicate", "changed"):
                with self.subTest(case=case):
                    candidate_names, candidate_content = list(names), dict(content)
                    if case == "missing":
                        candidate_names.remove(icon)
                    elif case == "duplicate":
                        candidate_names.append(icon)
                    else:
                        candidate_content[icon] = b"wrong source bytes"
                    with mock.patch.object(app_build, "ROOT", root), mock.patch.object(
                            app_build, "declared_flutter_assets", side_effect=[{}, expected]), self.assertRaises(RuntimeError):
                        app_build.inspect_assets(context, candidate_names, candidate_content.__getitem__)

    def linux_context(self, bundle, outputs=None):
        return SimpleNamespace(manifest={"checksNotRun": []}, command=mock.Mock(side_effect=outputs or [
            f"libmysqlclient.so => {bundle / 'qfli_mysql/lib/libmysqlclient.so'} (0x0)\n", "libc.so => system\n", "libc.so => system\n"]))

    def test_linux_count_and_paths_describe_only_actual_ldd_targets(self):
        bundle = Path("/fixture/bundle")
        context = self.linux_context(bundle)
        app_build.inspect_linux_dependencies(context, bundle, {})
        checked = [str(call.args[0][1]).replace("\\", "/").removeprefix(str(bundle).replace("\\", "/") + "/")
                   for call in context.command.call_args_list]
        self.assertEqual(["qfli_mysql/lib/libqfli_mysql_bridge.so", "qfli_mysql/bin/mysqld",
                          "qfli_mysql/bin/qfli_mysql_launcher"], checked)
        self.assertEqual(checked, context.manifest["linuxDependencyInspectionPaths"])
        self.assertEqual(3, context.manifest["linuxDependencyInspectionCount"])
        self.assertIn("linux_full_bundle_dependency_closure", context.manifest["checksNotRun"])

    def test_linux_unresolved_dependency_or_external_client_is_rejected(self):
        bundle = Path("/fixture/bundle")
        good_bridge = f"libmysqlclient.so => {bundle / 'qfli_mysql/lib/libmysqlclient.so'} (0x0)\n"
        cases = (["libmysqlclient.so => not found\n"], ["libmysqlclient.so => /usr/lib/libmysqlclient.so\n"],
                 [good_bridge, "libmissing.so => not found\n"],
                 [good_bridge, "libc.so => system\n", "libmissing.so => not found\n"])
        for outputs in cases:
            with self.subTest(outputs=outputs):
                context = self.linux_context(bundle, outputs)
                with self.assertRaises(RuntimeError):
                    app_build.inspect_linux_dependencies(context, bundle, {})
                self.assertNotIn("linuxDependencyInspectionCount", context.manifest)


if __name__ == "__main__":
    unittest.main()
