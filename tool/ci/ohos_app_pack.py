"""Preserve the source HAP while assembling an APP with the pinned OHOS packer.

Hvigor remains the generator of the application metadata and initial APP. The
official packer's explicit no-replacement mode creates the final distribution
container without rewriting the independent, unsigned HAP.
"""
from __future__ import annotations

from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import zipfile


METADATA_MAX_BYTES = 1024 * 1024
HAP_RELATIVE = "ohos/entry/build/default/outputs/default/entry-default-unsigned.hap"
APP_RELATIVE = "build/ohos/app/ohos-default-unsigned.app"
PACKER_RELATIVE = "sdk/default/openharmony/toolchains/lib/app_packing_tool.jar"


def _fail(message):
    raise RuntimeError("OHOS final pack: " + message)


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            _fail("duplicate metadata key")
        result[key] = value
    return result


def _invalid_constant(value):
    _fail("non-finite metadata number")


def load_json(data):
    """Read bounded generated JSON without duplicate-key or numeric coercion."""
    if len(data) > METADATA_MAX_BYTES:
        _fail("metadata exceeds the size limit")
    try:
        value = json.loads(data, object_pairs_hook=_pairs, parse_constant=_invalid_constant,
                           parse_float=Decimal)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise RuntimeError("OHOS final pack: malformed JSON metadata") from error
    if not isinstance(value, dict):
        _fail("metadata must be an object")
    return value


def load_source(path):
    if Path(path).stat().st_size > METADATA_MAX_BYTES:
        _fail("source metadata exceeds the size limit")
    data = Path(path).read_bytes()
    try:
        return load_json(data)
    except RuntimeError as error:
        if "malformed JSON" not in str(error):
            raise
    # json5 is installed by the OHOS job. Strict-JSON source fixtures need no
    # optional dependency in the cross-platform helper contract jobs.
    import json5
    try:
        value = json5.loads(data.decode("utf-8"), allow_duplicate_keys=False)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise RuntimeError("OHOS final pack: malformed JSON5 source") from error
    if not isinstance(value, dict):
        _fail("source metadata must be an object")
    # Also reject non-finite JSON5 values before comparing generated JSON.
    try:
        json.dumps(value, allow_nan=False)
    except (ValueError, TypeError) as error:
        raise RuntimeError("OHOS final pack: invalid JSON5 source values") from error
    return value


def _equal(actual, expected, label):
    # Python considers True == 1 and 1.0 == 1. Those are different metadata.
    if type(actual) is not type(expected):
        _fail(label + " has the wrong type")
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            _fail(label + " has different fields")
        for key in expected:
            _equal(actual[key], expected[key], label + "." + key)
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            _fail(label + " has a different inventory")
        for value, wanted in zip(actual, expected):
            _equal(value, wanted, label)
    elif actual != expected:
        _fail(label + " differs from its source")


def _object(value, label):
    if not isinstance(value, dict):
        _fail(label + " must be an object")
    return value


def _single(value, label):
    if not isinstance(value, list) or len(value) != 1:
        _fail(label + " must contain exactly one entry")
    return _object(value[0], label)


def _devices(value, expected, label):
    if (not isinstance(value, list) or any(type(item) is not str for item in value)
            or len(value) != len(set(value)) or sorted(value) != sorted(expected)):
        _fail(label + " differs from the source device types")


def source_version(path):
    """Apply the pinned Flutter no-build-name/number default to this pubspec."""
    if Path(path).stat().st_size > METADATA_MAX_BYTES:
        _fail("pubspec exceeds the size limit")
    data = Path(path).read_bytes()
    if len(data) > METADATA_MAX_BYTES:
        _fail("pubspec exceeds the size limit")
    versions = re.findall(r"(?m)^version:[ \t]*([^\r\n]+)$", data.decode("utf-8"))
    if len(versions) != 1 or not (match := re.fullmatch(r"(\d+\.\d+\.\d+)\+([1-9]\d*)", versions[0])):
        _fail("pubspec version requires the reviewed name+positive-build-number form")
    code = int(match[2])
    if code > 2147483647:
        _fail("pubspec build number exceeds the OHOS version-code range")
    return {"code": code, "name": match[1]}


