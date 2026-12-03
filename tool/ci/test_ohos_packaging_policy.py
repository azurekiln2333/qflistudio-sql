"""Hosted-only contracts for the consumer's arm64 OHOS package policy.

The locked tools release is 26.0.0.821; its hosted hvigorw reports 6.26.4.
Read-only source review of the matching @ohos/hvigor-ohos-plugin 6.26.4:
- src/tasks/common-properties/process-libs-common-properties.js globs with
  cwd set to each libs directory, producing ABI-relative library paths.
- src/tasks/process-libs.js passes nativeLib.filter to the worker for local
  libraries and all HAR libraries, not only externalNativeOptions outputs.
- src/tasks/worker/process-libs.js applies excludes with
  minimatch(library.relativePath, pattern), before copying retained libraries.
- src/const/cpu-abi-filters.js lists arm64-v8a, armeabi-v7a and x86_64.
The read worker source's SHA-256 is
6212bd3e7c97ffedaa2d56768577d252512efbadd3fd91e2d8d18f2be02934d2.
Its installed release/version matches job 144120521743 in run 47052739569;
this is grammar evidence, not a byte comparison with that runner's SDK.

These source contracts do not execute Hvigor or prove a real HAP/APP output.
The exact pinned hosted package job must still pass the production inspector.
"""
from __future__ import annotations

from contextlib import redirect_stdout
import fnmatch
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import unittest
from unittest import mock
import zipfile

import app_build
import test_app_build as app_fixtures


HOSTED = os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
ROOT = Path(__file__).resolve().parents[2]
GIT_MEMBER = "libs/arm64-v8a/libqfli_git.so"


