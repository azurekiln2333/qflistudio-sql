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

import fnmatch
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import unittest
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