def validate_metadata(source_app, source_module, product, compiled_module, hap_info, root_info, *, hap_name, effective_version):
    """Bind this single-entry product's generated metadata to checked-in inputs."""
    app = _object(source_app.get("app"), "source app")
    module = _object(source_module.get("module"), "source module")
    _equal(app.get("bundleName"), "com.azurekiln.qfli.sql", "source bundle")
    _equal(module.get("name"), "entry", "source module name")
    _equal(module.get("type"), "entry", "source module type")
    _equal(product.get("name"), "default", "source product")
    if set(product) - {"name", "compatibleSdkVersion", "targetSdkVersion", "runtimeOS"}:
        _fail("product overrides require an explicitly reviewed packing policy")
    _equal(product.get("runtimeOS"), "HarmonyOS", "source runtime")
    if (type(app.get("versionCode")) is not int or app["versionCode"] <= 0
            or type(app.get("versionName")) is not str or not app["versionName"]):
        _fail("source version must contain a positive integer code and nonempty name")
    # The pinned Flutter plugin overrides AppScope in memory from pubspec via
    # flutter.versionName/Code. The invocation supplies no version overrides.
    version_code, version_name = effective_version.get("code"), effective_version.get("name")
    if type(version_code) is not int or version_code <= 0 or type(version_name) is not str or not version_name:
        _fail("effective Flutter version is invalid")
    _equal(app.get("bundleType", "app"), "app", "source bundle type")
    _equal(module.get("deliveryWithInstall"), True, "source delivery flag")
    _equal(module.get("installationFree"), False, "source installation flag")
    devices = module.get("deviceTypes")
    if not isinstance(devices, list) or not devices:
        _fail("source device types are missing")
    _devices(devices, ["phone", "2in1", "tablet"], "source devices")
    if type(module.get("mainElement")) is not str or not module["mainElement"]:
        _fail("source main ability is missing")
    _equal(hap_name, "entry-default.hap", "unsigned default HAP name")

    compiled_app = _object(compiled_module.get("app"), "compiled app")
    compiled = _object(compiled_module.get("module"), "compiled module")
    for key, expected in (("bundleName", app["bundleName"]), ("versionCode", version_code),
                          ("versionName", version_name), ("bundleType", "app")):
        _equal(compiled_app.get(key), expected, "compiled app " + key)
    for key in ("name", "type", "mainElement", "deliveryWithInstall", "installationFree"):
        _equal(compiled.get(key), module[key], "compiled module " + key)
    _devices(compiled.get("deviceTypes"), devices, "compiled devices")

    # For this one-entry product, Hvigor copies the module's complete metadata
    # into the root pack.info. Formatting may differ; no field is discarded.
    _equal(root_info, hap_info, "generated APP/HAP pack.info")
    summary = _object(root_info.get("summary"), "pack.info summary")
    packed_app = _object(summary.get("app"), "pack.info app")
    _equal(packed_app.get("bundleName"), app["bundleName"], "pack.info bundle")
    _equal(packed_app.get("bundleType"), "app", "pack.info bundle type")
    version = _object(packed_app.get("version"), "pack.info version")
    _equal(version.get("code"), version_code, "pack.info version code")
    _equal(version.get("name"), version_name, "pack.info version name")
    if set(version) - {"code", "name"}:
        _fail("version overrides require an explicitly reviewed packing policy")
    packed_module = _single(summary.get("modules"), "pack.info modules")
    _equal(packed_module.get("mainAbility"), module["mainElement"], "pack.info main ability")
    _devices(packed_module.get("deviceType"), devices, "pack.info module devices")
    _equal(packed_module.get("distro"), {
        "moduleName": module["name"], "moduleType": module["type"],
        "deliveryWithInstall": True, "installationFree": False,
    }, "pack.info distro")
    package = _single(root_info.get("packages"), "pack.info packages")
    _equal(package.get("name"), hap_name.removesuffix(".hap"), "pack.info package name")
    _equal(package.get("moduleType"), "entry", "pack.info package type")
    _equal(package.get("deliveryWithInstall"), True, "pack.info package delivery flag")
    _devices(package.get("deviceType"), devices, "pack.info package devices")