@unittest.skipUnless(HOSTED, "OHOS packaging policy tests run on GitHub-hosted runners only")
class OhosPackagingPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Keep the tracked JSON5 profile in the JSON subset: the hosted contract
        # suite needs no additional parser dependency or installation step.
        cls.entry = json.loads((ROOT / "ohos/entry/build-profile.json5").read_text(encoding="utf-8"))

    @staticmethod
    def archive_bytes(members, *, date_time=(2020, 1, 1, 0, 0, 0)):
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w") as package:
            for name, contents in members.items():
                package.writestr(zipfile.ZipInfo(name, date_time), contents)
        return output.getvalue()

    def mismatch_report(self, fixture, nested_hap):
        fixture.app.write_bytes(self.archive_bytes({
            "pack.info": json.dumps(fixture.pack), "entry.hap": nested_hap,
        }))
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaisesRegex(
                RuntimeError, "OHOS APP entry HAP differs from the standalone unsigned HAP"):
            app_build.inspect_ohos_app(fixture.context, fixture.app, fixture.hap)
        line, = output.getvalue().splitlines()
        self.assertTrue(line.startswith(app_build.OHOS_HAP_DIAGNOSTIC_PREFIX))
        self.assertLessEqual(len((line + "\n").encode("utf-8")),
                             app_build.OHOS_HAP_DIAGNOSTIC_MAX_BYTES)
        self.assertNotIn("QFLI_PACKAGE_RECEIPT", line)
        return json.loads(line[len(app_build.OHOS_HAP_DIAGNOSTIC_PREFIX):]), output.getvalue()

    def test_consumer_compiles_arm64_and_filters_other_prebuilt_abis(self):
        options = self.entry["buildOption"]
        self.assertEqual(["arm64-v8a"], options["externalNativeOptions"]["abiFilters"])
        # These are relative to a dependency's libs/, not archive paths with
        # a libs/ prefix. An explicit filter also covers prebuilt HAR inputs.
        self.assertEqual({"excludes": ["armeabi-v7a/**", "x86_64/**"]}, options["nativeLib"]["filter"])
        excludes = options["nativeLib"]["filter"]["excludes"]
        # These simple ABI-prefix patterns share fnmatch/minimatch semantics.
        # This checks the declaration, not execution of Hvigor's processor.
        self.assertFalse(any(fnmatch.fnmatchcase("arm64-v8a/libqfli_git.so", pattern)
                             for pattern in excludes))
        for abi in ("armeabi-v7a", "x86_64"):
            with self.subTest(abi=abi):
                self.assertTrue(any(fnmatch.fnmatchcase(f"{abi}/libqfli_git.so", pattern)
                                    for pattern in excludes))
        self.assertEqual("arm64-v8a", app_build.OHOS_ABI)
        self.assertEqual(["arm64"], [row["arch"] for row in app_build.plan("ohos")["include"]])

    def test_unsigned_sanitizer_preserves_the_consumer_packaging_filter(self):
        profile = json.loads((ROOT / "ohos/build-profile.json5").read_text(encoding="utf-8"))
        original = json.loads(json.dumps(self.entry))
        sanitized_profile, sanitized_entry = app_build.sanitize_ohos_profiles(profile, self.entry)
        self.assertEqual(original, self.entry)
        self.assertEqual(original, sanitized_entry)
        self.assertEqual([], sanitized_profile["app"]["signingConfigs"])

    def test_standalone_and_embedded_hap_keep_the_arm64_git_library(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            git_bytes = fixtures.arm64_elf()
            fixture.members[GIT_MEMBER] = git_bytes
            fixture.hap.write_bytes(fixtures.archive_bytes(fixture.members))
            with zipfile.ZipFile(fixture.hap) as package:
                report = app_build.inspect_ohos_hap(fixture.context, package)
            self.assertEqual({"arm64-v8a"}, {name.split("/")[1] for name in report["nativeLibraries"]})
            self.assertEqual(183, report["nativeLibraries"][GIT_MEMBER]["machine"])
            self.assertEqual(hashlib.sha256(git_bytes).hexdigest(), report["nativeLibraries"][GIT_MEMBER]["sha256"])
            fixture.context.manifest["ohosHapInspection"] = report
            fixture.app.write_bytes(fixtures.archive_bytes({
                "pack.info": json.dumps(fixture.pack), "entry.hap": fixture.hap.read_bytes(),
            }))
            embedded = app_build.inspect_ohos_app(fixture.context, fixture.app, fixture.hap)
            self.assertEqual(report, embedded["nestedHapInspection"])
            self.assertEqual(app_build.digest(fixture.hap), embedded["nestedHapSha256"])

    def test_nested_hap_payload_mismatch_emits_hash_only_diagnostic_and_rejects(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            nested_members = dict(fixture.members)
            private_payload = b"PRIVATE-PAYLOAD-SENTINEL"
            member_name = "resources/rawfile/mysql/runtime.json"
            nested_members[member_name] = private_payload
            nested_hap = self.archive_bytes(nested_members)
            report, output = self.mismatch_report(fixture, nested_hap)
            self.assertEqual("member-content-difference", report["classification"])
            self.assertEqual("rejected-exact-byte-mismatch", report["acceptance"])
            self.assertFalse(report["memberPayloadsEqual"])
            self.assertEqual(fixture.hap.stat().st_size, report["standalone"]["size"])
            self.assertEqual(app_build.digest(fixture.hap), report["standalone"]["sha256"])
            self.assertEqual(len(nested_hap), report["embedded"]["size"])
            self.assertEqual(hashlib.sha256(nested_hap).hexdigest(), report["embedded"]["sha256"])
            changed = next(item for item in report["memberComparisons"] if item["name"] == member_name)
            self.assertEqual("payload-or-type-changed", changed["change"])
            self.assertEqual(hashlib.sha256(private_payload).hexdigest(), changed["embedded"]["memberSha256"])
            self.assertNotEqual(changed["standalone"]["memberSha256"], changed["embedded"]["memberSha256"])
            self.assertIn("crc32", changed["standalone"])
            self.assertIn("compressedSize", changed["standalone"])
            self.assertIn("uncompressedSize", changed["standalone"])
            self.assertNotIn(private_payload.decode(), output)

    def test_hap_mismatch_blocks_inspection_finalization_and_success_receipt(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            nested = dict(fixture.members)
            nested["resources/rawfile/mysql/runtime.json"] = b'{"changed":true}'
            fixture.app.write_bytes(self.archive_bytes({
                "pack.info": json.dumps(fixture.pack), "entry.hap": self.archive_bytes(nested),
            }))
            context = fixture.context
            context.manifest["ohosOutputs"]["app"]["sha256"] = app_build.digest(fixture.app)
            output = io.StringIO()
            with redirect_stdout(output):
                with self.assertRaisesRegex(
                        RuntimeError, "OHOS APP entry HAP differs from the standalone unsigned HAP"):
                    app_build.inspect(context)
                self.assertFalse(context.manifest.get("inspectionComplete", False))
                with self.assertRaisesRegex(RuntimeError, "Application package is incomplete"):
                    app_build.finalize(context, "success")
            self.assertIn(app_build.OHOS_HAP_DIAGNOSTIC_PREFIX, output.getvalue())
            self.assertNotIn("QFLI_PACKAGE_RECEIPT ", output.getvalue())
            self.assertFalse(context.manifest["applicationPackage"])
            self.assertEqual([], context.manifest["packages"])
            self.assertFalse((context.output / "packages").exists())
            self.assertFalse((context.output / "SHA256SUMS").exists())

    def test_nested_hap_metadata_difference_still_rejects_exact_bytes(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            fixture.hap.write_bytes(self.archive_bytes(fixture.members))
            nested_hap = self.archive_bytes(fixture.members, date_time=(2022, 2, 2, 2, 2, 2))
            report, _ = self.mismatch_report(fixture, nested_hap)
            self.assertEqual("metadata-only-difference", report["classification"])
            self.assertEqual("rejected-exact-byte-mismatch", report["acceptance"])
            self.assertTrue(report["memberPayloadsEqual"])
            self.assertEqual(0, report["changedPayloadCount"])
            self.assertGreater(report["metadataOnlyMemberCount"], 0)
            self.assertTrue(any(item["standalone"]["dateTime"] != item["embedded"]["dateTime"]
                                for item in report["memberComparisons"]))

    def test_nested_hap_added_and_removed_members_are_identified(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            nested = dict(fixture.members)
            removed_name = "resources/rawfile/mysql/runtime.json"
            del nested[removed_name]
            nested["added.txt"] = b"not printed"
            report, output = self.mismatch_report(fixture, self.archive_bytes(nested))
            self.assertEqual(["added.txt"], [item["name"] for item in report["addedMembers"]])
            self.assertEqual([removed_name], [item["name"] for item in report["removedMembers"]])
            self.assertEqual(1, report["addedMemberCount"])
            self.assertEqual(1, report["removedMemberCount"])
            self.assertIn("memberSha256", report["addedMembers"][0])
            self.assertIn("memberSha256", report["removedMembers"][0])
            self.assertNotIn("not printed", output)

    def test_unsafe_hap_archives_fail_before_diagnostic_snapshot(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        for archive_side in ("embedded", "standalone"):
            for violation in ("duplicate", "unsafe"):
                with self.subTest(side=archive_side, violation=violation), fixtures.fixture() as fixture:
                    malformed = io.BytesIO()
                    with zipfile.ZipFile(malformed, "w") as package:
                        for name, contents in fixture.members.items():
                            package.writestr(name, contents)
                        if violation == "duplicate":
                            with self.assertWarns(UserWarning):
                                package.writestr("module.json", fixture.members["module.json"])
                        else:
                            package.writestr("../outside", b"never read as diagnostic")
                    nested = malformed.getvalue() if archive_side == "embedded" else fixture.hap.read_bytes()
                    if archive_side == "standalone":
                        fixture.hap.write_bytes(malformed.getvalue())
                    fixture.app.write_bytes(self.archive_bytes({
                        "pack.info": json.dumps(fixture.pack), "entry.hap": nested,
                    }))
                    output = io.StringIO()
                    with redirect_stdout(output), mock.patch.object(
                            app_build, "_ohos_hap_archive_snapshot") as snapshot, self.assertRaisesRegex(
                                RuntimeError, "Duplicate entries|Unsafe archive entry"):
                        app_build.inspect_ohos_app(fixture.context, fixture.app, fixture.hap)
                    snapshot.assert_not_called()
                    self.assertEqual("", output.getvalue())

    def test_diagnostic_failure_keeps_original_hap_mismatch(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        for failed_helper in ("_ohos_hap_archive_snapshot", "_emit_ohos_hap_mismatch_diagnostic"):
            with self.subTest(helper=failed_helper), fixtures.fixture() as fixture:
                nested = self.archive_bytes(fixture.members)
                with mock.patch.object(app_build, failed_helper,
                                       side_effect=ValueError("secret=do-not-log")):
                    report, output = self.mismatch_report(fixture, nested)
                self.assertEqual("snapshot-or-render-failed", report["diagnosticUnavailable"])
                self.assertNotIn("do-not-log", output)
                self.assertNotIn("ValueError", output)

    def test_diagnostic_output_failure_keeps_original_hap_mismatch(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            fixture.app.write_bytes(self.archive_bytes({
                "pack.info": json.dumps(fixture.pack), "entry.hap": self.archive_bytes(fixture.members),
            }))
            with mock.patch("builtins.print", side_effect=OSError("secret=do-not-log")), \
                    self.assertRaisesRegex(
                        RuntimeError, "OHOS APP entry HAP differs from the standalone unsigned HAP"):
                app_build.inspect_ohos_app(fixture.context, fixture.app, fixture.hap)

    def test_diagnostic_output_cap_handles_mixed_large_member_lists(self):
        # A singleton comparison plus oversized additions/removals used to keep
        # the truncation loop on that singleton forever. Require valid bounded JSON.
        member = {"name": "m", "type": "file", "memberSha256": "a" * 64}
        report = {
            "schema": 1, "classification": "member-content-difference",
            "acceptance": "rejected-exact-byte-mismatch", "memberPayloadsEqual": False,
            "standalone": {"size": 1, "sha256": "a" * 64},
            "embedded": {"size": 2, "sha256": "b" * 64},
            "addedMemberCount": 500, "removedMemberCount": 500,
            "addedMembers": [{**member, "name": "added/" + "a" * 1000} for _ in range(500)],
            "removedMembers": [{**member, "name": "removed/" + "r" * 1000} for _ in range(500)],
            "changedPayloadCount": 0, "metadataOnlyMemberCount": 1,
            "totalComparedMembers": 1,
            "memberComparisons": [{"change": "metadata-only", "standalone": member, "embedded": member}],
        }
        output = io.StringIO()
        with redirect_stdout(output):
            app_build._emit_ohos_hap_mismatch_diagnostic(report)
        line, = output.getvalue().splitlines()
        self.assertLessEqual(len((line + "\n").encode("utf-8")),
                             app_build.OHOS_HAP_DIAGNOSTIC_MAX_BYTES)
        bounded = json.loads(line[len(app_build.OHOS_HAP_DIAGNOSTIC_PREFIX):])
        self.assertEqual(1, bounded["omittedMemberComparisons"])
        self.assertGreater(bounded["omittedAddedMembers"], 0)
        self.assertGreater(bounded["omittedRemovedMembers"], 0)
        self.assertEqual(500, bounded["addedMemberCount"])
        self.assertEqual(500, bounded["removedMemberCount"])

    def test_diagnostic_output_fallback_is_bounded_valid_json(self):
        report = {
            "schema": 1, "classification": "archive-only-byte-difference",
            "memberPayloadsEqual": True,
            "standalone": {"size": 1, "sha256": "a" * 64},
            "embedded": {"size": 2, "sha256": "b" * 64},
            "addedMembers": [], "removedMembers": [], "memberComparisons": [],
            "addedMemberCount": 0, "removedMemberCount": 0, "changedPayloadCount": 0,
            "metadataOnlyMemberCount": 0, "totalComparedMembers": 0,
            "archiveMetadataChanges": "x" * app_build.OHOS_HAP_DIAGNOSTIC_MAX_BYTES,
        }
        output = io.StringIO()
        with redirect_stdout(output):
            app_build._emit_ohos_hap_mismatch_diagnostic(report)
        line, = output.getvalue().splitlines()
        self.assertLessEqual(len((line + "\n").encode("utf-8")),
                             app_build.OHOS_HAP_DIAGNOSTIC_MAX_BYTES)
        fallback = json.loads(line[len(app_build.OHOS_HAP_DIAGNOSTIC_PREFIX):])
        self.assertTrue(fallback["diagnosticTruncated"])
        self.assertEqual("rejected-exact-byte-mismatch", fallback["acceptance"])

    def test_member_diagnostic_names_redact_credentials_and_do_not_merge_collisions(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            prefix = "resources/" + "long" * 60
            first, second = prefix + "/one", prefix + "/two"
            nested = dict(fixture.members)
            nested[first], nested[second] = b"one payload", b"two payload"
            nested["assets/token=private-name-value"] = b"private member payload"
            with mock.patch.dict(os.environ, {"GITHUB_TOKEN": "private-name-value"}):
                report, output = self.mismatch_report(fixture, self.archive_bytes(nested))
            additions = {item["nameSha256"]: item for item in report["addedMembers"]}
            first_hash = hashlib.sha256(first.encode("utf-8")).hexdigest()
            second_hash = hashlib.sha256(second.encode("utf-8")).hexdigest()
            self.assertIn(first_hash, additions)
            self.assertIn(second_hash, additions)
            self.assertEqual(additions[first_hash]["name"], additions[second_hash]["name"])
            self.assertNotIn("private-name-value", output)
            self.assertNotIn("private member payload", output)

    def test_hap_requires_the_retained_arm64_git_library(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            fixture.members.pop(GIT_MEMBER, None)
            with zipfile.ZipFile(io.BytesIO(fixtures.archive_bytes(fixture.members))) as package:
                with self.assertRaisesRegex(RuntimeError, r"Required OHOS native library absent: libs/arm64-v8a/libqfli_git\.so"):
                    app_build.inspect_ohos_hap(fixture.context, package)

    def test_hap_rejects_the_observed_unfiltered_x86_git_library(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        with fixtures.fixture() as fixture:
            fixture.members[GIT_MEMBER] = fixtures.arm64_elf()
            wrong = bytearray(fixtures.arm64_elf())
            struct.pack_into("<H", wrong, 18, 62)
            fixture.members["libs/x86_64/libqfli_git.so"] = bytes(wrong)
            with zipfile.ZipFile(io.BytesIO(fixtures.archive_bytes(fixture.members))) as package:
                with self.assertRaises(RuntimeError) as raised:
                    app_build.inspect_ohos_hap(fixture.context, package)
            self.assertEqual(
                "Wrong ELF machine/type for arm64 in 'libs/x86_64/libqfli_git.so': "
                "expected type ET_EXEC(2) or ET_DYN(3), machine EM_AARCH64(183); "
                "actual type ET_DYN(3), machine EM_X86_64(62)",
                str(raised.exception))

    def test_hap_rejects_foreign_abi_directories_even_with_arm64_elf_bytes(self):
        fixtures = app_fixtures.OhosPackageContractTests()
        for abi in ("armeabi-v7a", "x86_64"):
            with self.subTest(abi=abi), fixtures.fixture() as fixture:
                fixture.members[GIT_MEMBER] = fixtures.arm64_elf()
                fixture.members[f"libs/{abi}/libqfli_git.so"] = fixtures.arm64_elf()
                with zipfile.ZipFile(io.BytesIO(fixtures.archive_bytes(fixture.members))) as package:
                    with self.assertRaisesRegex(RuntimeError, "OHOS HAP native ABI set differs from arm64-v8a"):
                        app_build.inspect_ohos_hap(fixture.context, package)
