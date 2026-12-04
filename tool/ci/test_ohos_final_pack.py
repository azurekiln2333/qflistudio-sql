"""Hosted contracts for preserving a standalone HAP during official APP packing.

Only the external packer command is replaced. The fixtures exercise real ZIP
metadata, frozen files, production inspections, final hashes and receipts.
"""
from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
import copy
import io
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest import mock
import zipfile

import app_build
import ohos_app_pack
import test_app_build as app_fixtures


HOSTED = os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"


def metadata_fixture():
    source_app = {"app": {"bundleName": "com.azurekiln.qfli.sql", "versionCode": 1000000,
                          "versionName": "1.0.0"}}
    source_module = {"module": {"name": "entry", "type": "entry", "mainElement": "EntryAbility",
                                "deviceTypes": ["phone", "2in1", "tablet"],
                                "deliveryWithInstall": True, "installationFree": False}}
    product = {"name": "default", "compatibleSdkVersion": "5.1.0(18)",
               "targetSdkVersion": "6.1.1(24)", "runtimeOS": "HarmonyOS"}
    # Synthetic opaque encodings deliberately differ from pack.info's levels.
    # The preservation contract does not define an SDK API conversion.
    compiled = {"app": {**source_app["app"], "versionCode": 1, "bundleType": "app", "debug": False,
                        "buildMode": "release", "minAPIVersion": 12345678, "targetAPIVersion": 87654321,
                        "apiReleaseType": "opaque-fixture-release"}, "module": copy.deepcopy(source_module["module"])}
    compiled["module"]["requestPermissions"] = [
        {"name": "ohos.permission.INTERNET"}, {"name": "ohos.permission.READ_PASTEBOARD"}]
    pack = {
        "summary": {
            "app": {"bundleName": "com.azurekiln.qfli.sql", "bundleType": "app",
                    "version": {"code": 1, "name": "1.0.0"}},
            "modules": [{"mainAbility": "EntryAbility", "deviceType": ["phone", "2in1", "tablet"],
                         "distro": {"moduleName": "entry", "moduleType": "entry",
                                    "deliveryWithInstall": True, "installationFree": False},
                         "apiVersion": {"compatible": 18, "target": 24, "releaseType": "Release"}}],
        },
        "packages": [{"name": "entry-default", "moduleType": "entry", "deliveryWithInstall": True,
                      "deviceType": ["phone", "2in1", "tablet"]}],
    }
    return SimpleNamespace(source_app=source_app, source_module=source_module, product=product,
                           compiled=compiled, hap_info=copy.deepcopy(pack), root_info=copy.deepcopy(pack))


def validate(metadata):
    ohos_app_pack.validate_metadata(
        metadata.source_app, metadata.source_module, metadata.product, metadata.compiled,
        metadata.hap_info, metadata.root_info, hap_name="entry-default.hap",
        effective_version={"code": 1, "name": "1.0.0"})


