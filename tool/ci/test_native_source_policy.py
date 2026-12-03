"""Native source distribution policy regressions; execute on GitHub only."""
from __future__ import annotations

import fnmatch
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import package_native_sources as sources


@unittest.skipUnless(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "CI-only policy tests")
class NativeSourcePolicyTests(unittest.TestCase):
    def test_allowlist_is_unique_existing_regular_source(self):
        self.assertEqual(len(sources.SOURCE_FILES), len(set(sources.SOURCE_FILES)))
        root = Path(__file__).resolve().parents[2]
        for name in sources.SOURCE_FILES:
            with self.subTest(name=name):
                sources.check_name(name)
                self.assertTrue((root / name).is_file())
                self.assertFalse((root / name).is_symlink())

    def test_native_reproduction_inputs_remain_explicit(self):
        required = {
            "LICENSE", ".github/workflows/native-build.yml", "native/CMakeLists.txt",
            "native/runtime/CMakeLists.txt", "native/third_party/sqlite/sqlite3.c",
            "native/mysql/build-host-tools.sh", "native/mysql/prepare-source.sh",
            "native/mysql/build-mysql-ohos.sh", "native/mysql/build-openssl-ohos.sh",
            "native/mysql/patches/0001-ohos-platform.patch",
            "native/mysql/android/0001-android-platform.patch",
            "native/mysql/android/0002-android-types.patch",
            "native/mysql/desktop/launcher.cpp", "native/mysql/package-runtime.cmake",
            "ohos/entry/src/main/cpp/qfli_sql_napi.cpp",
            "ohos/entry/src/main/cpp/qfli_mysql_proto_probe.cpp",
            "tool/ci/build_android_native.sh", "tool/ci/build-ios-sqlite.sh",
            "tool/ci/package_native.py", "tool/ci/package_native_sources.py",
        }
        self.assertTrue(required.issubset(sources.SOURCE_FILES))

    def test_sensitive_or_generated_member_names_fail_closed(self):
        forbidden = (
            "ohos/build-profile.json5", "ohos/entry/build-profile.json5",
            "android/local.properties", ".trellis/tasks/research/device.log",
            ".trellis/.runtime/sessions/session.json", "native/build/output.so",
            "native/src/device.log", "credentials/token.json", "signing/profile.json",
            "native/src/private.key", "native/src/cert.PEM", "native/src/store.p12",
            "native/src/store.pfx", "native/src/store.jks", "native/src/store.keystore",
            "native/src/id_rsa", "native/src/.env.production", "../LICENSE",
            "/LICENSE", "native\\src\\bridge.cpp", "node_modules/tool.js",
        )
        for name in forbidden:
            with self.subTest(name=name), self.assertRaises(RuntimeError):
                sources.check_name(name)
            self.assertNotIn(name, sources.SOURCE_FILES)

    def test_local_packaging_cannot_start(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(sys, "argv", ["package_native_sources.py", "--output", "unused.tar.gz"]):
            with self.assertRaisesRegex(RuntimeError, "GitHub-hosted"):
                sources.main()


@unittest.skipUnless(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "CI-only workflow contract tests")
class WorkflowArtifactContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        cls.app_workflow = (cls.root / ".github/workflows/app-build.yml").read_text(encoding="utf-8")
        cls.native_workflow = (cls.root / ".github/workflows/native-build.yml").read_text(encoding="utf-8")
        cls.cloud_workflow = (cls.root / ".github/workflows/cloud-validation.yml").read_text(encoding="utf-8")
        cls.descriptor = json.loads((cls.root / ".github/release-artifacts.json").read_text(encoding="utf-8"))

    def test_build_and_validation_workflows_have_literal_pull_request_triggers(self):
        for name, workflow in (("app-build", self.app_workflow), ("native-build", self.native_workflow),
                               ("cloud-validation", self.cloud_workflow)):
            with self.subTest(workflow=name):
                self.assertRegex(workflow, r"(?m)^  pull_request:\n    branches: \[main\]$")

    def test_windows_git_long_paths_are_enabled_before_flutter_dependency_checkout(self):
        step = self._step_block(self.app_workflow, "Enable Windows Git long paths")
        self.assertIn("        if: matrix.platform == 'windows'", step)
        self.assertIn("git config --global core.longpaths true", step)
        self.assertIn('test "$(git config --global --get core.longpaths)" = true', step)
        self.assertLess(self.app_workflow.index(step),
                        self.app_workflow.index("      - name: Check out the pinned shared core"))
        self.assertLess(self.app_workflow.index(step),
                        self.app_workflow.index("      - name: Bootstrap the pinned Flutter-OH SDK"))
        self.assertLess(self.app_workflow.index(step),
                        self.app_workflow.index("      - name: Build the application"))

    def test_linux_build_prerequisites_include_secure_storage_secret_service_headers(self):
        step = self._step_block(self.app_workflow, "Install Linux application build tools")
        self.assertIn("        if: matrix.platform == 'linux'", step)
        self.assertIn("sudo apt-get install -y", step)
        self.assertIn("libsecret-1-dev", step)

    def test_native_matrix_matches_supported_64_bit_android_targets(self):
        match = re.search(r"(?m)^        abi: \[([^]]+)\]$", self.native_workflow)
        self.assertIsNotNone(match)
        abis = match.group(1).split(", ")
        self.assertEqual(abis, ["arm64-v8a", "x86_64"])
        import app_build
        import resolve_app_inputs
        self.assertEqual({row["arch"] for row in app_build.plan("android")["include"]}, set(abis))
        self.assertEqual(set(resolve_app_inputs.NATIVE_TARGET_ARTIFACTS["android"]),
                         {f"native-android-{abi}" for abi in abis})

    def test_application_workflow_uses_same_run_native_producer_and_candidate(self):
        self.assertIn("uses: ./.github/workflows/native-build.yml", self.app_workflow)
        self.assertIn('test "$NATIVE_RUN_ID" = "$GITHUB_RUN_ID"', self.app_workflow)
        self.assertIn("--allow-current-run", self.app_workflow)
        self.assertIn("lock_sha256: ${{ steps.lock.outputs.sha256 }}", self.app_workflow)

    def test_native_handoff_rejects_failed_cancelled_or_skipped_required_producers(self):
        step = self._step_block(self.native_workflow, "Require every selected native producer job")
        script_lines = []
        for line in step.split("        run: |\n", 1)[1].splitlines():
            if line and not line.startswith("          "):
                break
            script_lines.append(line[10:])
        script = "\n".join(script_lines)
        required = ("SOURCE_RESULT", "ANDROID_RESULT", "OHOS_RESULT", "IOS_RESULT")
        scenarios = [("all", dict.fromkeys(required, "success"), True),
                     ("", dict.fromkeys(required, "success"), True)]
        for field in required:
            for result in ("failure", "cancelled", "skipped"):
                outcomes = dict.fromkeys(required, "success")
                outcomes[field] = result
                scenarios.append(("all", outcomes, False))
        for target in ("android", "ohos", "ios"):
            selected = f"{target.upper()}_RESULT"
            outcomes = dict.fromkeys(required, "skipped")
            outcomes.update(SOURCE_RESULT="success", **{selected: "success"})
            scenarios.append((target, outcomes, True))
            scenarios.append((target, dict(outcomes, **{selected: "skipped"}), False))
        for target, outcomes, expected_success in scenarios:
            with self.subTest(target=target, outcomes=outcomes), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "output"
                environment = {"PATH": os.environ["PATH"], **outcomes, "TARGET": target, "GITHUB_RUN_ID": "123",
                               "GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(Path(temporary) / "summary")}
                result = subprocess.run(["bash", "-c", script], env=environment,
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode == 0, expected_success, result.stdout + result.stderr)
                self.assertEqual(output.read_text(encoding="utf-8") if output.exists() else "",
                                 "run_id=123\n" if expected_success else "")

    def test_release_globs_select_packages_and_exclude_application_logs(self):
        self.assertEqual(self.descriptor["schema"], 1)
        self.assertEqual(self.descriptor["branch"], "main")
        android = self.descriptor["android"]
        self.assertEqual(android["workflow"], "app-build.yml")
        self.assertEqual(android["applicationId"], "com.azurekiln.qfli.sqlab")
        self.assertEqual(android["artifact"], "app-android-*")
        self.assertEqual(android["files"], ["packages/*.apk"])
        package_block = self._step_block(self.app_workflow, "Upload application package")
        logs_block = self._step_block(self.app_workflow, "Upload logs")
        package_name = re.search(r"(?m)^          name: (.+)$", package_block).group(1)
        logs_name = re.search(r"(?m)^          name: (.+)$", logs_block).group(1)
        self.assertEqual(package_name, "${{ matrix.artifact }}")
        self.assertEqual(logs_name, "logs-${{ matrix.artifact }}")
        self.assertIn("        if: success()", package_block)
        self.assertIn("        if: always()", logs_block)

        import app_build
        artifacts = {}
        for row in app_build.plan("all")["include"]:
            artifact = row["artifact"]
            files = [f"packages/QFLISQLab-{row['arch']}.apk"] if row["platform"] == "android" else []
            artifacts[package_name.replace("${{ matrix.artifact }}", artifact)] = files
            artifacts[logs_name.replace("${{ matrix.artifact }}", artifact)] = ["reports/build.log", "manifest.json"]
        artifacts["native-android-arm64-v8a-logs"] = ["build.log"]
        artifacts["flutter-intermediate-android-arm64-v8a"] = ["app.so"]
        selected = {name: files for name, files in artifacts.items()
                    if fnmatch.fnmatchcase(name, android["artifact"])}
        self.assertEqual(set(selected), {"app-android-arm64-v8a", "app-android-x86_64"})
        for files in selected.values():
            self.assertTrue(any(fnmatch.fnmatchcase(path, pattern)
                                for path in files for pattern in android["files"]))

    def test_ohos_release_selects_hap_and_app_from_the_package_directory(self):
        ohos = self.descriptor["ohos"]
        self.assertEqual(ohos["workflow"], "app-build.yml")
        self.assertEqual(ohos["bundleName"], "com.azurekiln.qfli.sql")
        self.assertEqual(ohos["artifact"], "app-ohos-arm64")
        self.assertNotEqual(self.descriptor["android"]["applicationId"], ohos["bundleName"])
        ohos_artifacts = (ohos["artifact"], f"logs-{ohos['artifact']}", "native-ohos-arm64-logs")
        self.assertEqual([name for name in ohos_artifacts
                          if fnmatch.fnmatchcase(name, ohos["artifact"])], [ohos["artifact"]])
        self.assertEqual(ohos["hap"], ["packages/*.hap"])
        self.assertEqual(ohos["app"], ["packages/*.app"])
        archive_files = ["packages/QFLISQLab-ohos-arm64-unsigned.hap",
                         "packages/QFLISQLab-ohos-arm64-unsigned.app"]
        for patterns in (ohos["hap"], ohos["app"]):
            self.assertEqual(sum(fnmatch.fnmatchcase(path, pattern)
                                 for path in archive_files for pattern in patterns), 1)

    @staticmethod
    def _step_block(workflow, name):
        marker = f"      - name: {name}\n"
        start = workflow.index(marker)
        end = workflow.find("\n      - name:", start + len(marker))
        return workflow[start:] if end < 0 else workflow[start:end]


if __name__ == "__main__":
    unittest.main()
