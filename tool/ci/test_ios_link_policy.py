"""Hosted-only contracts for the iOS Runner's static FFI export retention.

The macOS regression cross-compiles symbol stubs for a physical iOS device.
It inspects the linked image and two stripped copies without executing them.
"""
from __future__ import annotations

import os
from pathlib import Path
import platform
import re
import shutil
import tempfile
from types import SimpleNamespace
import unittest

import app_build


HOSTED = os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
DARWIN_HOSTED = HOSTED and platform.system() == "Darwin"


@unittest.skipUnless(HOSTED, "iOS link contracts run on GitHub-hosted runners only")
class IosLinkPolicyTests(unittest.TestCase):
    def pbx_objects(self, project, section):
        start = f"/* Begin {section} section */"
        end = f"/* End {section} section */"
        self.assertEqual(1, project.count(start))
        self.assertEqual(1, project.count(end))
        body = project.split(start, 1)[1].split(end, 1)[0]
        # Match only whole objects at their own indentation level. Nested
        # buildSettings dictionaries remain part of the owning configuration.
        entries = re.findall(
            r"(?ms)^([ \t]+)([0-9A-F]{24}) /\* [^\n]* \*/ = \{\n(.*?)^\1\};", body)
        self.assertTrue(entries, f"No {section} objects found")
        objects = {identifier: contents for _, identifier, contents in entries}
        self.assertEqual(len(entries), len(objects), f"Duplicate {section} IDs")
        return objects

    def test_runner_configurations_preserve_global_ffi_symbols_during_stripping(self):
        project = (app_build.ROOT / "ios/Runner.xcodeproj/project.pbxproj").read_text(encoding="utf-8")
        targets = self.pbx_objects(project, "PBXNativeTarget")
        runners = [body for body in targets.values() if re.search(r"(?m)^\s*name = Runner;$", body)]
        self.assertEqual(1, len(runners), "Expected one Runner application target")
        self.assertIn('productType = "com.apple.product-type.application";', runners[0])
        references = re.findall(r"\bbuildConfigurationList = ([0-9A-F]{24})\b", runners[0])
        self.assertEqual(1, len(references))
        lists = self.pbx_objects(project, "XCConfigurationList")
        self.assertIn(references[0], lists)
        selected = re.search(r"\bbuildConfigurations = \((.*?)\);", lists[references[0]], re.S)
        self.assertIsNotNone(selected)
        identifiers = re.findall(r"\b[0-9A-F]{24}\b", selected.group(1))
        self.assertEqual(3, len(identifiers))
        self.assertEqual(3, len(set(identifiers)))
        configurations = self.pbx_objects(project, "XCBuildConfiguration")
        names = []
        for identifier in identifiers:
            self.assertIn(identifier, configurations)
            body = configurations[identifier]
            name = re.search(r"(?m)^\s*name = (Debug|Release|Profile);$", body)
            self.assertIsNotNone(name, f"Unknown Runner configuration: {identifier}")
            names.append(name.group(1))
            with self.subTest(configuration=name.group(1)):
                settings = re.search(r"(?ms)^([ \t]+)buildSettings = \{\n(.*?)^\1\};", body)
                self.assertIsNotNone(settings)
                values = re.findall(r'(?m)^\s*STRIP_STYLE = "?([^";\s]+)"?;$', settings.group(2))
                self.assertEqual(["non-global"], values,
                                 "Runner must retain global symbols for DynamicLibrary.process()")
        self.assertEqual({"Debug", "Release", "Profile"}, set(names))

    @unittest.skipUnless(DARWIN_HOSTED, "iOS strip regression requires a GitHub-hosted macOS runner")
    def test_ios_device_exports_survive_non_global_but_not_all_symbol_stripping(self):
        runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve()
        self.assertTrue(runner_temp.is_dir())
        self.assertFalse(runner_temp.is_relative_to(app_build.ROOT.resolve()),
                         "The iOS fixture must stay outside the source checkout")
        with tempfile.TemporaryDirectory(prefix="qfli-ios-strip-", dir=runner_temp) as temporary:
            root = Path(temporary)
            reports = root / "reports"

            def command(parts, name):
                return app_build.run(parts, reports / (name + ".log"), cwd=root, timeout=60)

            def inspect(image, phase):
                context = SimpleNamespace(command=lambda parts, name: command(parts, phase + "-" + name))
                app_build.inspect_ios_sqlite_exports(context, image)

            podspec = (app_build.ROOT / "native/apple/podspec.rb").read_text(encoding="utf-8")
            symbols = re.findall(r"\bsymbols\s*=\s*%w\[([^\]]+)\]", podspec)
            self.assertEqual(1, len(symbols))
            retained = symbols[0].split()
            self.assertEqual(len(retained), len(set(retained)))
            self.assertEqual(set(app_build.IOS_SQLITE_REQUIRED_EXPORTS), {"_" + name for name in retained})
            self.assertIn("'OTHER_LDFLAGS' => '$(inherited) ' + symbols.map { |symbol| \"-Wl,-u,_#{symbol}\" }.join(' ')",
                          podspec)
            source, main = root / "sqlite_exports.c", root / "runner.c"
            object_file, archive = root / "sqlite_exports.o", root / "libqfli_sqlite_native.a"
            linked = root / "Runner-linked"
            # Symbol-format stubs model the static archive, not a SQLite runtime.
            source.write_text("\n".join(
                f'__attribute__((visibility("default"))) int {symbol}(void) {{ return {index}; }}'
                for index, symbol in enumerate(retained, start=1)) + "\n", encoding="utf-8")
            main.write_text("int main(void) { return 0; }\n", encoding="utf-8")
            sdk = command(["xcrun", "--sdk", "iphoneos", "--show-sdk-path"], "iphoneos-sdk").strip()
            self.assertTrue(Path(sdk).is_dir(), "xcrun must resolve the physical-device iOS SDK")
            compiler = ["xcrun", "--sdk", "iphoneos", "clang", "-target", "arm64-apple-ios13.0",
                        "-isysroot", sdk, "-std=gnu99"]
            command([*compiler, "-c", source, "-o", object_file], "compile")
            command(["xcrun", "--sdk", "iphoneos", "libtool", "-static", "-o", archive, object_file],
                    "static-archive")
            link_flags = [f"-Wl,-u,_{symbol}" for symbol in retained]
            command([*compiler, "-Wl,-dead_strip", *link_flags, main, archive, "-o", linked], "link")
            command(["xcrun", "lipo", linked, "-verify_arch", "arm64"], "architecture")
            build = command(["xcrun", "vtool", "-show-build", linked], "platform")
            self.assertEqual(["IOS"], re.findall(r"(?m)^\s*platform\s+(\S+)\s*$", build),
                             "The smoke image must target iOS devices, not macOS or the simulator")
            inspect(linked, "before-strip")

            non_global, all_symbols = root / "Runner-non-global", root / "Runner-all-symbols"
            shutil.copyfile(linked, non_global)
            shutil.copyfile(linked, all_symbols)
            # Xcode's non-global style maps to -x. Default strip also prunes
            # executable dyld exports; the separate -N parser smoke cannot
            # establish that archive-time FFI exports survive this policy.
            command(["xcrun", "strip", "-x", non_global], "strip-non-global")
            inspect(non_global, "after-non-global")
            command(["xcrun", "strip", all_symbols], "strip-all-symbols")
            missing = re.escape(app_build.IOS_SQLITE_REQUIRED_EXPORTS[0])
            with self.assertRaisesRegex(RuntimeError,
                                        rf"^iOS application has no linked SQLite bridge export: {missing}$"):
                inspect(all_symbols, "after-all-symbols")


if __name__ == "__main__":
    unittest.main()