@unittest.skipUnless(HOSTED, "OHOS final-pack tests run on GitHub-hosted runners only")
class OhosFinalPackTests(unittest.TestCase):
    @contextmanager
    def fixture(self, *, companions=True):
        helpers = app_fixtures.OhosPackageContractTests()
        with helpers.fixture() as fixture:
            data = metadata_fixture()
            profile = {"app": {"signingConfigs": [], "products": [data.product]},
                       "modules": [{"name": "entry", "srcPath": "./entry", "targets": [
                           {"name": "default", "applyToProducts": ["default"]}]}]}
            sources = {
                "ohos/AppScope/app.json5": data.source_app,
                "ohos/entry/src/main/module.json5": data.source_module,
                "ohos/build-profile.json5": profile,
            }
            for name, document in sources.items():
                path = fixture.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(json.dumps(document).encode("utf-8"))
            fixture.members["module.json"] = json.dumps(data.compiled)
            fixture.members["pack.info"] = json.dumps(data.hap_info, separators=(",", ":"))
            fixture.hap.write_bytes(helpers.archive_bytes(fixture.members))
            generated = fixture.root / "ohos/build/outputs/default"
            generated.mkdir(parents=True)
            pack_info = generated / "pack.info"
            pack_info.write_bytes(json.dumps(data.root_info, indent="\t").encode("utf-8"))
            optional = {}
            if companions:
                for name, contents in (("pack.res", b"resource index fixture"), ("pac.json", b'{"fixture":true}')):
                    path = generated / name
                    path.write_bytes(contents)
                    optional[name] = path
            # Model the observed Hvigor rewrite: standalone and initial nested
            # HAP differ, while all payloads except pack.info remain identical.
            rewritten = {**fixture.members, "pack.info": pack_info.read_bytes()}
            fixture.app.write_bytes(helpers.archive_bytes({
                "entry-default.hap": helpers.archive_bytes(rewritten), "pack.info": pack_info.read_bytes(),
                **{name: path.read_bytes() for name, path in optional.items()},
            }))
            context = fixture.context
            context.manifest.pop("ohosAppBuild")
            context.lock = {"ohosTools": {"sha256": "d" * 64}}
            context.manifest["inputs"] = {"ohosTools": {"sha256": "d" * 64}}
            context.manifest["ohosProfile"] = {"unsigned": True}
            tools = context.work / "ohos-tools/command-line-tools"
            jar = tools / "sdk/default/openharmony/toolchains/lib/app_packing_tool.jar"
            java = context.work / "java-home/bin/java"
            for path in (jar, java):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"fixture tool, never executed")
            env = {"HOS_SDK_HOME": str(tools / "sdk"), "DEVECO_SDK_HOME": str(tools / "sdk"),
                   "JAVA_HOME": str(java.parent.parent), "PATH": str(java.parent)}

            def produce(command, name, **kwargs):
                self.assertEqual("ohos-final-pack", name)
                options = dict(zip(command[4::2], command[5::2]))
                members = {"entry-default.hap": Path(options["--hap-path"]).read_bytes(),
                           "pack.info": Path(options["--pack-info-path"]).read_bytes()}
                for member, option in (("pack.res", "--pack-res-path"), ("pac.json", "--pac-json-path")):
                    if option in options:
                        members[member] = Path(options[option]).read_bytes()
                Path(options["--out-path"]).write_bytes(helpers.archive_bytes(members))

            context.command = mock.Mock(side_effect=produce)
            fixture.metadata = data
            fixture.pack_info, fixture.optional = pack_info, optional
            fixture.jar, fixture.java, fixture.env = jar, java, env
            fixture.produce = produce
            fixture.archive_bytes = helpers.archive_bytes
            with mock.patch.object(ohos_app_pack.shutil, "which", return_value=str(java)) as which:
                fixture.which = which
                yield fixture

    @staticmethod
    def finish(fixture):
        return ohos_app_pack.finish_ohos_app(
            fixture.context, fixture.env, fixture.app, root=fixture.root,
            inspect_zip_entries=app_build.inspect_zip_entries)

    @staticmethod
    def record_build(fixture, receipt):
        fixture.context.manifest["ohosAppBuild"] = {"output": str(fixture.app), "finalPack": receipt}
        fixture.context.manifest["ohosOutputs"] = {
            "hap": {"sha256": app_build.digest(fixture.hap)},
            "app": {"sha256": app_build.digest(fixture.app)},
        }

    def assert_no_package(self, fixture):
        self.assertNotIn("ohosAppBuild", fixture.context.manifest)
        self.assertNotIn("inspectionComplete", fixture.context.manifest)
        self.assertFalse((fixture.context.output / "packages").exists())
        stdout = io.StringIO()
        with redirect_stdout(stdout), self.assertRaisesRegex(RuntimeError, "Application package is incomplete"):
            app_build.finalize(fixture.context, "failure")
        self.assertNotIn("QFLI_PACKAGE_RECEIPT", stdout.getvalue())

    def test_final_pack_preserves_original_hap_and_publishes_both_verified_packages(self):
        for companions in (False, True):
            with self.subTest(companions=companions), self.fixture(companions=companions) as fixture:
                original_hap, original_app = fixture.hap.read_bytes(), fixture.app.read_bytes()
                with zipfile.ZipFile(fixture.app) as previous:
                    self.assertNotEqual(original_hap, previous.read("entry-default.hap"))
                receipt = self.finish(fixture)
                self.assertEqual(original_hap, fixture.hap.read_bytes())
                self.assertEqual(original_app, Path(receipt["hvigorApp"]["path"]).read_bytes())
                self.assertEqual(app_build.digest(fixture.hap), receipt["hap"]["sha256"])
                self.assertEqual(app_build.digest(fixture.app), receipt["output"]["sha256"])
                self.assertEqual(str(fixture.app), receipt["output"]["path"])
                self.assertEqual({"code": 1, "name": "1.0.0"}, receipt["effectiveVersion"])
                self.assertEqual(1000000, json.loads((fixture.root / "ohos/AppScope/app.json5").read_bytes())["app"]["versionCode"])
                self.assertEqual("d" * 64, receipt["toolchainSha256"])
                self.assertEqual(app_build.digest(fixture.jar), receipt["tool"]["sha256"])
                self.assertEqual(app_build.digest(fixture.java), receipt["java"]["sha256"])
                self.assertEqual(app_build.digest(fixture.pack_info), receipt["packInfo"]["sha256"])
                self.assertEqual(set(fixture.optional), set(receipt["optionalInputs"]))
                self.assertEqual({"ohos/AppScope/app.json5", "ohos/entry/src/main/module.json5",
                                  "ohos/build-profile.json5", "pubspec.yaml"}, set(receipt["sourceInputs"]))
                fixture.context.command.assert_called_once()
                call = fixture.context.command.call_args
                private = call.kwargs["cwd"]
                self.assertEqual(fixture.context.work.resolve(), private.parent.resolve())
                self.assertTrue(private.name.startswith("ohos-final-pack-"))
                inputs, output = private / "inputs", private / "out" / fixture.app.name
                expected = [str(fixture.java), "-Dfile.encoding=utf-8", "-jar", str(fixture.jar),
                            "--mode", "app", "--hap-path", str(inputs / "entry-default.hap"),
                            "--pack-info-path", str(inputs / "pack.info"), "--out-path", str(output),
                            "--main-module-limit", "2", "--normal-module-limit", "2",
                            "--replace-pack-info", "false", "--deduplicate-so", "false", "--force", "false"]
                for member, option in (("pack.res", "--pack-res-path"), ("pac.json", "--pac-json-path")):
                    if companions:
                        expected.extend((option, str(inputs / member)))
                self.assertEqual(mock.call(expected, "ohos-final-pack", cwd=private, env=fixture.env, timeout=600), call)
                self.assertEqual(expected, receipt["command"])
                self.assertEqual("app", receipt["mode"])
                self.assertIs(False, receipt["replacePackInfo"])
                self.assertIs(False, receipt["deduplicateSo"])
                fixture.which.assert_called_once_with("java", path=fixture.env["PATH"])
                with zipfile.ZipFile(fixture.app) as package:
                    self.assertEqual(original_hap, package.read("entry-default.hap"))
                    self.assertEqual(fixture.pack_info.read_bytes(), package.read("pack.info"))
                    for member, path in fixture.optional.items():
                        self.assertEqual(path.read_bytes(), package.read(member))
                self.record_build(fixture, receipt)
                app_build.inspect(fixture.context)
                stdout = io.StringIO()
                with redirect_stdout(stdout):
                    manifest = app_build.finalize(fixture.context, "success")
                self.assertTrue(manifest["applicationPackage"])
                self.assertEqual(8, len(manifest["nativeLibraries"]))
                self.assertEqual(2, len(manifest["packages"]))
                self.assertEqual(app_build.digest(fixture.hap), manifest["ohosAppInspection"]["nestedHapSha256"])
                line, = stdout.getvalue().splitlines()
                self.assertTrue(line.startswith("QFLI_PACKAGE_RECEIPT "))
                package_receipt = json.loads(line.removeprefix("QFLI_PACKAGE_RECEIPT "))
                self.assertEqual(manifest["packages"], package_receipt["packages"])
                listed = app_build.verify_checksums(fixture.context.output)
                self.assertTrue({item["path"] for item in manifest["packages"]} <= listed)

    def test_metadata_uses_pubspec_effective_version_and_rejects_coherent_wrong_versions(self):
        validate(metadata_fixture())
        for code in (1000000, 2, True, 1.0, "1", None):
            with self.subTest(code=code):
                data = metadata_fixture()
                data.compiled["app"]["versionCode"] = code
                for info in (data.hap_info, data.root_info):
                    info["summary"]["app"]["version"]["code"] = code
                with self.assertRaises(RuntimeError):
                    validate(data)
        for target in ("compiled", "hap_info", "root_info"):
            for field, bad_values in (("code", (None, "1", True, 1.0, 2)), ("name", (None, 1, "2.0.0"))):
                for value in bad_values:
                    with self.subTest(target=target, field=field, value=value):
                        data = metadata_fixture()
                        container = data.compiled["app"] if target == "compiled" else getattr(data, target)["summary"]["app"]["version"]
                        key = {"code": "versionCode", "name": "versionName"}[field] if target == "compiled" else field
                        if value is None:
                            container.pop(key)
                        else:
                            container[key] = value
                        with self.assertRaises(RuntimeError):
                            validate(data)

    def test_metadata_rejects_missing_foreign_and_duplicate_topology(self):
        cases = ("modules-missing", "modules-extra", "modules-duplicate", "packages-missing", "packages-extra",
                 "packages-duplicate", "package-name", "package-type", "package-delivery", "package-devices",
                 "module-name", "module-type", "module-delivery", "module-installation", "main-ability",
                 "devices-missing", "devices-duplicate", "devices-foreign")
        for case in cases:
            with self.subTest(case=case):
                data = metadata_fixture()
                info = data.hap_info
                if case.startswith(("modules-", "packages-")):
                    name, operation = case.split("-")
                    container = info["summary"] if name == "modules" else info
                    if operation == "missing":
                        container.pop(name)
                    elif operation == "extra":
                        container[name].append({"name": "foreign"})
                    else:
                        container[name].append(copy.deepcopy(container[name][0]))
                elif case.startswith("package-"):
                    key, value = {"name": ("name", "entry"), "type": ("moduleType", "feature"),
                                  "delivery": ("deliveryWithInstall", False), "devices": ("deviceType", ["tv"])}[case[8:]]
                    info["packages"][0][key] = value
                elif case.startswith("module-"):
                    key, value = {"name": ("moduleName", "foreign"), "type": ("moduleType", "feature"),
                                  "delivery": ("deliveryWithInstall", False), "installation": ("installationFree", True)}[case[7:]]
                    info["summary"]["modules"][0]["distro"][key] = value
                elif case == "main-ability":
                    info["summary"]["modules"][0]["mainAbility"] = "ForeignAbility"
                elif case.startswith("devices-"):
                    module = info["summary"]["modules"][0]
                    if case == "devices-missing":
                        module.pop("deviceType")
                    else:
                        module["deviceType"] = ["phone", "phone", "tablet"] if case.endswith("duplicate") else ["tv"]
                data.root_info = copy.deepcopy(info)
                with self.assertRaises(RuntimeError):
                    validate(data)

    def test_complete_pack_info_equality_preserves_unknown_nested_values_and_array_order(self):
        for changed in ({"nested": [1, 3]}, {"nested": [2, 1]}, {"nested": [True, 2]},
                        {"nested": [1.0, 2]}, {"other": [1, 2]}, None):
            with self.subTest(changed=changed):
                data = metadata_fixture()
                data.hap_info["extension"] = {"nested": [1, 2]}
                data.root_info = copy.deepcopy(data.hap_info)
                validate(data)
                if changed is None:
                    data.root_info.pop("extension")
                else:
                    data.root_info["extension"] = changed
                with self.assertRaisesRegex(RuntimeError, "generated APP/HAP pack.info"):
                    validate(data)

    def test_opaque_compiled_api_fields_do_not_rewrite_preserved_pack_info(self):
        data = metadata_fixture()
        data.hap_info["summary"]["modules"][0]["apiVersion"]["extension"] = {"ordered": [1, 2]}
        data.root_info = copy.deepcopy(data.hap_info)
        original = copy.deepcopy(data)
        validate(data)
        self.assertEqual(original.compiled, data.compiled)
        self.assertEqual(original.hap_info, data.hap_info)
        self.assertEqual(original.root_info, data.root_info)
        self.assertNotEqual(data.compiled["app"]["minAPIVersion"],
                            data.hap_info["summary"]["modules"][0]["apiVersion"]["compatible"])
        for field, changed in (("compatible", 19), ("target", 24.0), ("releaseType", "Other"),
                               ("extension", {"ordered": [2, 1]}), ("extension", {"ordered": [True, 2]})):
            with self.subTest(field=field, changed=changed):
                mismatch = copy.deepcopy(data)
                mismatch.root_info["summary"]["modules"][0]["apiVersion"][field] = changed
                with self.assertRaisesRegex(RuntimeError, "generated APP/HAP pack.info"):
                    validate(mismatch)

    def test_compiled_module_identity_remains_bound_to_source(self):
        cases = (("app", "bundleName", "foreign.bundle"), ("app", "bundleType", "atomicService"),
                 ("module", "name", "foreign"),
                 ("module", "type", "feature"), ("module", "mainElement", "OtherAbility"),
                 ("module", "deviceTypes", ["phone", "phone", "tablet"]),
                 ("module", "deliveryWithInstall", 1), ("module", "installationFree", True))
        for owner, key, value in cases:
            with self.subTest(owner=owner, key=key):
                data = metadata_fixture()
                data.compiled[owner][key] = value
                with self.assertRaises(RuntimeError):
                    validate(data)

    def test_metadata_readers_reject_duplicate_nonfinite_and_invalid_source_versions(self):
        for value in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}', b'[]', b'{'):
            with self.subTest(value=value), self.assertRaises(RuntimeError):
                ohos_app_pack.load_json(value)
        with self.fixture() as fixture:
            pubspec = fixture.root / "pubspec.yaml"
            self.assertEqual({"code": 1, "name": "1.0.0"}, ohos_app_pack.source_version(pubspec))
            for version in ("1.0.0", "1.0.0+0", "1.0.0+true", "1.0.0+2147483648", "1.0.0+1\nversion: 2.0.0+2"):
                with self.subTest(version=version):
                    pubspec.write_bytes(("version: " + version + "\n").encode("utf-8"))
                    with self.assertRaises(RuntimeError):
                        ohos_app_pack.source_version(pubspec)

    def test_refuses_foreign_toolchain_java_profile_or_platform_before_command(self):
        for case in ("receipt", "unsigned", "hos-sdk", "deveco-sdk", "java-home", "java-path", "platform", "arch"):
            with self.subTest(case=case), self.fixture() as fixture:
                if case == "receipt":
                    fixture.context.manifest["inputs"]["ohosTools"]["sha256"] = "f" * 64
                elif case == "unsigned":
                    fixture.context.manifest["ohosProfile"]["unsigned"] = False
                elif case in ("hos-sdk", "deveco-sdk"):
                    fixture.env["HOS_SDK_HOME" if case == "hos-sdk" else "DEVECO_SDK_HOME"] = str(fixture.root)
                elif case == "java-home":
                    fixture.env.pop("JAVA_HOME")
                elif case == "java-path":
                    fixture.which.return_value = str(fixture.root / "foreign-java")
                elif case == "platform":
                    fixture.context.platform = "android"
                else:
                    fixture.context.arch = "x86_64"
                with self.assertRaises(RuntimeError):
                    self.finish(fixture)
                fixture.context.command.assert_not_called()
                self.assert_no_package(fixture)

    def test_missing_empty_or_linked_inputs_fail_before_command(self):
        for name in ("jar", "java", "hap", "pack_info", "source", "companion"):
            for case in ("missing", "empty", "symlink"):
                with self.subTest(name=name, case=case), self.fixture() as fixture:
                    path = (fixture.root / "ohos/AppScope/app.json5" if name == "source" else
                            fixture.optional["pack.res"] if name == "companion" else getattr(fixture, name))
                    if case == "empty":
                        path.write_bytes(b"")
                    else:
                        saved = path.with_name(path.name + ".saved")
                        path.rename(saved)
                        if case == "symlink":
                            path.symlink_to(saved)
                    with self.assertRaises(RuntimeError):
                        self.finish(fixture)
                    fixture.context.command.assert_not_called()
                    self.assert_no_package(fixture)

    def test_metadata_mismatch_is_rejected_before_final_command(self):
        with self.fixture() as fixture:
            info = copy.deepcopy(fixture.metadata.root_info)
            info["summary"]["app"]["version"]["code"] = 1000000
            fixture.pack_info.write_bytes(json.dumps(info).encode("utf-8"))
            with self.assertRaises(RuntimeError):
                self.finish(fixture)
            fixture.context.command.assert_not_called()
            self.assert_no_package(fixture)

    def test_packer_cannot_mutate_original_and_embedded_hap_consistently(self):
        with self.fixture() as fixture:
            original = fixture.hap.read_bytes()

            def mutate(command, name, **kwargs):
                changed = fixture.archive_bytes({**fixture.members, "extra.txt": b"changed payload"})
                fixture.hap.write_bytes(changed)
                Path(command[command.index("--hap-path") + 1]).write_bytes(changed)
                fixture.produce(command, name, **kwargs)

            fixture.context.command.side_effect = mutate
            with self.assertRaisesRegex(RuntimeError, "packing changed a frozen input"):
                self.finish(fixture)
            self.assertNotEqual(original, fixture.hap.read_bytes())
            self.assert_no_package(fixture)

    def test_packer_cannot_mutate_any_frozen_source_tool_or_companion(self):
        for target in ("staged-hap", "staged-info", "original-info", "staged-resource", "original-resource",
                       "staged-pac", "original-pac", "source", "pubspec", "jar", "java", "hvigor-app"):
            with self.subTest(target=target), self.fixture() as fixture:
                def mutate(command, name, **kwargs):
                    options = dict(zip(command[4::2], command[5::2]))
                    paths = {"staged-hap": Path(options["--hap-path"]), "staged-info": Path(options["--pack-info-path"]),
                             "original-info": fixture.pack_info, "staged-resource": Path(options["--pack-res-path"]),
                             "original-resource": fixture.optional["pack.res"], "staged-pac": Path(options["--pac-json-path"]),
                             "original-pac": fixture.optional["pac.json"], "source": fixture.root / "ohos/AppScope/app.json5",
                             "pubspec": fixture.root / "pubspec.yaml", "jar": fixture.jar, "java": fixture.java,
                             "hvigor-app": fixture.app}
                    path = paths[target]
                    path.write_bytes(path.read_bytes() + b" ")
                    fixture.produce(command, name, **kwargs)
                fixture.context.command.side_effect = mutate
                with self.assertRaisesRegex(RuntimeError, "packing changed a frozen input"):
                    self.finish(fixture)
                self.assert_no_package(fixture)

    def test_invalid_final_output_or_foreign_members_never_replace_hvigor_app(self):
        for case in ("missing", "empty", "non-zip", "symlink", "extra-output", "wrong-hap", "hap-metadata", "wrong-info",
                     "missing-resource", "changed-pac", "foreign-member", "unsafe-member", "duplicate-member"):
            with self.subTest(case=case), self.fixture() as fixture:
                original_app = fixture.app.read_bytes()

                def invalid(command, name, **kwargs):
                    output = Path(command[command.index("--out-path") + 1])
                    if case == "missing":
                        return
                    if case in ("empty", "non-zip"):
                        output.write_bytes(b"" if case == "empty" else b"not ZIP")
                        return
                    fixture.produce(command, name, **kwargs)
                    if case == "symlink":
                        target = output.with_suffix(".zip")
                        output.rename(target)
                        output.symlink_to(target)
                        return
                    if case == "extra-output":
                        output.with_name("extra.app").write_bytes(output.read_bytes())
                        return
                    with zipfile.ZipFile(output) as package:
                        members = {item.filename: package.read(item) for item in package.infolist()}
                    if case == "wrong-hap":
                        members["entry-default.hap"] = fixture.archive_bytes({**fixture.members, "extra.txt": b"new"})
                    elif case == "hap-metadata":
                        changed = io.BytesIO()
                        with zipfile.ZipFile(changed, "w") as package:
                            for member, contents in fixture.members.items():
                                package.writestr(zipfile.ZipInfo(member, (2001, 1, 1, 0, 0, 0)), contents)
                        members["entry-default.hap"] = changed.getvalue()
                    elif case == "wrong-info":
                        members["pack.info"] += b" "
                    elif case == "missing-resource":
                        members.pop("pack.res")
                    elif case == "changed-pac":
                        members["pac.json"] = b"{}"
                    elif case in ("foreign-member", "unsafe-member"):
                        members["extra.txt" if case == "foreign-member" else "../outside"] = b"foreign"
                    output.write_bytes(fixture.archive_bytes(members))
                    if case == "duplicate-member":
                        with zipfile.ZipFile(output, "a") as package:
                            package.writestr("pack.info", members["pack.info"])

                fixture.context.command.side_effect = invalid
                with self.assertRaises(RuntimeError):
                    self.finish(fixture)
                self.assertEqual(original_app, fixture.app.read_bytes())
                self.assert_no_package(fixture)

    def test_command_failure_has_no_success_metadata_or_package_receipt(self):
        with self.fixture() as fixture:
            original = fixture.app.read_bytes()
            fixture.context.command.side_effect = RuntimeError("official packer failed")
            with self.assertRaisesRegex(RuntimeError, "official packer failed"):
                self.finish(fixture)
            self.assertEqual(original, fixture.app.read_bytes())
            self.assert_no_package(fixture)

    def test_final_hap_and_app_tampering_before_inspection_never_emits_receipt(self):
        for target in ("hap", "app"):
            with self.subTest(target=target), self.fixture() as fixture:
                receipt = self.finish(fixture)
                self.record_build(fixture, receipt)
                path = getattr(fixture, target)
                path.write_bytes(path.read_bytes() + b"changed after packing")
                stdout = io.StringIO()
                with redirect_stdout(stdout), self.assertRaises(RuntimeError):
                    app_build.inspect(fixture.context)
                self.assertNotIn("inspectionComplete", fixture.context.manifest)
                with redirect_stdout(stdout), self.assertRaisesRegex(RuntimeError, "Application package is incomplete"):
                    app_build.finalize(fixture.context, "failure")
                self.assertNotIn("QFLI_PACKAGE_RECEIPT", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
