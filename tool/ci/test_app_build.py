"""Hosted-only regression tests for the application build helper.

These tests deliberately skip on developer machines. They never build the
application or download dependencies. A macOS-hosted smoke test compiles and
strips a throwaway Mach-O to check the Runner export parser.
"""
from __future__ import annotations

from contextlib import contextmanager, redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import stat
import struct
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock
import zipfile

import app_build


HOSTED = os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
DARWIN_HOSTED = HOSTED and platform.system() == "Darwin"


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class AppBuildContractTests(unittest.TestCase):
    def test_plan_covers_all_requested_platforms_and_android_abis(self):
        matrix = app_build.plan()
        rows = {(row["platform"], row["arch"], row["runner"]) for row in matrix["include"]}
        self.assertEqual({"arm64-v8a", "x86_64"},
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
        self.assertEqual({"app-android-arm64-v8a", "app-android-x86_64"},
                         {row["artifact"] for row in matrix["include"]})
        self.assertEqual({"ios"}, {row["platform"] for row in app_build.plan("ios")["include"]})

    def test_android_application_id_accepts_aapt_release_line(self):
        self.assertEqual(
            "com.azurekiln.qfli.sqlab",
            app_build.android_application_id(
                "package: name='com.azurekiln.qfli.sqlab' versionCode='1' versionName='1.0.0'\n"
                "sdkVersion:'28' targetSdkVersion:'36'\n"),
        )

    def test_android_application_id_rejects_integration_and_foreign_ids(self):
        for package_id in ("com.azurekiln.qfli.sqlab.integrationtest", "com.example.foreign"):
            with self.subTest(package_id=package_id), self.assertRaisesRegex(RuntimeError, "release ID"):
                app_build.android_application_id(f"package: name='{package_id}' versionCode='1'\n")
        with self.assertRaisesRegex(RuntimeError, "parseable package ID"):
            app_build.android_application_id("application: label='QFLISQLab'\n")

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

    def test_extract_tar_preserves_valid_directories_and_file_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "fixture.tar"
            with tarfile.open(archive, "w") as package:
                for name in (".", "oracle", "oracle/lib"):
                    directory = tarfile.TarInfo(name)
                    directory.type = tarfile.DIRTYPE
                    package.addfile(directory)
                member = tarfile.TarInfo("oracle/lib/runtime.bin")
                contents = b"verified runtime bytes"
                member.size = len(contents)
                package.addfile(member, io.BytesIO(contents))
            destination = root / "output"
            self.assertEqual(destination, app_build.extract_archive(archive, destination))
            self.assertEqual(contents, (destination / member.name).read_bytes())

    def test_extract_tar_skips_repeated_empty_directories_without_reextracting_children(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "fixture.tar"
            directory = tarfile.TarInfo("oracle/bin")
            directory.type, directory.mode, directory.mtime = tarfile.DIRTYPE, 0o755, 123
            repeated = tarfile.TarInfo(directory.name)
            repeated.type, repeated.mode, repeated.mtime = tarfile.DIRTYPE, 0o700, 456
            member = tarfile.TarInfo("oracle/bin/runtime.bin")
            contents = b"verified runtime bytes"
            member.size = len(contents)
            with tarfile.open(archive, "w") as package:
                package.addfile(directory)
                package.addfile(member, io.BytesIO(contents))
                package.addfile(repeated)
                package.addfile(repeated)
            destination = root / "output"
            extract = tarfile.TarFile.extract
            with mock.patch.object(tarfile.TarFile, "extract", autospec=True, side_effect=extract) as extracted:
                self.assertEqual(destination, app_build.extract_archive(archive, destination))
            records = [call.args[1] for call in extracted.call_args_list]
            self.assertEqual([directory.name, member.name], [record.name for record in records])
            self.assertEqual((0o755, 123), (records[0].mode, records[0].mtime))
            self.assertEqual(contents, (destination / member.name).read_bytes())

    def test_extract_tar_rejects_duplicate_files_links_and_type_changes_with_details(self):
        cases = ((tarfile.REGTYPE, tarfile.REGTYPE), (tarfile.REGTYPE, tarfile.DIRTYPE),
                 (tarfile.DIRTYPE, tarfile.REGTYPE), (tarfile.DIRTYPE, tarfile.SYMTYPE),
                 (tarfile.DIRTYPE, tarfile.LNKTYPE))
        for first_type, second_type in cases:
            with self.subTest(first=first_type, second=second_type), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                archive = root / "fixture.tar"
                name = "oracle/runtime"
                members = []
                with tarfile.open(archive, "w") as package:
                    for kind, contents in ((first_type, b"old"), (second_type, b"newest")):
                        member = tarfile.TarInfo(name)
                        member.type = kind
                        member.size = len(contents) if kind == tarfile.REGTYPE else 0
                        member.linkname = "oracle/elsewhere" if kind in (tarfile.SYMTYPE, tarfile.LNKTYPE) else ""
                        package.addfile(member, io.BytesIO(contents) if kind == tarfile.REGTYPE else None)
                        members.append(member)
                destination = root / "output"
                with self.assertRaises(ValueError) as raised:
                    app_build.extract_archive(archive, destination)
                message = str(raised.exception)
                self.assertIn(f"Duplicate tar member in {archive.name}: {name!r}", message)
                for label, member in zip(("previous", "current"), members):
                    self.assertIn(
                        f"{label}(type={member.type!r}, linkname={member.linkname!r}, size={member.size})",
                        message)
                if first_type == tarfile.DIRTYPE:
                    self.assertTrue((destination / name).is_dir())
                else:
                    self.assertEqual(b"old", (destination / name).read_bytes())

    def test_extract_tar_rejects_nonempty_or_linked_directory_headers_on_either_record(self):
        for malformed_index in (0, 1):
            for field, value in (("size", 7), ("linkname", "oracle/elsewhere")):
                with self.subTest(record=malformed_index, field=field), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    archive, destination = root / "fixture.tar", root / "output"
                    records = [tarfile.TarInfo("oracle/bin"), tarfile.TarInfo("oracle/bin")]
                    for record in records:
                        record.type = tarfile.DIRTYPE
                    setattr(records[malformed_index], field, value)
                    package = mock.MagicMock()
                    package.__iter__.return_value = iter(records)
                    package.extract.side_effect = lambda member, target, **kwargs: (Path(target) / member.name).mkdir(parents=True)
                    with mock.patch.object(app_build.zipfile, "is_zipfile", return_value=False), \
                            mock.patch.object(app_build.tarfile, "open") as opened, \
                            self.assertRaises(ValueError) as raised:
                        opened.return_value.__enter__.return_value = package
                        app_build.extract_archive(archive, destination)
                    self.assertIn("Duplicate tar member", str(raised.exception))
                    self.assertEqual(1, package.extract.call_count)

    def test_extract_tar_rejects_duplicate_directory_when_target_is_missing_file_or_linked(self):
        for target_kind in ("missing", "file", "symlink", "parent_symlink", "destination_symlink"):
            with self.subTest(target=target_kind), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                archive, destination = root / "fixture.tar", root / "output"
                records = [tarfile.TarInfo("oracle/bin"), tarfile.TarInfo("oracle/bin")]
                for record in records:
                    record.type = tarfile.DIRTYPE
                package = mock.MagicMock()
                package.__iter__.return_value = iter(records)
                target = destination / "oracle/bin"

                def extract(member, target_directory, **kwargs):
                    target.parent.mkdir(parents=True)
                    if target_kind == "file":
                        target.write_bytes(b"foreign file")
                    elif target_kind != "missing":
                        target.mkdir()

                package.extract.side_effect = extract
                lstat = Path.lstat
                linked_path = {
                    "symlink": target,
                    "parent_symlink": target.parent,
                    "destination_symlink": destination,
                }.get(target_kind)

                def target_lstat(path, *args, **kwargs):
                    if path == linked_path:
                        return SimpleNamespace(st_mode=stat.S_IFLNK | 0o777)
                    return lstat(path, *args, **kwargs)

                with mock.patch.object(app_build.zipfile, "is_zipfile", return_value=False), \
                        mock.patch.object(app_build.tarfile, "open") as opened, \
                        mock.patch.object(Path, "lstat", autospec=True, side_effect=target_lstat), \
                        self.assertRaises(ValueError) as raised:
                    opened.return_value.__enter__.return_value = package
                    app_build.extract_archive(archive, destination)
                self.assertIn("Duplicate tar member", str(raised.exception))
                self.assertEqual(1, package.extract.call_count)

    def test_extract_tar_rejects_unsafe_member_before_extraction(self):
        for name in ("../outside", "/absolute", "C:/absolute", "a\\b"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                archive = root / "fixture.tar"
                member = tarfile.TarInfo(name)
                member.type = tarfile.DIRTYPE
                with tarfile.open(archive, "w") as package:
                    package.addfile(member)
                with mock.patch.object(tarfile.TarFile, "extract") as extract, self.assertRaises(ValueError):
                    app_build.extract_archive(archive, root / "output")
                extract.assert_not_called()

    def test_protected_source_diagnostic_only_records_requested_git_diff(self):
        for phase in ("build", "inspect", "finalize"):
            with self.subTest(phase=phase):
                # This context deliberately has no git_head/staging methods.
                # Recording a diagnostic must not enter native input staging.
                context = SimpleNamespace(command=mock.Mock(return_value=""))
                name = "macos/Runner.xcodeproj/project.pbxproj"
                with redirect_stdout(io.StringIO()):
                    self.assertIsNone(app_build.record_protected_source_diff(context, name, phase))
                context.command.assert_called_once_with(
                    ["git", "diff", "--no-ext-diff", "--", name],
                    f"protected-source-diff-{phase}-project")

    def test_protected_source_diagnostic_failure_does_not_replace_original_failure(self):
        context = SimpleNamespace(command=mock.Mock(side_effect=RuntimeError("diagnostic unavailable")))
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            self.assertIsNone(app_build.record_protected_source_diff(
                context, "macos/Runner.xcodeproj/project.pbxproj", "build"))
        self.assertIn("Could not record protected source diff", stderr.getvalue())
        self.assertIn("diagnostic unavailable", stderr.getvalue())
        context.command.assert_called_once()

    @contextmanager
    def apple_text_fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            stdout, stderr = io.StringIO(), io.StringIO()
            with mock.patch.object(app_build, "ROOT", root):
                yield root, stdout, stderr

    def record_apple(self, stdout, stderr):
        with redirect_stdout(stdout), redirect_stderr(stderr):
            app_build.record_apple_integration_text()
        return stdout.getvalue(), stderr.getvalue()

    def test_protected_source_diagnostic_emits_full_redacted_diff_beyond_command_tail(self):
        head = "+FIRST protected pbxproj marker"
        tail = "+LAST protected pbxproj marker"
        diff = "\n".join([head, *[f"+filler wiring line {index:05d}" for index in range(600)],
                          "+Authorization: Bearer top-secret-value",
                          "+password = hunter2-value",
                          "+source https://example.invalid/spec?raw-query-value=1",
                          "+token fixture-token-value", tail])
        context = SimpleNamespace(platform="android", command=mock.Mock(return_value=diff))
        stdout = io.StringIO()
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "fixture-token-value"}), redirect_stdout(stdout):
            self.assertIsNone(app_build.record_protected_source_diff(
                context, "ios/Runner.xcodeproj/project.pbxproj", "build"))
        output = stdout.getvalue()
        body = output.split("\n", 1)[1]
        self.assertTrue(output.startswith("--- Protected source diff: ios/Runner.xcodeproj/project.pbxproj (build) ---\n"))
        self.assertGreater(len(body), 12000)
        self.assertIn(head, body)
        self.assertIn(tail, body)
        self.assertTrue(body.endswith(tail + "\n"))
        for secret in ("top-secret-value", "hunter2-value", "raw-query-value", "fixture-token-value"):
            self.assertNotIn(secret, output)
        self.assertIn("[sensitive line redacted]", body)
        self.assertIn("https://example.invalid/spec?[redacted]", body)
        context.command.assert_called_once_with(
            ["git", "diff", "--no-ext-diff", "--", "ios/Runner.xcodeproj/project.pbxproj"],
            "protected-source-diff-build-project")

    def test_protected_source_diagnostic_rejects_redacted_output_over_byte_budget(self):
        for case in ("ascii", "multibyte"):
            with self.subTest(case=case):
                diff = "a" * (app_build.PROTECTED_DIFF_MAX_BYTES + 1) if case == "ascii" else "\u00e9" * (app_build.PROTECTED_DIFF_MAX_BYTES + 1)
                context = SimpleNamespace(platform="android", command=mock.Mock(return_value=diff))
                stdout, stderr = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertIsNone(app_build.record_protected_source_diff(
                        context, "macos/Runner.xcodeproj/project.pbxproj", "inspect"))
                self.assertEqual("", stdout.getvalue())
                self.assertIn("protected-source diff exceeds", stderr.getvalue())
                self.assertIn("byte limit", stderr.getvalue())

    def test_apple_integration_text_records_only_allowlisted_redacted_files(self):
        with self.apple_text_fixture() as (root, stdout, stderr):
            (root / "ios").mkdir()
            (root / "macos").mkdir()
            # Raw diagnostic decoding preserves fixture newlines on every host.
            (root / "ios/Podfile").write_bytes(
                b"platform :ios\nAuthorization: Bearer pod-secret-value\n")
            (root / "ios/Runner").mkdir()
            (root / "ios/Runner/Info.plist").write_text("unlisted integration text\n", encoding="utf-8")
            (root / "macos/Podfile").write_text("platform :osx", encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "fixture-token-value"}):
                output, errors = self.record_apple(stdout, stderr)
        self.assertEqual("", errors)
        self.assertTrue(output.startswith("--- Apple integration text: ios/Podfile ---\nplatform :ios\n"))
        self.assertIn("--- Apple integration text: macos/Podfile ---\nplatform :osx\n", output)
        self.assertTrue(output.endswith("platform :osx\n"))
        self.assertIn("[sensitive line redacted]", output)
        for secret in ("pod-secret-value", "fixture-token-value", "unlisted integration text"):
            self.assertNotIn(secret, output)
        self.assertNotIn("ios/Runner/Info.plist", output)

    def test_apple_integration_text_rejects_oversize_linked_and_budget_excess(self):
        for case in ("oversize", "directory", "symlink", "total-budget"):
            with self.subTest(case=case), self.apple_text_fixture() as (root, stdout, stderr):
                (root / "ios").mkdir()
                target = root / "ios/Podfile"
                heading = "--- Apple integration text: ios/Podfile ---\n"
                text = "platform :ios"
                # The emitted block appends the final newline. Budget exactly
                # heading+text: a helper that omits that newline from its total
                # would accept this block, so rejection proves the count.
                budget = len(heading) + len(text) if case == "total-budget" else app_build.PROTECTED_DIFF_MAX_BYTES
                if case == "oversize":
                    target.write_bytes(b"x" * (app_build.APPLE_INTEGRATION_FILE_MAX_BYTES + 1))
                    expected = f"exceeds {app_build.APPLE_INTEGRATION_FILE_MAX_BYTES}-byte limit"
                elif case == "directory":
                    target.mkdir()
                    expected = "not a regular public text file"
                elif case == "symlink":
                    target.write_text(text, encoding="utf-8")
                    expected = "path contains a symbolic link"
                else:
                    target.write_text(text, encoding="utf-8")
                    expected = f"Apple integration text exceeds {budget}-byte total limit"
                lstat = Path.lstat

                def link_lstat(path, *args, **kwargs):
                    if case == "symlink" and path == target:
                        return SimpleNamespace(st_mode=stat.S_IFLNK | 0o777)
                    return lstat(path, *args, **kwargs)

                with mock.patch.object(app_build, "PROTECTED_DIFF_MAX_BYTES", budget), \
                        mock.patch.object(Path, "lstat", autospec=True, side_effect=link_lstat):
                    output, errors = self.record_apple(stdout, stderr)
                self.assertEqual("", output)
                self.assertIn("Could not record Apple integration text ios/Podfile", errors)
                self.assertIn(expected, errors)

    def test_apple_integration_text_accepts_exact_fit_rendered_block(self):
        with self.apple_text_fixture() as (root, stdout, stderr):
            (root / "ios").mkdir()
            text = "platform :ios"
            (root / "ios/Podfile").write_text(text, encoding="utf-8")
            heading = "--- Apple integration text: ios/Podfile ---\n"
            budget = len(heading) + len(text) + 1
            with mock.patch.object(app_build, "PROTECTED_DIFF_MAX_BYTES", budget):
                output, errors = self.record_apple(stdout, stderr)
        self.assertEqual("", errors)
        self.assertEqual(heading + text + "\n", output)
        self.assertEqual(budget, len(output.encode("utf-8")))

    @contextmanager
    def protected_guard_fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root, core = parent / "qflistudio-sql", parent / "qflistudio-core"
            editor, terminal = core / "vendor/re_editor", core / "vendor/xterm"
            for directory in (root, core, editor, terminal):
                directory.mkdir(parents=True, exist_ok=True)
            (root / "pubspec.yaml").write_text(
                "name: fixture\ndependencies:\n  qfli_studio_core:\n    path: ../qflistudio-core\n",
                encoding="utf-8")
            package_file = root / ".dart_tool/package_config.json"
            package_file.parent.mkdir()
            package_file.write_text(json.dumps({"configVersion": 2, "packages": [
                {"name": name, "rootUri": Path(os.path.relpath(directory, package_file.parent)).as_posix()}
                for name, directory in (("qfli_studio_core", core), ("re_editor", editor), ("xterm", terminal))]}),
                encoding="utf-8")
            protected = root / "ios/Runner.xcodeproj/project.pbxproj"
            protected.parent.mkdir(parents=True)
            protected.write_text("original CocoaPods wiring\n", encoding="utf-8")
            name = str(protected.relative_to(root)).replace(os.sep, "/")
            manifest = {"staged": True, "flutterReady": True,
                        "protectedSources": {name: app_build.digest(protected)}}
            protected.write_text("changed CocoaPods wiring\n", encoding="utf-8")
            context = SimpleNamespace(platform="ios", arch="arm64", manifest=manifest, flutter=mock.Mock(),
                                      command=mock.Mock(), save=mock.Mock())
            with mock.patch.object(app_build, "ROOT", root):
                yield context, manifest, name

    def test_protected_source_diagnostic_bounds_fully_rendered_output(self):
        name, phase = "ios/Runner.xcodeproj/project.pbxproj", "finalize"
        heading = f"--- Protected source diff: {name} ({phase}) ---\n"
        body = app_build.PROTECTED_DIFF_MAX_BYTES - len(heading.encode("utf-8")) - 1
        context = SimpleNamespace(platform="android", command=mock.Mock(return_value="a" * body))
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            app_build.record_protected_source_diff(context, name, phase)
        output = stdout.getvalue()
        self.assertEqual("", stderr.getvalue())
        self.assertEqual(heading + "a" * body + "\n", output)
        self.assertEqual(app_build.PROTECTED_DIFF_MAX_BYTES, len(output.encode("utf-8")))
        for extra in (1, 2):
            with self.subTest(extra=extra):
                context.command.return_value = "a" * (body + extra)
                stdout, stderr = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    app_build.record_protected_source_diff(context, name, phase)
                self.assertEqual("", stdout.getvalue())
                self.assertIn(f"protected-source diff exceeds {app_build.PROTECTED_DIFF_MAX_BYTES}-byte limit",
                              stderr.getvalue())

    def test_build_guard_keeps_original_exception_when_diff_command_fails(self):
        with self.protected_guard_fixture() as (context, _, name):
            context.command.side_effect = RuntimeError("git diff unavailable")
            stderr = io.StringIO()
            with redirect_stderr(stderr), self.assertRaises(RuntimeError) as raised:
                app_build.build(context)
        self.assertEqual(f"Build unexpectedly changed protected source: {name}", str(raised.exception))
        self.assertIn("Could not record protected source diff", stderr.getvalue())
        self.assertIn("git diff unavailable", stderr.getvalue())
        self.assertEqual(2, context.flutter.call_count)
        context.save.assert_not_called()

    def test_build_guard_records_diff_before_raising_original_exception(self):
        with self.protected_guard_fixture() as (context, _, name):
            context.command.return_value = "+changed CocoaPods wiring"
            stdout = io.StringIO()
            with redirect_stdout(stdout), self.assertRaises(RuntimeError):
                app_build.build(context)
        self.assertIn(f"--- Protected source diff: {name} (build) ---\n", stdout.getvalue())
        self.assertTrue(stdout.getvalue().endswith("+changed CocoaPods wiring\n"))
        context.save.assert_not_called()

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
class IosPackageInspectionTests(unittest.TestCase):
    def retained_pod_symbols(self):
        podspec = (Path(__file__).resolve().parents[2] / "native/apple/podspec.rb").read_text(encoding="utf-8")
        lists = re.findall(r"\bsymbols\s*=\s*%w\[([^\]]+)\]", podspec)
        self.assertEqual(1, len(lists), "Apple podspec must declare one retained symbol list")
        self.assertIn("'OTHER_LDFLAGS' => '$(inherited) ' + symbols.map { |symbol| \"-Wl,-u,_#{symbol}\" }.join(' ')",
                      podspec)
        symbols = lists[0].split()
        self.assertEqual(len(symbols), len(set(symbols)))
        self.assertTrue(all(re.fullmatch(r"(?:qfli_sql|sqlite3)_[a-z0-9_]+", symbol) for symbol in symbols))
        return symbols

    def test_apple_retained_roots_cover_every_required_dart_and_inspection_symbol(self):
        retained = {"_" + symbol for symbol in self.retained_pod_symbols()}
        self.assertEqual(set(app_build.IOS_SQLITE_REQUIRED_EXPORTS), retained)
        dart = (Path(__file__).resolve().parents[2] / "lib/sqlite_ffi.dart").read_text(encoding="utf-8")
        dart_symbols = set(re.findall(r"'((?:qfli_sql|sqlite3)_[a-z0-9_]+)'", dart))
        self.assertIn("_optionalIntQuery(library, 'sqlite3_error_offset')", dart)
        dart_symbols.remove("sqlite3_error_offset")
        self.assertEqual({"_" + symbol for symbol in dart_symbols}, retained)

    @contextmanager
    def fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root, core = parent / "qflistudio-sql", parent / "qflistudio-core"
            for directory in (root, core):
                (directory / "assets").mkdir(parents=True)
                (directory / "pubspec.yaml").write_text(
                    "name: fixture\nversion: 1.0.0+1\nflutter:\n  assets:\n    - assets/lesson.txt\n",
                    encoding="utf-8")
                (directory / "assets/lesson.txt").write_bytes(directory.name.encode("ascii"))
            (root / "LICENSE").write_bytes(b"Fixture license\n")
            source = root / "build/ios/archive/Runner.xcarchive"
            app = source / "Products/Applications/Runner.app"
            app.mkdir(parents=True)
            (app / "Info.plist").write_bytes(plistlib.dumps({"CFBundleExecutable": "Runner"}))
            executable = app / "Runner"
            executable.write_bytes(struct.pack("<8I", 0xfeedfacf, 0x0100000c, 0, 2, 0, 0, 0, 0))
            for name, contents in (("assets/lesson.txt", b"qflistudio-sql"),
                                   ("packages/qfli_studio_core/assets/lesson.txt", b"qflistudio-core")):
                asset = app / "Frameworks/App.framework/flutter_assets" / name
                asset.parent.mkdir(parents=True, exist_ok=True)
                asset.write_bytes(contents)
            protected = root / "ios/Runner.xcodeproj/project.pbxproj"
            protected.parent.mkdir(parents=True)
            protected.write_bytes(b"reviewed CocoaPods source\n")
            output, work = parent / "artifacts", parent / "work"
            (output / "reports").mkdir(parents=True)
            work.mkdir()
            lock = parent / "candidate.lock.json"
            lock.write_bytes(b"{}\n")
            context = SimpleNamespace(
                platform="ios", arch="arm64", artifact="app-ios-arm64", output=output, work=work,
                reports=output / "reports", lock_path=lock, packages_owned=False,
                manifest={"built": True, "checksRun": [], "checksNotRun": [],
                          "artifact": "app-ios-arm64", "platform": "ios", "sourceCommit": "a" * 40,
                          "core": {"commit": "b" * 40}, "github": {"runId": "47052929755", "runAttempt": "1"},
                          "protectedSources": {"ios/Runner.xcodeproj/project.pbxproj": app_build.digest(protected)}})
            context.save = lambda: app_build.write_json(output / "manifest.json", context.manifest)
            exports = (f"{executable} [arm64]:\n    -exports:\n        offset      symbol\n"
                       "        0x00001234  _qfli_sql_execute\n"
                       "        0x00002345  _qfli_sql_result_free\n")
            sqlite_symbols = ("sqlite3_open_v2", "sqlite3_close", "sqlite3_busy_timeout", "sqlite3_set_authorizer",
                              "sqlite3_prepare_v2", "sqlite3_step", "sqlite3_finalize", "sqlite3_bind_parameter_count",
                              "sqlite3_bind_null", "sqlite3_bind_text", "sqlite3_column_count", "sqlite3_column_name",
                              "sqlite3_column_type", "sqlite3_column_text", "sqlite3_column_bytes", "sqlite3_changes",
                              "sqlite3_errmsg", "sqlite3_libversion")
            exports += "".join(f"        0x{0x3456 + index * 16:08X}  _{symbol}\n"
                               for index, symbol in enumerate(sqlite_symbols))
            responses = {"ios-sqlite-exports": exports}

            def command(parts, name):
                response = responses.get(name, "")
                if isinstance(response, Exception):
                    raise response
                if name == "ios-archive-package":
                    with zipfile.ZipFile(parts[-1], "w") as archive:
                        for path in sorted(source.rglob("*")):
                            if path.is_file():
                                archive.write(path, path.relative_to(source.parent).as_posix())
                elif name == "ios-archive-extract":
                    with zipfile.ZipFile(parts[-2]) as archive:
                        archive.extractall(parts[-1])
                return response

            context.command = mock.Mock(side_effect=command)
            with mock.patch.object(app_build, "ROOT", root), mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}):
                yield SimpleNamespace(context=context, source=source, app=app, executable=executable,
                                      protected=protected, exports=exports, responses=responses)

    @unittest.skipUnless(DARWIN_HOSTED, "Mach-O smoke test requires a GitHub-hosted macOS runner")
    def test_macos_dyld_exports_survive_stripping_the_mach_o_nlist(self):
        with tempfile.TemporaryDirectory(prefix="qfli-ios-export-smoke-") as temporary:
            root = Path(temporary)
            source = root / "sqlite_exports.c"
            main = root / "runner.c"
            object_file = root / "sqlite_exports.o"
            archive = root / "libqfli_sqlite_native.a"
            executable = root / "Runner"
            report = root / "reports"
            report.mkdir()
            # These functions are symbol-format stubs, not a SQLite runtime.
            retained = self.retained_pod_symbols()
            functions = "\n".join(
                f'__attribute__((visibility("default"))) int {symbol}(void) {{ return {index}; }}'
                for index, symbol in enumerate(retained, start=1))
            source.write_text(functions + "\n", encoding="utf-8")
            main.write_text("int main(void) { return 0; }\n", encoding="utf-8")
            # Mirror the static pod's real linker roots, including dead stripping.
            app_build.run(["xcrun", "clang", "-arch", "arm64", "-c", source, "-o", object_file],
                          report / "compile.log", cwd=root, timeout=60)
            app_build.run(["xcrun", "libtool", "-static", "-o", archive, object_file],
                          report / "static-archive.log", cwd=root, timeout=60)
            link_flags = [f"-Wl,-u,_{symbol}" for symbol in retained]
            app_build.run(["xcrun", "clang", "-arch", "arm64", "-Wl,-dead_strip", *link_flags,
                           main, archive, "-o", executable], report / "link.log", cwd=root, timeout=60)
            context = SimpleNamespace(command=lambda command, name: app_build.run(
                command, report / (name + ".log"), cwd=root, timeout=60))
            app_build.run(["xcrun", "lipo", executable, "-verify_arch", "arm64"],
                          report / "architecture.log", cwd=root, timeout=60)
            before_strip = context.command(["xcrun", "nm", "-g", executable], "nm-before-strip")
            for symbol in app_build.IOS_SQLITE_REQUIRED_EXPORTS:
                self.assertRegex(before_strip, rf"(?m)^\S+\s+T\s+{re.escape(symbol)}$")

            app_build.run(["xcrun", "strip", "-N", executable], report / "strip.log", cwd=root, timeout=60)
            load_commands = context.command(["xcrun", "otool", "-l", executable], "load-commands")
            symtabs = re.findall(r"(?ms)^\s*cmd LC_SYMTAB\s*$\n(.*?)(?=^\s*Load command \d+|\Z)",
                                 load_commands)
            self.assertLessEqual(len(symtabs), 1)
            if symtabs:
                self.assertRegex(symtabs[0], r"(?m)^\s*nsyms\s+0\s*$")
                fields = dict(re.findall(r"(?m)^\s*(symoff|stroff|strsize)\s+([0-9]+)\s*$", symtabs[0]))
                self.assertEqual({"symoff", "stroff", "strsize"}, set(fields))
                symoff, stroff, strsize = (int(fields[name]) for name in ("symoff", "stroff", "strsize"))
                image = executable.read_bytes()
                self.assertLessEqual(symoff, len(image))
                self.assertLessEqual(stroff + strsize, len(image))
                # strip -N can leave zero-filled alignment padding in an empty
                # 64-bit string table; nsyms, not strsize, proves nlist removal.
                self.assertEqual(b"\0" * strsize, image[stroff:stroff + strsize])
            app_build.inspect_ios_sqlite_exports(context, executable)

    def test_static_pod_in_stripped_runner_uses_arm64_dyld_exports_and_packages_roundtrip(self):
        with self.fixture() as fixture:
            context = fixture.context
            app_build.inspect(context)
            stdout = io.StringIO()
            with redirect_stdout(stdout):
                result = app_build.finalize(context, "success")
            self.assertTrue(result["applicationPackage"])
            self.assertEqual(2, result["assetCountVerified"])
            self.assertIn("protected_xcode_projects_unchanged", result["checksRun"])
            self.assertEqual([mock.call(["lipo", fixture.executable, "-verify_arch", "arm64"], "ios-architecture"),
                              mock.call(["xcrun", "dyld_info", "-arch", "arm64", "-exports", fixture.executable],
                                        "ios-sqlite-exports"),
                              mock.call(["xcrun", "vtool", "-show-build", fixture.executable], "ios-minimum-os")],
                             context.command.call_args_list[:3])
            self.assertFalse(any(call.args[0][0] == "nm" for call in context.command.call_args_list))
            self.assertFalse((fixture.app / "Frameworks/qfli_sqlite_native.framework").exists())
            package = result["packages"][0]
            self.assertTrue(package["path"].endswith("-unsigned.xcarchive.zip"))
            self.assertEqual(app_build.digest(context.output / package["path"]), package["sha256"])
            receipt = json.loads(stdout.getvalue().removeprefix("QFLI_PACKAGE_RECEIPT "))
            self.assertEqual(result["packages"], receipt["packages"])

    def test_ios_rejects_missing_malformed_undefined_or_indirect_bridge_exports(self):
        invalid = ("", "not export data", "no exported symbol information", "U _qfli_sql_execute",
                   "0000000100001234 T _qfli_sql_execute", "0x00001234 _qfli_sql_execute_suffix",
                   "0x00001234 _qfli_sql_execute [weak-def]", "0x00001234 _qfli_sql_execute [absolute]",
                   "0x00001234 _qfli_sql_execute [per-thread]", "0x00000000 _qfli_sql_execute",
                   "[re-export] _qfli_sql_execute (from another.framework/another)",
                   "0x00001234 _qfli_sql_execute\n        malformed export data")
        for line in invalid:
            with self.subTest(line=line), self.fixture() as fixture:
                fixture.responses["ios-sqlite-exports"] = fixture.exports.replace(
                    "0x00001234  _qfli_sql_execute", line)
                # An unrelated embedded framework or debug symbol table is not a fallback.
                other = fixture.app / "Frameworks/qfli_sqlite_native.framework/qfli_sqlite_native"
                other.parent.mkdir(parents=True)
                other.write_bytes(b"_qfli_sql_execute")
                with self.assertRaisesRegex(RuntimeError, "Malformed iOS Runner|no linked SQLite bridge export"):
                    app_build.inspect(fixture.context)
                self.assertFalse((fixture.context.output / "packages").exists())
                self.assertNotIn("inspectionComplete", fixture.context.manifest)
                inspected = [call.args[0][-1] for call in fixture.context.command.call_args_list]
                self.assertNotIn(other, inspected)

    def test_ios_requires_each_dart_sqlite_symbol_and_handles_trailing_rpaths(self):
        with self.fixture() as fixture:
            fixture.responses["ios-sqlite-exports"] += "    -rpaths:\n        @executable_path/Frameworks\n"
            self.assertEqual(fixture.source, app_build.inspect_apple(fixture.context))
        with self.fixture() as fixture:
            definitions = fixture.exports.splitlines()[3:]
            self.assertEqual(20, len(definitions))
            for definition in definitions:
                with self.subTest(symbol=definition.split()[-1]):
                    fixture.responses["ios-sqlite-exports"] = fixture.exports.replace(definition + "\n", "")
                    with self.assertRaisesRegex(RuntimeError, "no linked SQLite bridge export"):
                        app_build.inspect_apple(fixture.context)

    def test_ios_rejects_wrong_image_architecture_header_and_missing_free_export(self):
        for case in ("foreign-image", "other-architecture", "no-header", "duplicate", "missing-free",
                     "empty", "not-text", "missing-export-header", "malformed-column-header"):
            with self.subTest(case=case), self.fixture() as fixture:
                output = fixture.exports
                if case == "foreign-image":
                    output = output.replace(f"{fixture.executable} [arm64]:", "other.framework/other [arm64]:")
                elif case == "other-architecture":
                    output = output.replace("[arm64]:", "[x86_64]:")
                elif case == "no-header":
                    output = output.split("\n", 1)[1]
                elif case == "duplicate":
                    output += "        0x00003456  _qfli_sql_execute\n"
                elif case == "missing-free":
                    output = output.replace("0x00002345  _qfli_sql_result_free", "0x00002345  _another_export")
                elif case == "empty":
                    output = ""
                elif case == "not-text":
                    output = None
                elif case == "missing-export-header":
                    output = output.replace("    -exports:\n", "")
                else:
                    output = output.replace("offset      symbol", "address      import")
                fixture.responses["ios-sqlite-exports"] = output
                with self.assertRaisesRegex(RuntimeError, "Malformed iOS Runner|no linked SQLite bridge export"):
                    app_build.inspect_apple(fixture.context)

    def test_ios_propagates_architecture_and_unreadable_export_failures(self):
        for command in ("ios-architecture", "ios-sqlite-exports"):
            with self.subTest(command=command), self.fixture() as fixture:
                fixture.responses[command] = RuntimeError("command failed closed")
                with self.assertRaisesRegex(RuntimeError, "command failed closed"):
                    app_build.inspect(fixture.context)
                names = [call.args[1] for call in fixture.context.command.call_args_list]
                self.assertNotIn("ios-minimum-os", names)
                if command == "ios-architecture":
                    self.assertNotIn("ios-sqlite-exports", names)
                self.assertFalse((fixture.context.output / "packages").exists())

    def test_ios_preserves_inspection_source_and_unsigned_profile_guards(self):
        for case in ("changed-source", "provisioned"):
            with self.subTest(case=case), self.fixture() as fixture:
                if case == "changed-source":
                    fixture.protected.write_bytes(b"unreviewed CocoaPods source\n")
                    error = "Inspection detected a changed Xcode project"
                else:
                    (fixture.app / "embedded.mobileprovision").write_bytes(b"not unsigned")
                    error = "Unsigned iOS package unexpectedly contains a provisioning profile"
                with mock.patch.object(app_build, "record_protected_source_diff") as diagnostic:
                    with self.assertRaisesRegex(RuntimeError, error):
                        app_build.inspect(fixture.context)
                    if case == "changed-source":
                        diagnostic.assert_called_once_with(
                            fixture.context, "ios/Runner.xcodeproj/project.pbxproj", "inspect")
                self.assertFalse((fixture.context.output / "packages").exists())


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class OhosPackageContractTests(unittest.TestCase):
    @staticmethod
    def archive_bytes(members):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w") as package:
            for name, contents in members.items():
                package.writestr(name, contents)
        return output.getvalue()

    @staticmethod
    def arm64_elf():
        data = bytearray(160)
        data[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HH", data, 16, 3, 183)
        struct.pack_into("<Q", data, 32, 64)
        struct.pack_into("<HH", data, 54, 56, 1)
        struct.pack_into("<I", data, 64, 1)
        struct.pack_into("<Q", data, 112, 4096)
        return bytes(data)

    @contextmanager
    def fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root, core = parent / "qflistudio-sql", parent / "qflistudio-core"
            for directory in (root, core):
                (directory / "assets").mkdir(parents=True)
                (directory / "pubspec.yaml").write_text(
                    "name: fixture\nversion: 1.0.0+1\nflutter:\n  assets:\n    - assets/lesson.txt\n",
                    encoding="utf-8")
                (directory / "assets/lesson.txt").write_bytes(directory.name.encode("ascii"))
            (root / "LICENSE").write_text("Fixture license\n", encoding="utf-8")
            module = {"app": {"bundleName": "com.azurekiln.qfli.sql", "debug": False, "buildMode": "release"},
                      "module": {"name": "entry", "type": "entry", "requestPermissions": [
                          {"name": "ohos.permission.INTERNET"}, {"name": "ohos.permission.READ_PASTEBOARD"}]}}
            pack = {"summary": {"app": {"bundleName": "com.azurekiln.qfli.sql"}}}
            members = {"module.json": json.dumps(module), "pack.info": json.dumps(pack),
                       "resources/rawfile/mysql/runtime.json": "{}",
                       "resources/rawfile/flutter_assets/assets/lesson.txt": b"qflistudio-sql",
                       "resources/rawfile/flutter_assets/packages/qfli_studio_core/assets/lesson.txt": b"qflistudio-core"}
            for library in ("libqfli_mysql.so", "libqfli_mysql_server.so", "libqfli_mysql_launcher.so",
                            "libqfli_mysql_server_proto.so", "libqfli_sql.so", "libqfli_git.so", "libflutter.so", "libapp.so"):
                members[f"libs/arm64-v8a/{library}"] = self.arm64_elf()
            hap = root / "ohos/entry/build/default/outputs/default/entry-default-unsigned.hap"
            app = root / "build/ohos/app/ohos-default-unsigned.app"
            hap.parent.mkdir(parents=True)
            app.parent.mkdir(parents=True)
            hap.write_bytes(self.archive_bytes(members))
            app.write_bytes(self.archive_bytes({"pack.info": json.dumps(pack), "entry.hap": hap.read_bytes()}))
            output, work = parent / "artifacts", parent / "work"
            (output / "reports").mkdir(parents=True)
            work.mkdir()
            lock_path = parent / "candidate.lock.json"
            lock_path.write_text("{}\n", encoding="utf-8")
            context = SimpleNamespace(
                platform="ohos", arch="arm64", artifact="app-ohos-arm64", work=work, output=output,
                reports=output / "reports", lock_path=lock_path, packages_owned=False,
                manifest={"built": True, "checksRun": [], "checksNotRun": [],
                          "artifact": "app-ohos-arm64", "platform": "ohos",
                          "sourceCommit": "a" * 40,
                          "core": {"repository": "azurekiln2333/qflistudio-core", "commit": "b" * 40},
                          "github": {"repository": "azurekiln2333/qflistudio-sql",
                                     "runId": "46826925964", "runAttempt": "2"},
                          "ohosOutputs": {"hap": {"sha256": app_build.digest(hap)},
                                          "app": {"sha256": app_build.digest(app)}},
                          "ohosAppBuild": {"output": str(app)}})
            context.save = lambda: app_build.write_json(output / "manifest.json", context.manifest)
            with mock.patch.object(app_build, "ROOT", root), mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}):
                yield SimpleNamespace(root=root, context=context, hap=hap, app=app, members=members, module=module, pack=pack)

    def test_inspect_and_finalize_publish_both_packages_and_complete_checksums(self):
        with self.fixture() as fixture:
            context = fixture.context
            app_build.inspect(context)
            context.manifest["inputs"] = {"unrelatedFixture": "do-not-log-manifest"}
            stdout = io.StringIO()
            with redirect_stdout(stdout), mock.patch.dict(os.environ, {"PRIVATE_FIXTURE": "do-not-log-env"}):
                result = app_build.finalize(context, "success")
            paths = {entry["path"] for entry in result["packages"]}
            self.assertEqual({"packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.hap",
                              "packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.app"}, paths)
            self.assertTrue(result["applicationPackage"])
            self.assertTrue(result["ohosUnsigned"])
            self.assertEqual("com.azurekiln.qfli.sql", result["ohosBundleName"])
            self.assertEqual(2, result["ohosHapInspection"]["assetCountVerified"])
            self.assertEqual(app_build.digest(fixture.hap), result["ohosAppInspection"]["nestedHapSha256"])
            self.assertEqual(8, len(result["nativeLibraries"]))
            self.assertEqual(paths, {item["path"] for item in result["ohosOutputs"]["packages"].values()})
            listed = app_build.verify_checksums(context.output)
            self.assertTrue(paths | {"manifest.json", "reports/app_inputs.used.lock.json", "licenses/LICENSE"} <= listed)
            saved = json.loads((context.output / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(result["packages"], saved["packages"])
            lines = stdout.getvalue().splitlines()
            self.assertEqual(1, len(lines))
            prefix = "QFLI_PACKAGE_RECEIPT "
            self.assertTrue(lines[0].startswith(prefix))
            receipt = json.loads(lines[0][len(prefix):])
            self.assertEqual({
                "schema": 1, "artifact": "app-ohos-arm64", "platform": "ohos",
                "sourceCommit": "a" * 40, "coreCommit": "b" * 40,
                "runId": "46826925964", "runAttempt": "2",
                "packages": saved["packages"],
            }, receipt)
            for package in receipt["packages"]:
                packaged_file = context.output / package["path"]
                self.assertEqual(packaged_file.stat().st_size, package["size"])
                self.assertEqual(app_build.digest(packaged_file), package["sha256"])
            self.assertNotIn("do-not-log", stdout.getvalue())

    def test_hap_rejects_wrong_identity_module_mode_permissions_and_contents(self):
        cases = ("bundle", "pack-bundle", "module", "module-type", "debug", "build-mode", "permissions",
                 "permission-shape", "abi", "elf", "missing-library", "runtime", "asset", "asset-bytes", "signed")
        for case in cases:
            with self.subTest(case=case), self.fixture() as fixture:
                members, module = fixture.members, fixture.module
                if case == "bundle":
                    module["app"]["bundleName"] = "com.example.foreign"
                elif case == "pack-bundle":
                    fixture.pack["summary"]["app"]["bundleName"] = "com.example.foreign"
                elif case in ("module", "module-type"):
                    module["module"]["name" if case == "module" else "type"] = "feature"
                elif case in ("debug", "build-mode"):
                    module["app"]["debug" if case == "debug" else "buildMode"] = True if case == "debug" else "debug"
                elif case == "permissions":
                    module["module"]["requestPermissions"].append({"name": "ohos.permission.LOCATION"})
                elif case == "permission-shape":
                    module["module"]["requestPermissions"] = ["ohos.permission.INTERNET"]
                elif case == "abi":
                    members["libs/x86_64/libextra.so"] = self.arm64_elf()
                elif case == "elf":
                    wrong = bytearray(self.arm64_elf())
                    struct.pack_into("<H", wrong, 18, 62)
                    members["libs/arm64-v8a/libapp.so"] = bytes(wrong)
                elif case == "missing-library":
                    del members["libs/arm64-v8a/libqfli_sql.so"]
                elif case == "runtime":
                    del members["resources/rawfile/mysql/runtime.json"]
                elif case == "asset":
                    del members["resources/rawfile/flutter_assets/assets/lesson.txt"]
                elif case == "asset-bytes":
                    members["resources/rawfile/flutter_assets/assets/lesson.txt"] = b"foreign source"
                elif case == "signed":
                    members[".pages.info"] = b"signing metadata"
                members["module.json"] = json.dumps(module)
                members["pack.info"] = json.dumps(fixture.pack)
                with zipfile.ZipFile(io.BytesIO(self.archive_bytes(members))) as package, self.assertRaises(RuntimeError):
                    app_build.inspect_ohos_hap(fixture.context, package)

    def test_hap_elf_mismatch_reports_member_actual_and_expected_header(self):
        with self.fixture() as fixture:
            member = "libs/arm64-v8a/libapp.so"
            wrong = bytearray(self.arm64_elf())
            struct.pack_into("<H", wrong, 18, 62)
            fixture.members[member] = bytes(wrong)
            with zipfile.ZipFile(io.BytesIO(self.archive_bytes(fixture.members))) as package:
                with self.assertRaises(RuntimeError) as raised:
                    app_build.inspect_ohos_hap(fixture.context, package)
            self.assertEqual(
                "Wrong ELF machine/type for arm64 in 'libs/arm64-v8a/libapp.so': "
                "expected type ET_EXEC(2) or ET_DYN(3), machine EM_AARCH64(183); "
                "actual type ET_DYN(3), machine EM_X86_64(62)",
                str(raised.exception))

    def test_hap_rejects_missing_or_malformed_metadata(self):
        for name in ("module.json", "pack.info"):
            for malformed in (False, True):
                with self.subTest(name=name, malformed=malformed), self.fixture() as fixture:
                    if malformed:
                        fixture.members[name] = "not JSON"
                    else:
                        del fixture.members[name]
                    with zipfile.ZipFile(io.BytesIO(self.archive_bytes(fixture.members))) as package, \
                            self.assertRaises((RuntimeError, json.JSONDecodeError)):
                        app_build.inspect_ohos_hap(fixture.context, package)

    def test_app_rejects_wrong_identity_hap_inventory_and_changed_nested_bytes(self):
        for case in ("bundle", "missing-hap", "extra-hap", "changed-native", "signed", "missing-pack", "malformed-pack"):
            with self.subTest(case=case), self.fixture() as fixture:
                with zipfile.ZipFile(fixture.hap) as package:
                    fixture.context.manifest["ohosHapInspection"] = app_build.inspect_ohos_hap(fixture.context, package)
                members = {"pack.info": json.dumps(fixture.pack), "entry.hap": fixture.hap.read_bytes()}
                if case == "bundle":
                    members["pack.info"] = json.dumps({"summary": {"app": {"bundleName": "com.example.foreign"}}})
                elif case == "missing-hap":
                    del members["entry.hap"]
                elif case == "extra-hap":
                    members["feature.hap"] = members["entry.hap"]
                elif case == "changed-native":
                    fixture.members["libs/arm64-v8a/libapp.so"] = self.arm64_elf()[:-1] + b"x"
                    members["entry.hap"] = self.archive_bytes(fixture.members)
                elif case == "signed":
                    members[".pages.info"] = b"signing metadata"
                elif case == "missing-pack":
                    del members["pack.info"]
                elif case == "malformed-pack":
                    members["pack.info"] = "not JSON"
                fixture.app.write_bytes(self.archive_bytes(members))
                with self.assertRaises((RuntimeError, json.JSONDecodeError)):
                    app_build.inspect_ohos_app(fixture.context, fixture.app, fixture.hap)

    def test_app_rejects_missing_empty_or_non_zip_output(self):
        with self.fixture() as fixture:
            for contents in (None, b"", b"not an APP archive"):
                with self.subTest(contents=contents):
                    path = fixture.app.parent / ("missing.app" if contents is None else "invalid.app")
                    if contents is not None:
                        path.write_bytes(contents)
                    with self.assertRaises(RuntimeError):
                        app_build.inspect_ohos_app(fixture.context, path, fixture.hap)

    def test_zip_rejects_unsafe_duplicate_and_symlink_members(self):
        for name in ("../outside", "/absolute", "C:/absolute", "a\\b", "a//b", "a/./b", "a\x00b"):
            with self.subTest(name=name):
                # ZipInfo normalizes host separators (and truncates NUL) on
                # write and read. Put the actual unsafe spelling into both
                # filename headers without changing their lengths or offsets.
                safe_name = b"x" * len(name)
                raw = self.archive_bytes({safe_name.decode("ascii"): b"bad"})
                self.assertEqual(2, raw.count(safe_name))
                raw = raw.replace(safe_name, name.encode("ascii"))
                with zipfile.ZipFile(io.BytesIO(raw)) as package:
                    self.assertEqual([name], [info.orig_filename for info in package.infolist()])
                    with self.assertRaisesRegex(RuntimeError, "Unsafe archive entry"):
                        app_build.inspect_zip_entries(package, "fixture APP")
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w") as package:
            package.writestr("pack.info", "{}")
            with self.assertWarns(UserWarning):
                package.writestr("pack.info", "{}")
        with zipfile.ZipFile(io.BytesIO(output.getvalue())) as package, self.assertRaisesRegex(RuntimeError, "Duplicate"):
            app_build.inspect_zip_entries(package, "fixture APP")
        link = zipfile.ZipInfo("entry.hap")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with zipfile.ZipFile(io.BytesIO(self.archive_bytes({link: b"outside"}))) as package, \
                self.assertRaisesRegex(RuntimeError, "Symlink"):
            app_build.inspect_zip_entries(package, "fixture APP")

    def test_copy_rejects_each_changed_inspected_package(self):
        for kind in ("hap", "app"):
            with self.subTest(kind=kind), self.fixture() as fixture:
                destination = fixture.context.work / "copy"
                destination.mkdir()
                getattr(fixture, kind).write_bytes(b"changed after inspection")
                with self.assertRaisesRegex(RuntimeError, f"{kind.upper()} changed"):
                    app_build.copy_ohos_packages(fixture.context, fixture.hap, fixture.app,
                                                destination, "QFLISQLab-1.0.0-ohos-arm64")

    def test_finalize_rejects_each_changed_or_missing_package_and_discards_success_inventory(self):
        for kind in ("hap", "app"):
            for missing in (False, True):
                with self.subTest(kind=kind, missing=missing), self.fixture() as fixture:
                    context = fixture.context
                    app_build.inspect(context)
                    target = context.output / context.manifest["ohosOutputs"]["packages"][kind]["path"]
                    if missing:
                        target.unlink()
                    else:
                        target.write_bytes(b"changed after inspection")
                    stdout = io.StringIO()
                    with redirect_stdout(stdout), self.assertRaisesRegex(RuntimeError, "Package (inventory )?changed"):
                        app_build.finalize(context, "success")
                    self.assertEqual("", stdout.getvalue())
                    self.assertFalse(context.manifest["applicationPackage"])
                    self.assertEqual([], context.manifest["packages"])
                    self.assertFalse((context.output / "packages").exists())
                    self.assertFalse((context.output / "SHA256SUMS").exists())

    def test_finalize_emits_no_receipt_when_final_checksum_verification_fails(self):
        with self.fixture() as fixture:
            context = fixture.context
            app_build.inspect(context)
            stdout = io.StringIO()
            with redirect_stdout(stdout), \
                    mock.patch.object(app_build, "verify_checksums", side_effect=RuntimeError("checksum mismatch")) as verify, \
                    self.assertRaisesRegex(RuntimeError, "checksum mismatch"):
                app_build.finalize(context, "success")
            verify.assert_called_once_with(context.output)
            self.assertEqual("", stdout.getvalue())

    @contextmanager
    def build_fixture(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work = root / "runner-work"
            toolchain = work / "ohos-tools/command-line-tools"
            hvigor = toolchain / "bin/hvigorw"
            hvigor.parent.mkdir(parents=True)
            hvigor.write_text("fixture only\n", encoding="utf-8")
            expected = root / "build/ohos/app/ohos-default-unsigned.app"
            expected.parent.mkdir(parents=True)
            context = SimpleNamespace(work=work, lock={"ohosTools": {"sha256": "a" * 64}},
                                      manifest={"ohosProfile": {"unsigned": True},
                                                "inputs": {"ohosTools": {"sha256": "a" * 64}}},
                                      flutter=mock.Mock(), save=mock.Mock())
            with mock.patch.object(app_build, "ROOT", root), \
                    mock.patch.dict(os.environ, {"HOS_SDK_HOME": str(toolchain / "sdk")}), \
                    mock.patch.object(app_build.shutil, "which", return_value=str(hvigor)), \
                    mock.patch.object(app_build.ohos_app_pack, "finish_ohos_app",
                                      return_value={"fixture": "final-pack-receipt"}) as final_pack:
                context.final_pack = final_pack
                yield context, expected, hvigor

    def test_app_build_uses_pinned_wrapper_and_records_current_unsigned_output(self):
        with self.build_fixture() as (context, expected, hvigor):
            context.flutter.side_effect = lambda *args, **kwargs: expected.write_bytes(self.archive_bytes({"pack.info": "{}"}))
            environment = {"FIXTURE": "value"}
            self.assertEqual(expected, app_build.build_ohos_app(context, environment))
            context.flutter.assert_called_once_with("build", "app", "--release", "--target", "lib/main.dart", "--no-pub", "--no-codesign",
                                                   "--target-platform", "ohos-arm64", name="ohos-assemble-app", env=environment)
            self.assertEqual("assembleApp", context.manifest["ohosAppBuild"]["task"])
            self.assertEqual(str(hvigor), context.manifest["ohosAppBuild"]["tool"])
            self.assertTrue(context.manifest["ohosAppBuild"]["unsigned"])
            context.final_pack.assert_called_once_with(
                context, environment, expected, root=app_build.ROOT,
                inspect_zip_entries=app_build.inspect_zip_entries)
            self.assertEqual({"fixture": "final-pack-receipt"},
                             context.manifest["ohosAppBuild"]["finalPack"])

    def test_app_build_rejects_missing_ambiguous_empty_or_malformed_output(self):
        for case in ("missing", "ambiguous", "wrong-path", "empty", "malformed", "symlink"):
            with self.subTest(case=case), self.build_fixture() as (context, expected, _):
                def produce(*args, **kwargs):
                    if case == "missing":
                        return
                    if case in ("ambiguous", "wrong-path"):
                        expected.with_name("other.app").write_bytes(self.archive_bytes({"pack.info": "{}"}))
                    if case == "symlink":
                        target = expected.with_suffix(".zip")
                        target.write_bytes(self.archive_bytes({"pack.info": "{}"}))
                        expected.symlink_to(target)
                        return
                    if case != "wrong-path":
                        expected.write_bytes(b"" if case == "empty" else b"not ZIP" if case == "malformed"
                                             else self.archive_bytes({"pack.info": "{}"}))
                context.flutter.side_effect = produce
                with self.assertRaises(RuntimeError):
                    app_build.build_ohos_app(context, {})
                self.assertNotIn("ohosAppBuild", context.manifest)
                context.final_pack.assert_not_called()

    def test_app_build_refuses_stale_output_or_foreign_toolchain_before_invocation(self):
        for case in ("stale", "signed-profile", "receipt", "sdk", "path"):
            with self.subTest(case=case), self.build_fixture() as (context, expected, _):
                if case == "stale":
                    expected.write_bytes(self.archive_bytes({"pack.info": "{}"}))
                elif case == "signed-profile":
                    context.manifest["ohosProfile"]["unsigned"] = False
                elif case == "receipt":
                    context.manifest["inputs"]["ohosTools"]["sha256"] = "b" * 64
                elif case == "sdk":
                    os.environ["HOS_SDK_HOME"] = str(expected.parent)
                elif case == "path":
                    app_build.shutil.which.return_value = str(expected.parent / "hvigorw")
                with self.assertRaises(RuntimeError):
                    app_build.build_ohos_app(context, {})
                context.flutter.assert_not_called()
                context.final_pack.assert_not_called()

    def test_app_build_rejects_project_local_wrapper_before_flutter_invocation(self):
        with self.build_fixture() as (context, _, _):
            local_wrapper = app_build.ROOT / "ohos/hvigorw"
            local_wrapper.parent.mkdir(parents=True)
            local_wrapper.write_text("untrusted project wrapper\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "(?i)(project.local|local.*hvigor|hvigor.*local)"):
                app_build.build_ohos_app(context, {})
            context.flutter.assert_not_called()
            context.final_pack.assert_not_called()
            self.assertNotIn("ohosAppBuild", context.manifest)

    def test_app_build_does_not_record_success_when_final_packing_fails(self):
        with self.build_fixture() as (context, expected, _):
            context.flutter.side_effect = lambda *args, **kwargs: expected.write_bytes(
                self.archive_bytes({"pack.info": "{}"}))
            context.final_pack.side_effect = RuntimeError("final packing rejected")
            with self.assertRaisesRegex(RuntimeError, "final packing rejected"):
                app_build.build_ohos_app(context, {})
            context.final_pack.assert_called_once()
            self.assertNotIn("ohosAppBuild", context.manifest)
            context.save.assert_not_called()


@unittest.skipUnless(HOSTED, "CI helper tests run on GitHub-hosted runners only")
class AndroidPackageInspectionTests(unittest.TestCase):
    @contextmanager
    def fixture(self, arch="arm64-v8a"):
        with tempfile.TemporaryDirectory() as temporary:
            parent = Path(temporary)
            root, core = parent / "qflistudio-sql", parent / "qflistudio-core"
            for directory in (root, core):
                (directory / "assets").mkdir(parents=True)
                (directory / "pubspec.yaml").write_text(
                    "flutter:\n  assets:\n    - assets/lesson.txt\n", encoding="utf-8")
                (directory / "assets/lesson.txt").write_bytes(directory.name.encode("ascii"))
            sdk = parent / "android-sdk"
            build_tools = sdk / "build-tools/36.0.0"
            build_tools.mkdir(parents=True)
            aapt, apksigner = build_tools / "aapt", build_tools / "apksigner"
            for tool in (aapt, apksigner):
                tool.write_text("fixture binary is never executed\n", encoding="utf-8")
            elf = bytearray(OhosPackageContractTests.arm64_elf())
            struct.pack_into("<H", elf, 18, 183 if arch == "arm64-v8a" else 62)
            struct.pack_into("<Q", elf, 112, 16384)
            members = {f"lib/{arch}/{name}": bytes(elf) for name in (
                "libqfli_mysqld_exec.so", "libqfli_mysql_launcher_exec.so", "libqfli_mysql_bridge.so",
                "libc++_shared.so", "libflutter.so", "libapp.so", "libqfli_sqlite.so")}
            members.update({f"assets/mysql-{arch}.json": "{}", f"assets/mysql-{arch}.zip": b"runtime fixture",
                            "assets/flutter_assets/assets/lesson.txt": b"qflistudio-sql",
                            "assets/flutter_assets/packages/qfli_studio_core/assets/lesson.txt": b"qflistudio-core"})
            apk = root / "build/app/outputs/flutter-apk/app-release.apk"
            apk.parent.mkdir(parents=True)
            apk.write_bytes(OhosPackageContractTests.archive_bytes(members))
            reports = parent / "reports"
            reports.mkdir()
            badging = "package: name='com.azurekiln.qfli.sqlab' versionCode='1' versionName='1.0.0'\nsdkVersion:'28'\n"
            context = SimpleNamespace(platform="android", arch=arch, manifest={}, reports=reports,
                                      command=mock.Mock(side_effect=[badging, "Verified using v2 scheme\n"]))
            with mock.patch.object(app_build, "ROOT", root), \
                    mock.patch.dict(os.environ, {"ANDROID_HOME": str(sdk), "ANDROID_SDK_ROOT": str(sdk)}):
                yield SimpleNamespace(context=context, apk=apk, aapt=aapt, apksigner=apksigner,
                                      members=members, badging=badging)

    def test_inspect_mobile_binds_apk_identity_signature_native_and_source_assets(self):
        for arch in ("arm64-v8a", "x86_64"):
            with self.subTest(arch=arch), self.fixture(arch) as fixture:
                context = fixture.context
                self.assertEqual(fixture.apk, app_build.inspect_mobile(context))
                self.assertEqual([
                    mock.call([fixture.aapt, "dump", "badging", fixture.apk], "apk-package-id"),
                    mock.call([fixture.apksigner, "verify", "--verbose", "--print-certs", fixture.apk], "apk-signature"),
                ], context.command.call_args_list)
                self.assertEqual("com.azurekiln.qfli.sqlab", context.manifest["androidApplicationId"])
                self.assertEqual(2, context.manifest["assetCountVerified"])
                self.assertEqual(7, len(context.manifest["nativeLibraries"]))
                self.assertTrue(all(item["path"].startswith(f"lib/{arch}/") for item in context.manifest["nativeLibraries"]))
                self.assertEqual(context.manifest["nativeLibraries"],
                                 json.loads((context.reports / "native-libraries.json").read_text(encoding="utf-8")))

    def test_inspect_mobile_rejects_missing_sdk_tools_before_commands(self):
        for name in ("aapt", "apksigner"):
            with self.subTest(tool=name), self.fixture() as fixture:
                getattr(fixture, name).unlink()
                with self.assertRaisesRegex(RuntimeError, name):
                    app_build.inspect_mobile(fixture.context)
                fixture.context.command.assert_not_called()

    def test_inspect_mobile_rejects_foreign_or_missing_id_before_signature_check(self):
        for badging in ("package: name='com.example.foreign' versionCode='1'\n",
                        "package: name='com.azurekiln.qfli.sqlab.integrationtest' versionCode='1'\n",
                        "application: label='QFLISQLab'\n"):
            with self.subTest(badging=badging), self.fixture() as fixture:
                fixture.context.command.side_effect = [badging]
                with self.assertRaises(RuntimeError):
                    app_build.inspect_mobile(fixture.context)
                fixture.context.command.assert_called_once_with(
                    [fixture.aapt, "dump", "badging", fixture.apk], "apk-package-id")
                self.assertNotIn("androidApplicationId", fixture.context.manifest)

    def test_inspect_mobile_keeps_native_asset_and_signature_failures_fatal(self):
        for case in ("native", "oracle-resource", "asset", "signature"):
            with self.subTest(case=case), self.fixture() as fixture:
                if case == "native":
                    del fixture.members["lib/arm64-v8a/libqfli_sqlite.so"]
                elif case == "oracle-resource":
                    del fixture.members["assets/mysql-arm64-v8a.zip"]
                elif case == "asset":
                    fixture.members["assets/flutter_assets/assets/lesson.txt"] = b"foreign source bytes"
                else:
                    fixture.context.command.side_effect = [fixture.badging, RuntimeError("signature verification failed")]
                fixture.apk.write_bytes(OhosPackageContractTests.archive_bytes(fixture.members))
                with self.assertRaises(RuntimeError):
                    app_build.inspect_mobile(fixture.context)
                self.assertNotIn("nativeLibraries", fixture.context.manifest)
                self.assertFalse((fixture.context.reports / "native-libraries.json").exists())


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
                   "number": 17 if event_name == "pull_request" else None,
                   "pull_request": {"number": 17,
                                    "base": {"sha": "d" * 40},
                                    "head": {"sha": fixture["entry"]["headSha"]},
                                    "merge_commit_sha": source}}
        if event_name != "pull_request":
            payload.pop("number")
            payload.pop("pull_request")
        commit = {"sha": source, "parents": [{"sha": "d" * 40},
                                                  {"sha": fixture["entry"]["headSha"]}]}
        with tempfile.TemporaryDirectory() as temporary:
            event_path = Path(temporary) / "event.json"
            event_path.write_text(json.dumps(payload), encoding="utf-8")
            env = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted",
                   "GITHUB_REPOSITORY": fixture["container"]["repository"], "GITHUB_RUN_ID": "100",
                   "GITHUB_RUN_ATTEMPT": "2", "GITHUB_SHA": source,
                   "GITHUB_EVENT_NAME": event_name, "GITHUB_EVENT_PATH": str(event_path),
                   "GITHUB_REF": "refs/pull/17/merge" if event_name == "pull_request" else "refs/heads/main"}
            with mock.patch.dict(os.environ, env, clear=False), \
                    mock.patch.object(app_build, "api", return_value=commit) as api_mock, \
                    mock.patch.object(app_build.subprocess, "check_output", return_value=source) as checkout_mock:
                fixture["api_mock"] = api_mock
                fixture["checkout_mock"] = checkout_mock
                fixture["commit"] = commit
                yield fixture, payload, event_path

    def test_successful_producer_in_failed_historical_aggregate_is_accepted(self):
        fixture = self.native_fixture()
        self.assertEqual(fixture["entry"]["headSha"], self.validate(fixture))

    def test_current_pr_accepts_missing_or_stale_advisory_merge_metadata(self):
        for metadata in (None, "d" * 40, "missing"):
            with self.subTest(merge_commit_sha=metadata), self.current_parent("pull_request") as (fixture, payload, path):
                if metadata == "missing":
                    payload["pull_request"].pop("merge_commit_sha")
                else:
                    payload["pull_request"]["merge_commit_sha"] = metadata
                path.write_text(json.dumps(payload), encoding="utf-8")
                self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))
                self.assertNotEqual(fixture["entry"]["headSha"], fixture["entry"]["sourceSha"])
                manifest = {"target": fixture["name"], "commit": fixture["entry"]["sourceSha"], "runId": "100"}
                app_build.validate_native_manifest(
                    fixture["name"], fixture["entry"], manifest, fixture["entry"]["sourceSha"])
                manifest["commit"] = fixture["entry"]["headSha"]
                with self.assertRaisesRegex(RuntimeError, "build source"):
                    app_build.validate_native_manifest(
                        fixture["name"], fixture["entry"], manifest, fixture["entry"]["sourceSha"])
                fixture["api_mock"].assert_called_once_with(
                    f"repos/{fixture['container']['repository']}/git/commits/{fixture['entry']['sourceSha']}")
                fixture["checkout_mock"].assert_called_once_with(["git", "rev-parse", "HEAD"], cwd=app_build.ROOT, text=True)

    def test_current_push_and_dispatch_do_not_fetch_commit_api(self):
        for event_name in ("push", "workflow_dispatch"):
            with self.subTest(event=event_name), self.current_parent(event_name) as (fixture, _, _):
                self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))
                fixture["api_mock"].assert_not_called()
                fixture["checkout_mock"].assert_called_once()

    def test_current_parent_accepts_queued_aggregate_after_producer_success(self):
        for event_name in ("pull_request", "push", "workflow_dispatch"):
            with self.subTest(event=event_name), self.current_parent(event_name) as (fixture, _, _):
                # A waiting sibling matrix job can make the aggregate queued
                # while this consumer and its completed producer belong to it.
                fixture["run"]["status"] = "queued"
                self.assertEqual(fixture["entry"]["sourceSha"], self.validate(fixture))
                self.assertEqual("completed", fixture["job"]["status"])
                self.assertEqual("success", fixture["job"]["conclusion"])
                fixture["checkout_mock"].assert_called_once_with(
                    ["git", "rev-parse", "HEAD"], cwd=app_build.ROOT, text=True)
                if event_name == "pull_request":
                    fixture["api_mock"].assert_called_once_with(
                        f"repos/{fixture['container']['repository']}/git/commits/{fixture['entry']['sourceSha']}")
                else:
                    fixture["api_mock"].assert_not_called()

    def test_queued_parent_retains_source_attempt_and_producer_requirements(self):
        cases = (("entry", "sourceSha", "e" * 40), ("entry", "runAttempt", 1),
                 ("run", "run_attempt", 1), ("job", "run_attempt", 1),
                 ("job", "status", "queued"), ("job", "status", "in_progress"),
                 ("job", "conclusion", "failure"), ("job", "conclusion", "cancelled"),
                 ("job", "name", "Other parent / Android native (arm64-v8a)"),
                 ("metadata", "created_at", "2026-11-27T00:59:59Z"),
                 ("metadata", "created_at", "2026-11-27T01:10:01Z"))
        for section, key, value in cases:
            with self.subTest(section=section, key=key, value=value), \
                    self.current_parent("pull_request") as (fixture, _, _):
                fixture["run"]["status"] = "queued"
                fixture[section][key] = value
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_parent_rejects_unrecognized_aggregate_status(self):
        for status in (None, "", "unknown", "cancelled"):
            with self.subTest(status=status), self.current_parent() as (fixture, _, _):
                fixture["run"]["status"] = status
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_pr_rejects_wrong_event_identity_or_commit_provenance(self):
        cases = ("repository", "event", "pull_request", "head_object", "base_object",
                 "head_sha", "base_sha", "number_bool", "number_zero", "number_string",
                 "missing_number", "pull_request_number", "missing_pull_request_number",
                 "boolean_pull_request_number", "string_pull_request_number",
                 "head_sha_mismatch", "base_sha_mismatch", "ref", "missing_ref", "commit_sha", "commit_none", "commit_list",
                 "parents_none", "parents_short", "parents_extra", "parent_order",
                 "parent_non_dict", "parent_sha", "api_error")
        for field in cases:
            with self.subTest(field=field), self.current_parent("pull_request") as (fixture, payload, path):
                if field == "repository":
                    payload["repository"] = None
                elif field == "event":
                    payload = []
                elif field == "pull_request":
                    payload["pull_request"] = None
                elif field == "head_object":
                    payload["pull_request"]["head"] = None
                elif field == "base_object":
                    payload["pull_request"]["base"] = []
                elif field == "head_sha":
                    payload["pull_request"]["head"]["sha"] = "A" * 40
                elif field == "base_sha":
                    payload["pull_request"]["base"]["sha"] = 123
                elif field == "number_bool":
                    payload["number"] = True
                elif field == "number_zero":
                    payload["number"] = 0
                elif field == "number_string":
                    payload["number"] = "17"
                elif field == "missing_number":
                    payload.pop("number")
                elif field == "pull_request_number":
                    payload["pull_request"]["number"] = 18
                elif field == "missing_pull_request_number":
                    payload["pull_request"].pop("number")
                elif field == "boolean_pull_request_number":
                    payload["pull_request"]["number"] = True
                elif field == "string_pull_request_number":
                    payload["pull_request"]["number"] = "17"
                elif field == "head_sha_mismatch":
                    payload["pull_request"]["head"]["sha"] = "e" * 40
                elif field == "base_sha_mismatch":
                    payload["pull_request"]["base"]["sha"] = "e" * 40
                elif field == "ref":
                    with mock.patch.dict(os.environ, {"GITHUB_REF": "refs/pull/18/merge"}, clear=False):
                        path.write_text(json.dumps(payload), encoding="utf-8")
                        with self.assertRaises(RuntimeError):
                            self.validate(fixture)
                    continue
                elif field == "missing_ref":
                    with mock.patch.dict(os.environ):
                        os.environ.pop("GITHUB_REF", None)
                        path.write_text(json.dumps(payload), encoding="utf-8")
                        with self.assertRaises(RuntimeError):
                            self.validate(fixture)
                    continue
                elif field == "commit_sha":
                    fixture["commit"]["sha"] = "e" * 40
                elif field == "commit_none":
                    fixture["api_mock"].return_value = None
                elif field == "commit_list":
                    fixture["api_mock"].return_value = []
                elif field == "parents_none":
                    fixture["commit"]["parents"] = None
                elif field == "parents_short":
                    fixture["commit"]["parents"] = [{"sha": "d" * 40}]
                elif field == "parents_extra":
                    fixture["commit"]["parents"].append({"sha": "e" * 40})
                elif field == "parent_order":
                    fixture["commit"]["parents"].reverse()
                elif field == "parent_non_dict":
                    fixture["commit"]["parents"][0] = "d" * 40
                elif field == "parent_sha":
                    fixture["commit"]["parents"][1]["sha"] = None
                else:
                    fixture["api_mock"].side_effect = OSError("commit API unavailable")
                    payload["pull_request"]["merge_commit_sha"] = fixture["entry"]["sourceSha"]
                    path.write_text(json.dumps(payload), encoding="utf-8")
                    with self.assertRaisesRegex(OSError, "commit API unavailable"):
                        self.validate(fixture)
                    continue
                path.write_text(json.dumps(payload), encoding="utf-8")
                with self.assertRaises(RuntimeError):
                    self.validate(fixture)

    def test_current_parent_rejects_checkout_mismatch(self):
        for event_name in ("pull_request", "push", "workflow_dispatch"):
            with self.subTest(event=event_name), self.current_parent(event_name) as (fixture, _, _):
                fixture["checkout_mock"].return_value = "e" * 40
                with self.assertRaisesRegex(RuntimeError, "checkout"):
                    self.validate(fixture)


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

    def test_current_pr_rejects_wrong_payload_repository_head_or_base(self):
        for field in ("repository", "head", "base"):
            with self.subTest(field=field), self.current_parent("pull_request") as (fixture, payload, path):
                if field == "repository":
                    payload["repository"]["full_name"] = "foreign/repository"
                elif field == "head":
                    payload["pull_request"]["head"]["sha"] = "e" * 40
                else:
                    payload["pull_request"]["base"]["sha"] = "e" * 40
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
            with mock.patch.object(app_build, "api", side_effect=[
                    fixture["metadata"], fixture["run"], fixture["job"], fixture["commit"]]) as api_mock, \
                    mock.patch.object(app_build, "download", return_value=root / "mock.zip"), \
                    mock.patch.object(app_build, "extract_archive", side_effect=[outer, package]), \
                    mock.patch.object(app_build, "verify_checksums") as checksums:
                self.assertEqual(package, app_build.fetch_native(context, fixture["name"]))
                self.assertEqual(2, checksums.call_count)
                context.receipt.assert_called_once()
                source = fixture["entry"]["sourceSha"]
                api_mock.assert_has_calls([
                    mock.call(f"repos/{fixture['container']['repository']}/actions/artifacts/200"),
                    mock.call(f"repos/{fixture['container']['repository']}/actions/runs/100"),
                    mock.call(f"repos/{fixture['container']['repository']}/actions/jobs/300"),
                    mock.call(f"repos/{fixture['container']['repository']}/git/commits/{source}")])
                self.assertEqual(4, api_mock.call_count)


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