def _file(path, *, within=None):
    path = Path(path)
    if within is not None:
        boundary = Path(within).resolve()
        if not path.resolve().is_relative_to(boundary):
            _fail("input escapes its owned directory")
        current = path
        while current != boundary and current != current.parent:
            if current.is_symlink():
                _fail("linked input path is forbidden")
            current = current.parent
    if path.is_symlink() or not path.is_file() or path.stat().st_size <= 0:
        _fail("required regular nonempty input is missing: " + path.name)
    return path


def _receipt(path):
    _file(path)
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": str(path), "size": path.stat().st_size, "sha256": sha}


def _unchanged(path, receipt):
    actual = _receipt(path)
    if actual["size"] != receipt["size"] or actual["sha256"] != receipt["sha256"]:
        _fail("packing changed a frozen input: " + path.name)


def _member_json(package, name):
    if package.getinfo(name).file_size > METADATA_MAX_BYTES:
        _fail("archive metadata exceeds the size limit")
    return load_json(package.read(name))


def finish_ohos_app(context, env, app_path, *, root, inspect_zip_entries):
    """Return a receipt only after final packing preserves every frozen input."""
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        _fail("packing requires a GitHub-hosted Actions runner")
    if context.platform != "ohos" or context.arch != "arm64":
        _fail("packing is only authorized for OHOS arm64")
    root, app_path = Path(root).resolve(), Path(app_path)
    if app_path != root / APP_RELATIVE:
        _fail("unexpected application output path")
    tools = context.work / "ohos-tools/command-line-tools"
    expected_tool_sha = context.lock["ohosTools"]["sha256"]
    if (not isinstance(expected_tool_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_tool_sha)
            or context.manifest.get("inputs", {}).get("ohosTools", {}).get("sha256") != expected_tool_sha):
        _fail("pinned toolchain receipt is missing")
    if context.manifest.get("ohosProfile", {}).get("unsigned") is not True:
        _fail("sanitized unsigned profile is required")
    for name in ("HOS_SDK_HOME", "DEVECO_SDK_HOME"):
        if not env.get(name) or Path(env[name]).resolve() != (tools / "sdk").resolve():
            _fail("SDK environment differs from the pinned toolchain")
    jar = _file(tools / PACKER_RELATIVE, within=tools)
    java_home = env.get("JAVA_HOME")
    if not java_home:
        _fail("JAVA_HOME is missing")
    java = _file(Path(java_home) / "bin/java")
    selected_java = shutil.which("java", path=env.get("PATH", ""))
    if not selected_java or Path(selected_java).resolve() != java.resolve():
        _fail("PATH does not select JAVA_HOME/bin/java")

    source_paths = [root / name for name in (
        "ohos/AppScope/app.json5", "ohos/entry/src/main/module.json5", "ohos/build-profile.json5", "pubspec.yaml")]
    for path in source_paths:
        _file(path, within=root)
    source_app, source_module, profile = [load_source(path) for path in source_paths[:3]]
    effective_version = source_version(source_paths[3])
    profile_app = _object(profile.get("app"), "source profile app")
    if set(profile_app) - {"signingConfigs", "products", "buildModeSet"}:
        _fail("profile overrides require an explicitly reviewed packing policy")
    product = _single(profile_app.get("products"), "source products")
    _equal(profile.get("modules"), [{"name": "entry", "srcPath": "./entry", "targets": [
        {"name": "default", "applyToProducts": ["default"]}]}], "source module targets")
    hap = _file(root / HAP_RELATIVE, within=root)
    app_path = _file(app_path, within=root)
    generated = root / "ohos/build/outputs/default"
    pack_info = _file(generated / "pack.info", within=root)
    if pack_info.stat().st_size > METADATA_MAX_BYTES:
        _fail("generated metadata exceeds the size limit")
    root_info = load_json(pack_info.read_bytes())
    hap_name = "entry-default.hap"
    with zipfile.ZipFile(hap) as package:
        names = inspect_zip_entries(package, "OHOS final-pack source HAP")
        if "module.json" not in names or "pack.info" not in names or ".pages.info" in names:
            _fail("source HAP metadata or unsigned identity is invalid")
        validate_metadata(source_app, source_module, product, _member_json(package, "module.json"),
                          _member_json(package, "pack.info"), root_info, hap_name=hap_name,
                          effective_version=effective_version)

    optional = {}
    for name in ("pack.res", "pac.json"):
        path = generated / name
        if path.exists() or path.is_symlink():
            optional[name] = _file(path, within=root)
    expected_members = {hap_name, "pack.info", *optional}
    # Preserve every recognized generated companion; refuse unreviewed extras.
    with zipfile.ZipFile(app_path) as package:
        names = inspect_zip_entries(package, "Hvigor generated APP")
        if set(names) != expected_members:
            _fail("Hvigor APP inventory differs from the generated packing inputs")
        for name, path in {"pack.info": pack_info, **optional}.items():
            with package.open(name) as stream:
                member_sha = hashlib.file_digest(stream, "sha256").hexdigest()
            if member_sha != _receipt(path)["sha256"]:
                _fail("Hvigor APP metadata differs from its generated input")

    frozen_paths = [hap, pack_info, *optional.values(), *source_paths, jar, java, app_path]
    frozen = {path: _receipt(path) for path in frozen_paths}
    private = Path(tempfile.mkdtemp(prefix="ohos-final-pack-", dir=context.work))
    inputs, outputs = private / "inputs", private / "out"
    inputs.mkdir()
    outputs.mkdir()
    staged = {}
    for name, path in {hap_name: hap, "pack.info": pack_info, **optional}.items():
        target = inputs / name
        shutil.copy2(path, target)
        _unchanged(target, frozen[path])
        staged[target] = frozen[path]
    previous = private / "hvigor-generated.app"
    shutil.copy2(app_path, previous)
    _unchanged(previous, frozen[app_path])
    output = outputs / app_path.name
    command = [str(java), "-Dfile.encoding=utf-8", "-jar", str(jar), "--mode", "app",
               "--hap-path", str(inputs / hap_name), "--pack-info-path", str(inputs / "pack.info"),
               "--out-path", str(output), "--main-module-limit", "2", "--normal-module-limit", "2",
               "--replace-pack-info", "false", "--deduplicate-so", "false", "--force", "false"]
    for name, option in (("pack.res", "--pack-res-path"), ("pac.json", "--pac-json-path")):
        if name in optional:
            command += [option, str(inputs / name)]
    context.command(command, "ohos-final-pack", cwd=private, env=env, timeout=600)
    for path, receipt in {**frozen, **staged, previous: frozen[app_path]}.items():
        _unchanged(path, receipt)
    _file(output, within=private)
    if list(outputs.iterdir()) != [output] or not zipfile.is_zipfile(output):
        _fail("official packer did not produce exactly one fresh APP")
    with zipfile.ZipFile(output) as package:
        names = inspect_zip_entries(package, "OHOS final APP")
        if set(names) != expected_members:
            _fail("final APP inventory differs from the frozen inputs")
        for name, path in {hap_name: hap, "pack.info": pack_info, **optional}.items():
            info = package.getinfo(name)
            with package.open(name) as stream:
                member_sha = hashlib.file_digest(stream, "sha256").hexdigest()
            if info.file_size != frozen[path]["size"] or member_sha != frozen[path]["sha256"]:
                _fail("final APP member differs from the frozen input: " + name)
    final = _receipt(output)
    _unchanged(app_path, frozen[app_path])
    shutil.copy2(output, app_path)
    _unchanged(app_path, final)
    _unchanged(hap, frozen[hap])
    return {
        "mode": "app", "replacePackInfo": False, "deduplicateSo": False,
        "toolchainSha256": expected_tool_sha, "tool": frozen[jar], "java": frozen[java],
        "hap": frozen[hap], "packInfo": frozen[pack_info],
        "optionalInputs": {name: frozen[path] for name, path in optional.items()},
        "sourceInputs": {str(path.relative_to(root)): frozen[path] for path in source_paths},
        "effectiveVersion": effective_version,
        "hvigorApp": {**frozen[app_path], "path": str(previous)},
        "output": {**final, "path": str(app_path)}, "command": command,
    }
