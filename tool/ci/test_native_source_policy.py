"""Native source distribution policy regressions; execute on GitHub only."""
from __future__ import annotations

import os
from pathlib import Path
import sys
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


if __name__ == "__main__":
    unittest.main()
