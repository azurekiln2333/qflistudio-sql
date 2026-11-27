# Research: Apple app build inputs (macOS app with Oracle MySQL helpers, iOS unsigned archive)

- **Query**: What `flutter build macos --release` and `flutter build ipa --release --no-codesign` need on GitHub-hosted `macos-15` (arm64) and `macos-15-intel` (x86_64) runners for QFLISQLab; how the Runner Xcode project invokes `native/mysql/macos/bundle.py`; official Oracle MySQL 8.4.6 macOS inputs; signing, CocoaPods, expected outputs; reusable sibling CI.
- **Scope**: mixed (repository files, local Flutter-OH tool sources, sibling repositories, HTTP header checks against Oracle's CDN).
- **Date**: 2026-11-17

Legend:

- **[read]** = read directly from the cited file and line.
- **[http]** = observed with `curl -I` against the public URL on 2026-11-17.
- **[observed]** = observed on this Windows development machine. Not a repository fact.
- **[inferred]** = derived by reasoning or from general Xcode/Apple knowledge. Not proven by a run.

No build ran for this research. The host is Windows. Nothing outside this research directory was modified.

**Verification gap that matters**: the Oracle archives were not downloaded. Their SHA-256, internal layout and Mach-O minimum OS were **not** read. Only HTTP headers and the published MD5 sidecars were read. See "Unknowns".

---

## Findings

### Files found

| File path | Role |
|---|---|
| `macos/Runner.xcodeproj/project.pbxproj` | Runner target phases, deployment target, signing, script sandboxing |
| `macos/Runner/Configs/AppInfo.xcconfig` | `PRODUCT_NAME`, `PRODUCT_BUNDLE_IDENTIFIER` |
| `macos/Runner/Info.plist` | `LSMinimumSystemVersion = $(MACOSX_DEPLOYMENT_TARGET)` |
| `macos/Runner/Release.entitlements`, `DebugProfile.entitlements` | Runner sandbox and network entitlements |
| `native/mysql/macos/bundle.py` | Builds, relocates and signs the Oracle helper apps |
| `native/mysql/macos/fixup.cmake` | CMake BundleUtilities dependency fixup |
| `native/mysql/macos/Helper.entitlements` | Helper entitlements (`app-sandbox`, `inherit`) |
| `native/mysql/macos/README.md` | Input contract and deployment-target rule |
| `native/mysql/macos/test_bundle.py` | Portable unit tests for the packager |
| `native/mysql/desktop/CMakeLists.txt` | Bridge and launcher build; RapidJSON lookup |
| `native/apple/podspec.rb`, `native/{macos,ios}/qfli_sqlite_native.podspec` | SQLite FFI pod |
| `ios/Runner.xcodeproj/project.pbxproj` | iOS deployment target, bundle id, signing identity |
| `lib/local_mysql_runtime.dart`, `lib/mysql_database.dart`, `lib/sqlite_ffi.dart`, `lib/main.dart` | Per-platform engine selection |
| `.github/workflows/native-build.yml` | Existing pins (MySQL source URL and SHA-256, action SHAs) |
| `native/CI.md` | Existing Apple notes and Oracle URLs |
| `D:/MyNewProjects/qfli_dart/.github/workflows/apple-build.yml` | Sibling Apple workflow (stock Flutter) |
| `D:/MyNewProjects/qfli_lua/.github/workflows/apps.yml`, `tools/ci_app_build.py` | Sibling app workflow (Flutter-OH fork on every platform) |

---

### 1. How the Runner project invokes `bundle.py`

**Phase definition** [read] `macos/Runner.xcodeproj/project.pbxproj:295-306`:

```
A870F87D3067000100000001 /* Bundle Oracle MySQL */ = {
    isa = PBXShellScriptBuildPhase;
    alwaysOutOfDate = 1;
    inputPaths = ();
    outputPaths = ();
    shellPath = /bin/sh;
    shellScript = "/usr/bin/python3 \"$PROJECT_DIR/../native/mysql/macos/bundle.py\"\n";
};
```

- The script gets no arguments. Every input comes from the environment.
- No input or output paths are declared and `alwaysOutOfDate = 1`. The phase runs on every build.
- The phase belongs to the Runner target for every configuration (Debug, Profile, Release). No configuration condition exists.
- The interpreter is the fixed path `/usr/bin/python3`.

**Order** [read] `project.pbxproj:206-213`. Runner build phases in order:

1. Sources
2. Frameworks
3. Resources
4. `Bundle Framework` (copy files)
5. `Bundle Oracle MySQL` (line 211)
6. `ShellScript` (line 212; `macos_assemble.sh embed`, body at line 323)

Xcode signs the app product after the last build phase [inferred: standard Xcode behaviour]. `bundle.py` therefore signs the helpers before the outer signing step. `native/mysql/macos/README.md:3-6` states the same intent [read].

**Environment variables read by `bundle.py`** [read] `native/mysql/macos/bundle.py`:

| Variable | Line | Source | Default | Behaviour when missing or invalid |
|---|---|---|---|---|
| `TARGET_BUILD_DIR` | 287 | Xcode | none | `KeyError`, exit 1 |
| `CONTENTS_FOLDER_PATH` | 288 | Xcode | none | `KeyError`; also rejected when it resolves outside `TARGET_BUILD_DIR` (289-290) |
| `MACOSX_DEPLOYMENT_TARGET` | 291 | Xcode | none | `KeyError`; must match `\d+(\.\d+){0,2}` (38-41) |
| `ARCHS` | 293 | Xcode | none | Only `arm64` and `x86_64` accepted, else `Unsupported Xcode architectures` (294-295) |
| `EXPANDED_CODE_SIGN_IDENTITY` | 296 | Xcode | `-` (ad hoc) when unset or empty | none |
| `PRODUCT_BUNDLE_IDENTIFIER` | 297 | Xcode | none | `KeyError` |
| `DERIVED_FILE_DIR` | 298 | Xcode | none | `KeyError`; the directory is created |
| `QFLI_MYSQL_MACOS_ARM64` | 306-309 | caller | none | Required when `ARCHS` contains `arm64`: `Set QFLI_MYSQL_MACOS_ARM64 to the complete Oracle 8.4.6 macOS SDK.`; path must exist (`resolve(strict=True)`) |
| `QFLI_MYSQL_MACOS_X64` | 306-309 | caller | none | Required when `ARCHS` contains `x86_64`; same message with the X64 key |
| `QFLI_MYSQL_SOURCE` | 196 | caller | `<repo>/build/mysql-port/mysql-8.4.6` | CMake configure fails when RapidJSON is not found |

`root` is `Path(__file__).resolve().parents[3]`, the repository root (286) [read].

**External tools called by bare name** [read]: `cmake` (193, 197, 245), `lipo` (172, 178, 249, 251), `install_name_tool` (261, 263, 265), `codesign` (267-275). `README.md:6-7` requires Python 3.9+, CMake 3.20+ and Xcode command line tools.

**Failure behaviour** [read] `bundle.py:329-336`: `ValueError`, `KeyError`, `OSError` and `subprocess.CalledProcessError` print `Oracle macOS packaging failed: <error>` (plus the subprocess output) to stderr and call `sys.exit(1)`. The Xcode build fails. A non-darwin host raises at lines 284-285.

**No opt-out exists** [read]: no variable skips the phase. Every `flutter build macos` needs an Oracle SDK directory for each architecture in `ARCHS`.

**What `build_helper` does per architecture** [read] `bundle.py:183-280`:

1. Requires `include/mysql_version.h` with `#define MYSQL_SERVER_VERSION "8.4.6"` (185-188).
2. Requires `bin/mysqld`, `share`, `lib`, `LICENSE` (189-191).
3. Configures and builds `native/mysql/desktop` with `-DCMAKE_OSX_ARCHITECTURES`, `-DCMAKE_OSX_DEPLOYMENT_TARGET=<deployment>`, `-DQFLI_ORACLE_HOME=<sdk>`, `-DQFLI_MYSQL_SOURCE=...` (193-197).
4. Stages `QfliMySql-<abi>.app/Contents/{MacOS,Frameworks,PlugIns,Resources}` (198-202).
5. Copies `bin/mysqld`, the built `qfli_mysql_launcher` and `libqfli_mysql_bridge.dylib` (210-212).
6. Copies every Mach-O under `sdk/lib`: files under `lib/plugin` go to `PlugIns/`, all others go flat into `Frameworks/<basename>` (213-221). A repeated destination raises `Duplicate native destination` (170-171).
7. Copies `share`, `docs`, `licenses`, `LICENSE`, `README`, `runtime.json` when present (232-237).
8. Writes the helper `Info.plist` with `LSMinimumSystemVersion = <deployment>` (238-244).
9. Runs `cmake -P fixup.cmake` (245-246), thins fat files (248-253), rewrites dependencies to `@loader_path` and deletes RPATHs (254-265).
10. Validates the closure (266), signs dylibs and plugins, then executables, then the helper app (267-274), then runs `codesign --verify --deep --strict` (275).

**Outputs** [read] `bundle.py:300-325`:

- `Contents/Helpers/QfliMySql-arm64.app` and/or `Contents/Helpers/QfliMySql-x64.app`. Helpers for architectures that were not requested are removed (314-319).
- `Contents/Resources/qfli-mysql-runtime.json` with `{"format": 1, "helpers": [{architecture, oracleVersion, minimumMacOS, nativeInputs, files}]}`.

---

### 2. Do environment variables reach the script phase?

- `ENABLE_USER_SCRIPT_SANDBOXING = NO` in all three project-level configurations [read] `macos/Runner.xcodeproj/project.pbxproj:469, 545, 601`. The script can read the SDK directories outside the project and write into the app bundle.
- Xcode exports build settings (`TARGET_BUILD_DIR`, `ARCHS`, `MACOSX_DEPLOYMENT_TARGET`, …) to script phases [inferred: standard Xcode behaviour].
- `flutter build macos` starts `xcodebuild` as a child process through `/usr/bin/env xcrun xcodebuild …` and passes no environment filter [read] `D:/ProgramFiles/flutter_ohos/packages/flutter_tools/lib/src/macos/build_macos.dart:217-243`. Variables exported in the job environment reach `xcodebuild`.
- `xcodebuild` forwards its own process environment (for example `QFLI_MYSQL_MACOS_ARM64`, `PATH`) to script phases [inferred]. **Precedent** [read]: the sibling `qfli_dart` Runner project uses the same pattern (`bash "$PROJECT_DIR/../native/dart-sdk/bundle_macos.sh"` reading `QFLI_DART_SDK*` from the job environment, with `ENABLE_USER_SCRIPT_SANDBOXING = NO`), and its workflow runs `flutter build macos --release --no-pub` with those variables set only in the job environment (`D:/MyNewProjects/qfli_dart/.github/workflows/apple-build.yml:44-48, 126`). Whether that workflow passed on GitHub was not checked.
- Variables prefixed `FLUTTER_XCODE_` become `xcodebuild` command-line build settings [read] `packages/flutter_tools/lib/src/ios/xcodeproj.dart:347-365`, used at `lib/src/macos/build_macos.dart:242` and `lib/src/ios/mac.dart:524`. A command-line setting overrides the project and every target, Pods included [inferred: `xcodebuild` semantics].

---

### 3. Official Oracle inputs and the deployment target

**Availability** [http] on 2026-11-17:

| URL | Status | Content-Length | Last-Modified | Published MD5 (`.md5` sidecar) |
|---|---|---|---|---|
| `https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-macos15-arm64.tar.gz` | 200 | 166683072 | Thu, 10 Jul 2025 15:17:19 GMT | `f297e6f92c9c2d8df7e6ee437639286a` |
| `https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-macos15-x86_64.tar.gz` | 200 | 171124041 | Thu, 10 Jul 2025 15:20:54 GMT | `e48f65c6d56e5b42efd1867d3097a58d` |
| `https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6.tar.gz` (source) | 200 | 479211975 | not recorded | `33a1d8f60875f1f28cc7551015082c63` |

- Each binary archive has a `.tar.gz.asc` PGP signature (200, 833 bytes for arm64) [http].
- No `.sha256` sidecar exists (404) [http]. Oracle publishes MD5 and PGP only for these files.
- The MD5 equals the ETag prefix for the arm64 archive [http].
- `https://dev.mysql.com/get/Downloads/MySQL-8.4/mysql-8.4.6-macos15-arm64.tar.gz` answers 302 to the CDN archive URL [http].
- `mysql-8.4.6-macos15-arm64.dmg` also exists (200, 610415655 bytes) [http].
- The source archive SHA-256 is already pinned in this repository: `a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7` [read] `.github/workflows/native-build.yml:28`.

**Older-macOS 8.4.6 builds** [http]: `mysql-8.4.6-macos14-{arm64,x86_64}.tar.gz` and `mysql-8.4.6-macos13-{arm64,x86_64}.tar.gz` all return 404 at the same archive path. No official 8.4.6 archive for an older macOS was found under those names. Other names were not probed.

**SHA-256 of the binary archives**: not computed. The archives were not downloaded in this session. PRD R7 needs a pinned SHA-256, so someone must compute it once from a download whose MD5 and PGP signature match.

**Minimum macOS encoded in the binaries**: **not read**. The file name says `macos15`. Oracle builds each archive on the named macOS release, so a minimum of 15.0 is likely [inferred]. The real `LC_BUILD_VERSION` `minos` value must be read from the Mach-O files.

**Runner deployment target** [read]: `MACOSX_DEPLOYMENT_TARGET = 10.15` at `macos/Runner.xcodeproj/project.pbxproj:477` (Profile), `559` (Debug), `609` (Release). It is set at project level only. `macos/Runner/Info.plist:23-24` uses `LSMinimumSystemVersion = $(MACOSX_DEPLOYMENT_TARGET)`.

**The exact check** [read] `native/mysql/macos/bundle.py:101-111`:

```python
def validate_target(path: Path, architecture: str, deployment: str) -> dict:
    info = read_macho(path)
    if info["cpu"] != ARCHITECTURES[architecture][0]:
        raise ValueError(f"Wrong architecture for {architecture}: {path}")
    if not info["platforms"] or any(item != 1 for item in info["platforms"]):
        raise ValueError(f"Not a macOS native input: {path}")
    if any(item > version(deployment) for item in info["minimums"]):
        raise ValueError(f"Native input requires a newer OS than macOS {deployment}: {path}")
    if info["kind"] not in {2, 6, 8}:
        raise ValueError(f"Unsupported Mach-O file type: {path}")
    return info
```

- `minimums` come from `LC_BUILD_VERSION` (0x32) and the `LC_VERSION_MIN_*` commands (81-93).
- The check runs for every copied native file (`copy_native`, line 180), again after fixup (255) and in `validate_closure` (155).
- The first file checked is `bin/mysqld` (210).
- `test_bundle.py:58-61` asserts that a minimum of 14.0 against deployment `10.15` raises `newer OS` [read].

**Consequence** [inferred from the code above]: if any Oracle Mach-O file has `minos` above 10.15, the build exits 1 with `Native input requires a newer OS than macOS 10.15: <path>`.

**What would have to change for the build to pass**: `MACOSX_DEPLOYMENT_TARGET` as seen by the script must be at least the highest `minos` among the Oracle files. Two mechanisms exist:

1. Edit the three project-level values in `project.pbxproj` (477, 559, 609). `native/mysql/macos/README.md:29-32` describes this route [read].
2. Export `FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET=<value>` in the CI job. Flutter passes it to `xcodebuild` as `MACOSX_DEPLOYMENT_TARGET=<value>` [read: `xcodeproj.dart:347-365`]. The sibling `qfli_lua` does this with `11.0` [read] `D:/MyNewProjects/qfli_lua/tools/ci_app_build.py:592-594`. No tracked file changes.

Either route raises these values to the same number [read + inferred]:

- `LSMinimumSystemVersion` of the app (`Info.plist:23-24`).
- `LSMinimumSystemVersion` of each helper (`bundle.py:242`).
- `minimumMacOS` in `qfli-mysql-runtime.json` (`bundle.py:277`).
- The deployment target of the Runner binary, the bridge, the launcher and the pod.

**Is it a product decision?** Yes. The app would declare a higher minimum macOS than 10.15 (likely 15.0). The repository states the rule three times [read]:

- `native/mysql/macos/README.md:32`: "The packager rejects incompatible inputs and never silently raises the target."
- `native/CI.md:104-105`: "do not silently raise app compatibility."
- `.trellis/spec/backend/mysql-desktop-runtime.md:78-96`: "Reject SDKs requiring a newer OS than Runner's declared target; do not silently change deployment settings."

The PRD lists "the macOS deployment target versus the official Oracle package minimum OS" as an open question [read] `prd.md:96-98`.

---

### 4. What `QFLI_MYSQL_SOURCE` must provide

- The only consumer is `native/mysql/desktop/CMakeLists.txt:9-10` [read]:

  ```cmake
  find_path(RAPIDJSON_INCLUDE_DIR rapidjson/document.h
    HINTS "${QFLI_MYSQL_SOURCE}/extra/rapidjson/include" REQUIRED)
  ```

- The directory must contain `extra/rapidjson/include/rapidjson/document.h`.
- The plain Oracle 8.4.6 source tree has that path [observed]: `build/mysql-port/mysql-8.4.6/extra/rapidjson/include/rapidjson/document.h` exists locally in the extracted source.
- The plain source tarball (`mysql-8.4.6.tar.gz`, SHA-256 already pinned at `native-build.yml:28`) is therefore sufficient once extracted. Its top-level directory name is `mysql-8.4.6` [inferred from the local tree name].
- Only the `extra/rapidjson/include` subtree is used [read]. A partial extraction of that subtree satisfies CMake [inferred].
- `find_path` uses `HINTS`, not `NO_DEFAULT_PATH`, for RapidJSON. A system RapidJSON could satisfy it when the hint is absent [read; effect inferred].
- On Apple, the Oracle headers and client library come from the SDK, not from the source tree [read] `CMakeLists.txt:11-14`: `mysql.h` under `<sdk>/include` and a library named `libmysql` or `mysqlclient` under `<sdk>/lib`, both `NO_DEFAULT_PATH REQUIRED`.

---

### 5. Single architecture per runner, and ad hoc signing

**Architecture selection**

- `bundle.py` handles each entry of `ARCHS` separately and needs an SDK only for requested entries [read] `bundle.py:293-313`, `README.md:24`.
- Release has no `ONLY_ACTIVE_ARCH`; only Debug sets it (`project.pbxproj:561`) [read]. A Release build is universal by default, and Flutter uses the generic macOS destination for release [read] `build_macos.dart:202-209`. A default Release build would therefore need **both** SDKs.
- `FLUTTER_XCODE_ARCHS=<arch>` and `FLUTTER_XCODE_ONLY_ACTIVE_ARCH=YES` become `ARCHS=<arch> ONLY_ACTIVE_ARCH=YES` on the `xcodebuild` command line [read: `xcodeproj.dart:347-365`].
- Flutter's assemble step maps `ARCHS` to `-dDarwinArchs` [read] `packages/flutter_tools/bin/xcode_backend.dart:638-663`, and thins `FlutterMacOS.framework` to those architectures [read] `lib/src/build_system/targets/macos.dart:60-82`.
- Both sibling workflows build one architecture per runner this way [read] `qfli_dart/.github/workflows/apple-build.yml:44-45`, `qfli_lua/tools/ci_app_build.py:592`.

**Ad hoc signing**

- Project level: `CODE_SIGN_IDENTITY = "-"` [read] `project.pbxproj:463, 539, 595`.
- Runner target: `CODE_SIGN_STYLE = Automatic` (492, 624, 644), `PROVISIONING_PROFILE_SPECIFIER = ""` (499, 631, 651), no `DEVELOPMENT_TEAM`, no `ENABLE_HARDENED_RUNTIME` [read].
- Runner entitlements: `Runner/Release.entitlements` in Release (643) with `com.apple.security.app-sandbox`, `network.server`, `network.client` [read]. Debug and Profile use `DebugProfile.entitlements`, which adds `cs.allow-jit`.
- Target attribute `com.apple.Sandbox enabled = 1` (243-247) [read].
- `bundle.py` uses `EXPANDED_CODE_SIGN_IDENTITY`, falling back to `-` [read] line 296. With `-` it runs `codesign --force --sign -` without `--options runtime --timestamp` (267-269).
- Helper executables and the helper app are signed with `native/mysql/macos/Helper.entitlements` (`com.apple.security.app-sandbox` and `com.apple.security.inherit`) [read] `bundle.py:270-274`.
- Xcode signs the outer app after the helpers exist. `Contents/Helpers` is a nested-code location, so the outer signature records the helper signatures [inferred: Apple code-signing rules].
- Siblings also set `FLUTTER_XCODE_CODE_SIGN_IDENTITY=-`, `FLUTTER_XCODE_CODE_SIGN_STYLE=Manual` and an empty `FLUTTER_XCODE_DEVELOPMENT_TEAM` (qfli_dart) or `FLUTTER_XCODE_CODE_SIGNING_REQUIRED=YES` (qfli_lua) [read].

**Flutter's CI sandbox switch** [read]: `flutter build macos` replaces `CODE_SIGN_ENTITLEMENTS` with a copy that sets `com.apple.security.app-sandbox` to false when `usingCISystem` is true (`build_macos.dart:184-193, 236-237`). `usingCISystem` is true only for the global `--ci` flag or `LUCI_CI=True` (`lib/src/runner/flutter_command.dart:451-458`). GitHub Actions sets neither by default [inferred]. A plain `flutter build macos --release` keeps the Runner sandbox entitlement. Passing `--ci` would remove it while the helpers keep `app-sandbox` plus `inherit`.

---

### 6. Product name, bundle path, bundle id, files to assert

- `PRODUCT_NAME = QFLISQLab` [read] `macos/Runner/Configs/AppInfo.xcconfig:8`.
- `PRODUCT_BUNDLE_IDENTIFIER = com.azurekiln.qfli.sqlab` [read] `AppInfo.xcconfig:11`.
- Expected bundle: `build/macos/Build/Products/Release/QFLISQLab.app` [inferred from `SYMROOT` at `build_macos.dart:233` plus the product name].
- Stale names remain in the project and scheme [read]: `qfli_c.app` as product reference (`project.pbxproj:221`), in `TEST_HOST` (404, 418, 432) and as `BuildableName` in `macos/Runner.xcodeproj/xcshareddata/xcschemes/Runner.xcscheme:18, 34, 69, 86`. The built product name comes from the xcconfig [inferred].
- Helper bundle ids: `com.azurekiln.qfli.sqlab.mysql.arm64` and `com.azurekiln.qfli.sqlab.mysql.x64` [read] `bundle.py:239`.

Files a CI inspection can assert (`<abi>` is `arm64` or `x64`; `<arch>` is `arm64` or `x86_64`):

| Path under `QFLISQLab.app/Contents/` | Source |
|---|---|
| `MacOS/QFLISQLab` | product name [inferred] |
| `Info.plist` (`CFBundleIdentifier`, `LSMinimumSystemVersion`) | `Info.plist:23-24` [read] |
| `Frameworks/FlutterMacOS.framework/FlutterMacOS` | Flutter embed [inferred] |
| `Frameworks/App.framework/App` | Flutter embed [inferred] |
| `Helpers/QfliMySql-<abi>.app/Contents/Info.plist` | `bundle.py:238-244` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/MacOS/mysqld` | `bundle.py:210` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/MacOS/qfli_mysql_launcher` | `bundle.py:211` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/Frameworks/libqfli_mysql_bridge.dylib` | `bundle.py:212` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/Frameworks/<Oracle dylibs>` | `bundle.py:216-221` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/PlugIns/` | `bundle.py:214-231` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/Resources/share/` | `bundle.py:232-234` [read] |
| `Helpers/QfliMySql-<abi>.app/Contents/Resources/LICENSE` | `bundle.py:235-237` [read] |
| `Resources/qfli-mysql-runtime.json` | `bundle.py:322-325` [read] |
| absence of the helper for the other ABI | `bundle.py:314-319` [read] |

The Dart runtime resolves exactly these paths at run time [read] `lib/local_mysql_runtime.dart:429-491`: `<app>/Contents/Helpers/QfliMySql-<abi>.app/Contents/` with `Resources`, `MacOS/mysqld`, `PlugIns`, `MacOS/qfli_mysql_launcher`, `Frameworks/libqfli_mysql_bridge.dylib`. The ABI is `arm64` when `Abi.current() == Abi.macosArm64`, otherwise `x64`.

---

### 7. CocoaPods

- No `macos/Podfile`, `ios/Podfile` or `Podfile.lock` is tracked [observed: `git ls-files`]. `**/Pods/` is ignored (`macos/.gitignore:3`, `ios/.gitignore:13`) [read].
- Both workspaces reference only `Runner.xcodeproj` [read] `macos/Runner.xcworkspace/contents.xcworkspacedata`, `ios/Runner.xcworkspace/contents.xcworkspacedata`.
- `macos/Flutter/Flutter-Release.xcconfig` and `Flutter-Debug.xcconfig` contain only `#include "ephemeral/Flutter-Generated.xcconfig"` [read]. No Pods include is tracked.
- When no Podfile exists, the Flutter tool copies its template and adds the Pods `#include?` lines to the Flutter xcconfig files [read] `packages/flutter_tools/lib/src/macos/cocoapods.dart:246-303`. The CI checkout gets a generated Podfile and edited xcconfig files during the build.
- Templates [read] `packages/flutter_tools/templates/cocoapods/`: `Podfile-macos` starts with `platform :osx, '10.15'`, uses `use_frameworks!` and `flutter_install_all_macos_pods`. `Podfile-ios` has `# platform :ios, '12.0'` commented out, `use_frameworks!` and `use_modular_headers!`.
- Swift Package Manager integration is off [observed] `.flutter-plugins-dependencies`: `swift_package_manager_enabled: {ios: false, macos: false}`. The feature is not enabled by default in this tool [read] `lib/src/features.dart:229-236`.

Pods involved [observed in `.flutter-plugins-dependencies`; read in `macos/Flutter/GeneratedPluginRegistrant.swift`]:

| Platform | Pods |
|---|---|
| macOS | `FlutterMacOS`, `file_selector_macos` 0.9.4+3, `path_provider_foundation` 2.4.1, `qfli_sqlite_native` (path `native/`) |
| iOS | `Flutter`, `file_selector_ios` 0.5.3+1, `path_provider_foundation` 2.4.1, `qfli_sqlite_native`, `integration_test` (dev dependency) |

All of these are local path pods from the pub cache or the repository [inferred]. `qfli_studio_core` contributes a native build only on Android [observed].

`qfli_sqlite_native` constraints [read] `native/apple/podspec.rb`:

- At podspec evaluation it copies `third_party/sqlite/sqlite3.c`, `sqlite3.h`, `src/qfli_sql_bridge.c`, `qfli_sql_bridge.h` into `<pod dir>/Classes/build/sqlite/` (6-15). A missing source raises `Missing retained SQLite source`. All four sources are tracked [observed]. `**/Classes/build/` is ignored (`native/.gitignore:3`).
- `static_framework = true` (25), `libraries = 'm'` (26).
- Defines `SQLITE_THREADSAFE=1 SQLITE_DEFAULT_MEMSTATUS=0 SQLITE_DQS=0 SQLITE_OMIT_LOAD_EXTENSION` (31).
- Adds `-Wl,-u,_<symbol>` for 18 symbols to the app target's `OTHER_LDFLAGS` (34-41).
- iOS: `dependency 'Flutter'`, `platform = :ios, '13.0'` (42-44). macOS: `dependency 'FlutterMacOS'`, `platform = :osx, '10.15'` (45-47).
- Dart loads SQLite with `DynamicLibrary.process()` on iOS and macOS [read] `lib/sqlite_ffi.dart:146`.

---

### 8. What `flutter build ipa --release --no-codesign` needs, and engine selection

**iOS project facts** [read] `ios/Runner.xcodeproj/project.pbxproj`:

- `IPHONEOS_DEPLOYMENT_TARGET = 13.0` (353, 479, 530).
- `PRODUCT_BUNDLE_IDENTIFIER = com.azurekiln.qfli.sqlab` (375, 554, 576).
- `PRODUCT_NAME = "$(TARGET_NAME)"`, so the app is `Runner.app`.
- `"CODE_SIGN_IDENTITY[sdk=iphoneos*]" = "iPhone Developer"` (339, 459, 516). No `DEVELOPMENT_TEAM`.
- `ENABLE_USER_SCRIPT_SANDBOXING = NO` (344, 464, 521), `ENABLE_BITCODE = NO` (369, 548, 570).
- `SUPPORTED_PLATFORMS = iphoneos` (356, 533), `TARGETED_DEVICE_FAMILY = "1,2"`.
- Shell phases: `Run Script` (257, `xcode_backend.sh build`) and `Thin Binary` (242, `xcode_backend.sh embed_and_thin`). **No MySQL phase exists on iOS.**
- `ios/Runner/Info.plist`: `CFBundleDisplayName` `QFLISQLab` (10), `CFBundleName` `qfli_sql` (18).
- `ios/Runner/AppDelegate.swift` uses `FlutterImplicitEngineDelegate` and `FlutterSceneDelegate` [read]. These APIs need a recent Flutter iOS embedder [inferred].

**Inputs the iOS build needs**:

- The app checkout and `../qfli_studio_core` (path dependency, `pubspec.yaml`) [read].
- A Flutter SDK that compiles this code (see "Flutter SDK" below), with `flutter precache --ios`.
- Xcode with the iOS device SDK, and CocoaPods [inferred].
- The tracked SQLite sources for the pod (question 7).
- **No Oracle input.** No signing certificate or profile: `--no-codesign` passes `CODE_SIGNING_ALLOWED=NO`, `CODE_SIGNING_REQUIRED=NO` [read] `packages/flutter_tools/lib/src/ios/mac.dart:437-442`.

**How Dart selects the engine per platform** [read]:

- `lib/local_mysql_runtime.dart:26-30`: `supported => Platform.isAndroid || Platform.isWindows || Platform.isLinux || Platform.isMacOS`. iOS is excluded.
- `lib/mysql_database.dart:17-30`: with no explicit channel and `LocalMySqlRuntime.supported`, the FFI runtime is used. Otherwise the code calls `mysqlNativeChannel.invokeMethod` (the OHOS path). A `MissingPluginException` maps to "当前设备无法连接 Oracle MySQL 引擎。" (43-44, 70-71).
- `lib/sqlite_ffi.dart:66-70`: SQLite support includes iOS.
- Result: iOS compiles the same Dart code and needs no MySQL input. MySQL is unavailable at run time on iOS. `native/CI.md:90-91` says the same: "There is no iOS Oracle MySQL server host in this project."

**Flutter SDK** (affects both Apple jobs):

- `lib/main.dart:49` uses `TargetPlatform.ohos` [read]. `test/startup_test.dart:93` uses it too. `qfli_studio_core` uses it in 22 files [observed in the local core checkout].
- Stock Flutter has no `TargetPlatform.ohos` [inferred; `qfli_dart/tool/ci/prepare_core.py:46-49` tests for exactly this enum entry to tell the SDKs apart].
- Sibling `qfli_dart` builds Apple targets with stock Flutter 3.41.9 (`00b0c91f06209d9e4a41f71b7a512d6eb3b9c694`) plus a core patch (`tool/ci/prepare_core.py`, `stock-flutter-core.patch`) [read]. That patch covers the core only. `qfli_sql`'s own `lib/main.dart:49` would still fail on stock Flutter [inferred].
- Sibling `qfli_lua` builds every platform, macOS and iOS included, with the Flutter-OH fork: `https://gitcode.com/CPF-Flutter/flutter_flutter.git`, tag `3.41.9+ohos-1.0.2`, commit `62357a93d653bf844f730bb1f4b7cc9e2139d14e`, engine `42d3d75a56efe1a2e9902f52dc8006099c45d937` [read] `qfli_lua/tools/ci_app_build.py:25-30`. It also writes `packages/flutter_tools/pubspec_overrides.yaml` and runs `flutter config --no-enable-ohos` on non-OHOS jobs (212-224).
- The local SDK at `D:/ProgramFiles/flutter_ohos` reports engine `42d3d75a56efe1a2e9902f52dc8006099c45d937`, Dart 3.11.5 [observed] `bin/cache/flutter.version.json`. The tool sources cited in this file come from that SDK.
- `pubspec.yaml` requires `sdk: ^3.11.5` [read].
- The PRD lists "Flutter SDK strategy" as an open question and excludes changes to application behaviour and to `qfli_studio_core` [read] `prd.md:92-98`.

---

### 9. Expected iOS output and an unsigned `.ipa`

- With `--no-codesign`, `flutter build ipa` builds the archive and then stops [read] `packages/flutter_tools/lib/src/commands/build_ios.dart:512-515`:

  ```dart
  if (!shouldCodesign) {
    globals.printStatus('Codesigning disabled with --no-codesign, skipping IPA.');
    return xcarchiveResult;
  }
  ```

- Expected output: `build/ios/archive/Runner.xcarchive`, with the app at `Products/Applications/Runner.app` [read as asserted by `qfli_dart/.github/workflows/apple-build.yml:238-244`; path itself inferred for this repository].
- Flutter produces **no `.ipa`** in this mode [read].
- An "unsigned IPA" can be produced mechanically: copy `Runner.app` into a `Payload/` directory and zip it. Sibling `qfli_dart` does this [read] `D:/MyNewProjects/qfli_dart/tool/ci/package_installer.py:376-386`, and verifies that the result has no `_CodeSignature/CodeResources` and no `embedded.mobileprovision` (389-413). It records `installVerified: False`.
- **Such a file is not installable.** iOS refuses to install an app without a valid Apple signature and provisioning profile. Neither the xcarchive nor a Payload zip can be installed on a device or submitted to a store until someone signs it with an Apple developer identity [inferred: iOS platform rule].
- Sibling wording [read] `apple-build.yml:251`: "Unsigned Xcode archive. Requires Apple signing before device installation. This is not an installable IPA."
- PRD position [read] `prd.md:45-46, 87`: R3 asks for "an unsigned Xcode archive" and a statement that it "contains SQLite only and is not installable without signing". "IPA export" is out of scope.

---

### Sibling reuse notes

| Sibling element | Location | Relevance here |
|---|---|---|
| Matrix `macos-15`/arm64 and `macos-15-intel`/x86_64 with `FLUTTER_XCODE_ARCHS`, `ONLY_ACTIVE_ARCH`, ad hoc identity | `qfli_dart/.github/workflows/apple-build.yml:26-48` | Same runner pair and signing state |
| `test "$(uname -m)" = "$FLUTTER_XCODE_ARCHS"` | `apple-build.yml:72` | Confirms the runner architecture |
| Side-by-side checkout: app, `azurekiln2333/qflistudio-core` at `573d1b6eecf1c2b392ad753264a5a09f62f8335e` into `qfli_studio_core/` | `apple-build.yml:50-60` | Same path dependency layout |
| Verify, `tar -czf`, re-extract, re-verify signature, `shasum -a 256`, `SIGNING.txt`, `provenance.json` | `apple-build.yml:127-160` | Matches PRD R8 |
| iOS archive assertions and `ditto -c -k --sequesterRsrc --keepParent` | `apple-build.yml:236-251` | Matches PRD R3 |
| Flutter-OH fork setup, pinned tag/commit/engine, tooling overrides, storage URLs | `qfli_lua/tools/ci_app_build.py:25-30, 117-123, 198-246` | Needed if the fork is the chosen SDK |
| `FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET` override | `qfli_lua/tools/ci_app_build.py:594` | Mechanism for question 3 |
| `inspect_desktop` (Info.plist, framework and Runner architectures, `codesign --verify --deep --strict`) | `qfli_lua/tools/ci_app_build.py:468-505` | Inspection pattern |
| `archive_directory` keeps symlinks and modes in tar.gz | `qfli_lua/tools/ci_app_build.py:508-511` | Packaging pattern |
| Action pins `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1), `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2) | `qfli_sql/.github/workflows/native-build.yml:40, 53` | Already used in this repository |

`qfli_lua` runs macOS arm64 on `macos-26` and both macOS x86_64 and iOS on `macos-15-intel` [read] `qfli_lua/.github/workflows/apps.yml:59-62`.

### Related specs

- `.trellis/spec/backend/mysql-desktop-runtime.md` lines 9-12, 78-96, 110-112: macOS packaging contract; Apple functionality is unverified; do not change deployment settings silently; do not disable library validation.
- `.trellis/spec/backend/native-ci.md`: the PRD (R12) names it as the spec to update.
- `native/mysql/macos/README.md`, `native/CI.md:85-105`.

---

## CI step sketch

These commands are a sketch built from the findings. No command here ran. `<...>` marks a value that this research could not determine.

### Common to both Apple jobs

```bash
# Layout: $GITHUB_WORKSPACE/qfli_sql and $GITHUB_WORKSPACE/qfli_studio_core side by side.
# actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 with path: qfli_sql
# actions/checkout (same pin) with repository: azurekiln2333/qflistudio-core,
#   ref: 573d1b6eecf1c2b392ad753264a5a09f62f8335e, path: qfli_studio_core

# Flutter SDK: source and revision are an open decision (see question 8).
# With the Flutter-OH fork, follow qfli_lua/tools/ci_app_build.py:198-246.
flutter config --no-analytics --no-enable-ohos
flutter --version --machine > "$RUNNER_TEMP/flutter-version.json"
```

### macOS (`macos-15` with `arch=arm64`, `macos-15-intel` with `arch=x86_64`)

```bash
set -euo pipefail
# Matrix: arch=arm64 abi=arm64 KEY=QFLI_MYSQL_MACOS_ARM64
#         arch=x86_64 abi=x64  KEY=QFLI_MYSQL_MACOS_X64
test "$(uname -m)" = "$ARCH"
xcodebuild -version; cmake --version; /usr/bin/python3 --version; pod --version

# 1. Oracle binary distribution. Hash before extraction.
mkdir -p "$RUNNER_TEMP/oracle-archive" "$RUNNER_TEMP/oracle-sdk"
url="https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-macos15-$ARCH.tar.gz"
curl --fail --location --retry 3 "$url" -o "$RUNNER_TEMP/oracle-archive/mysql.tar.gz"
echo "<ORACLE_SHA256_FOR_ARCH>  $RUNNER_TEMP/oracle-archive/mysql.tar.gz" | shasum -a 256 --check
# Published MD5: arm64 f297e6f92c9c2d8df7e6ee437639286a, x86_64 e48f65c6d56e5b42efd1867d3097a58d
test "$(md5 -q "$RUNNER_TEMP/oracle-archive/mysql.tar.gz")" = "<ORACLE_MD5_FOR_ARCH>"
tar -xzf "$RUNNER_TEMP/oracle-archive/mysql.tar.gz" -C "$RUNNER_TEMP/oracle-sdk" --strip-components=1
sdk="$RUNNER_TEMP/oracle-sdk"
test -f "$sdk/bin/mysqld" && test -d "$sdk/lib" && test -d "$sdk/share" && test -f "$sdk/LICENSE"
grep -E '#\s*define\s+MYSQL_SERVER_VERSION\s+"8\.4\.6"' "$sdk/include/mysql_version.h"
lipo "$sdk/bin/mysqld" -verify_arch "$ARCH"

# 2. Read the encoded minimum macOS and record it in the log.
xcrun vtool -show-build "$sdk/bin/mysqld" | tee "$RUNNER_TEMP/logs/mysqld-build-version.txt"

# 3. Pinned source tree for RapidJSON (same pin as native-build.yml:28-30).
mkdir -p "$RUNNER_TEMP/mysql-source-archive" "$RUNNER_TEMP/mysql-source"
curl --fail --location --retry 3 https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6.tar.gz \
  -o "$RUNNER_TEMP/mysql-source-archive/mysql-8.4.6.tar.gz"
echo "a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7  $RUNNER_TEMP/mysql-source-archive/mysql-8.4.6.tar.gz" | shasum -a 256 --check
tar -xzf "$RUNNER_TEMP/mysql-source-archive/mysql-8.4.6.tar.gz" -C "$RUNNER_TEMP/mysql-source" \
  mysql-8.4.6/extra/rapidjson/include
test -f "$RUNNER_TEMP/mysql-source/mysql-8.4.6/extra/rapidjson/include/rapidjson/document.h"

# 4. Environment read by bundle.py and by the Flutter tool.
export "$KEY=$sdk"                                   # QFLI_MYSQL_MACOS_ARM64 or QFLI_MYSQL_MACOS_X64
export QFLI_MYSQL_SOURCE="$RUNNER_TEMP/mysql-source/mysql-8.4.6"
export FLUTTER_XCODE_ARCHS="$ARCH"
export FLUTTER_XCODE_ONLY_ACTIVE_ARCH=YES
export FLUTTER_XCODE_CODE_SIGN_IDENTITY=-
export FLUTTER_XCODE_CODE_SIGN_STYLE=Manual
export FLUTTER_XCODE_DEVELOPMENT_TEAM=
# Only after the product owner accepts the higher minimum macOS (question 3):
export FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET="<ACCEPTED_MINIMUM_MACOS>"

# 5. Portable packager tests, then the build. Do not pass --ci (question 5).
cd "$GITHUB_WORKSPACE/qfli_sql"
python3 -m unittest discover -s native/mysql/macos -p test_bundle.py -v
flutter config --enable-macos-desktop
flutter precache --macos
flutter pub get
flutter build macos --release --no-pub 2>&1 | tee "$RUNNER_TEMP/logs/build-macos.log"

# 6. Inspection before upload.
app=build/macos/Build/Products/Release/QFLISQLab.app
helper="$app/Contents/Helpers/QfliMySql-$ABI.app/Contents"
test -d "$app"
lipo "$app/Contents/MacOS/QFLISQLab" -verify_arch "$ARCH"
test "$(lipo -archs "$app/Contents/MacOS/QFLISQLab")" = "$ARCH"
lipo "$app/Contents/Frameworks/FlutterMacOS.framework/FlutterMacOS" -verify_arch "$ARCH"
lipo "$app/Contents/Frameworks/App.framework/App" -verify_arch "$ARCH"
for file in MacOS/mysqld MacOS/qfli_mysql_launcher Frameworks/libqfli_mysql_bridge.dylib; do
  lipo "$helper/$file" -verify_arch "$ARCH"
done
test -d "$helper/PlugIns" && test -d "$helper/Resources/share" && test -f "$helper/Resources/LICENSE"
test -f "$app/Contents/Resources/qfli-mysql-runtime.json"
other=$([ "$ABI" = arm64 ] && echo x64 || echo arm64)
test ! -e "$app/Contents/Helpers/QfliMySql-$other.app"
/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$app/Contents/Info.plist"     # com.azurekiln.qfli.sqlab
/usr/libexec/PlistBuddy -c 'Print :LSMinimumSystemVersion' "$app/Contents/Info.plist"
codesign --verify --deep --strict --verbose=2 "$app"
codesign --display --verbose=4 "$app"
codesign --display --entitlements - "$app"
codesign --display --entitlements - "$app/Contents/Helpers/QfliMySql-$ABI.app"

# 7. Package. tar keeps symlinks and modes. Verify the signature after a round trip.
mkdir -p dist/app
tar -czf "dist/app/QFLISQLab-macos-$ARCH.tar.gz" -C "$(dirname "$app")" "$(basename "$app")"
check="$(mktemp -d "$RUNNER_TEMP/macos-archive.XXXXXX")"
tar -xzf "dist/app/QFLISQLab-macos-$ARCH.tar.gz" -C "$check"
codesign --verify --deep --strict --verbose=2 "$check/QFLISQLab.app"
(cd dist/app && shasum -a 256 "QFLISQLab-macos-$ARCH.tar.gz" > SHA256SUMS)
printf 'Ad hoc signed test application. Not notarized. Application runtime not verified.\n' > dist/app/SIGNING.txt
```

### iOS (`macos-15`)

```bash
set -euo pipefail
xcodebuild -version; pod --version
cd "$GITHUB_WORKSPACE/qfli_sql"
flutter precache --ios
flutter pub get
flutter build ipa --release --no-codesign --no-pub 2>&1 | tee "$RUNNER_TEMP/logs/build-ios.log"

archive=build/ios/archive/Runner.xcarchive
app="$archive/Products/Applications/Runner.app"
test -d "$app/Frameworks/App.framework"
test -d "$app/Frameworks/Flutter.framework"
lipo "$app/Runner" -verify_arch arm64
lipo "$app/Frameworks/App.framework/App" -verify_arch arm64
lipo "$app/Frameworks/Flutter.framework/Flutter" -verify_arch arm64
/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$app/Info.plist"   # com.azurekiln.qfli.sqlab
test ! -e "$app/_CodeSignature" && test ! -e "$app/embedded.mobileprovision"
# SQLite is linked statically into Runner through the pod (lib/sqlite_ffi.dart:146).
nm -gU "$app/Runner" | grep -E ' _(qfli_sql_execute|sqlite3_open_v2)$'

mkdir -p dist/app
ditto -c -k --sequesterRsrc --keepParent "$archive" dist/app/QFLISQLab-ios-arm64-unsigned.xcarchive.zip
(cd dist/app && shasum -a 256 QFLISQLab-ios-arm64-unsigned.xcarchive.zip > SHA256SUMS)
printf 'Unsigned Xcode archive. SQLite only; no Oracle MySQL host on iOS. Requires Apple signing before device installation. This is not an installable IPA.\n' > dist/app/SIGNING.txt
```

---

## Unknowns / must be proven by a real run

Oracle inputs

1. **Minimum macOS in the Oracle Mach-O files.** Not read. It decides whether the build fails at `bundle.py:107-108` with deployment `10.15`, and which value the app must declare. `xcrun vtool -show-build` on `bin/mysqld` and on each file under `lib/` answers it.
2. **SHA-256 of both binary archives.** Not computed. Oracle publishes MD5 and a PGP signature only.
3. **Archive layout.** Not read: top-level directory name, `include/mysql_version.h` content, `include/mysql.h`, the client library name under `lib/` (`libmysqlclient*.dylib`), `lib/plugin`, `lib/private`, `share`, `LICENSE`.
4. **Basename collisions.** `bundle.py:216-221` copies every non-plugin Mach-O under `lib/` flat into `Frameworks/`. Whether two Oracle files share a basename (which raises `Duplicate native destination`) is unknown.
5. **Relocation of Oracle's signed binaries.** Whether `fixup_bundle` and `install_name_tool` succeed on every Oracle file, and whether `fixup.cmake:19-26` finds every dependency inside the SDK, is unknown.
6. **Link step.** `native/mysql/desktop/CMakeLists.txt:50` uses `-Wall -Wextra -Werror`. Whether the bridge compiles and links cleanly against the Oracle headers and client library on Apple clang is unknown. `README.md:81` records no Apple build evidence.

Runner environment

7. **`cmake` on `PATH` inside the script phase.** `bundle.py` calls bare `cmake`. Whether `xcodebuild` keeps the Homebrew directory (`/opt/homebrew/bin` on arm64, `/usr/local/bin` on Intel) on `PATH` for script phases, and whether both runner images preinstall CMake 3.20+, was not verified.
8. **`/usr/bin/python3` version.** `bundle.py` needs Python 3.9+ (`Path.is_relative_to`). The version behind `/usr/bin/python3` on both runner images was not verified.
9. **Forwarding of `QFLI_MYSQL_*` to the script phase.** Inferred from Xcode behaviour and the `qfli_dart` precedent. Not proven for this project.
10. **Xcode version and CocoaPods on `macos-15` and `macos-15-intel`.** Not verified. Whether `macos-15-intel` stays available for the task's lifetime was not checked.

Signing

11. **Ad hoc signing end to end.** Whether Xcode signs the outer app with `Release.entitlements` under identity `-`, and whether `codesign --verify --deep --strict` passes on the app with nested helpers under `Contents/Helpers`, is unproven.
12. **Value of `EXPANDED_CODE_SIGN_IDENTITY` under ad hoc signing.** `bundle.py:296` handles both `-` and empty. The actual value was not observed.
13. **Sandbox behaviour.** A successful build and signature check say nothing about whether the sandboxed app can start the helper. The spec forbids reporting Apple functionality as verified (`mysql-desktop-runtime.md:9-12`).

Flutter and CocoaPods

14. **Flutter SDK choice.** Whether the Flutter-OH fork at the `qfli_lua` pin builds this app for macOS and iOS is unproven. Stock Flutter is expected to fail on `lib/main.dart:49` [inferred].
15. **Core revision.** Whether `qflistudio-core` at `573d1b6` compiles with `qfli_sql` at its current commit is unproven. The PRD notes that the local core checkout has uncommitted edits that CI does not see (`prd.md:18-20`).
16. **Generated Podfile.** Whether the template Podfile and `pod install` succeed for both platforms with the `qfli_sqlite_native` podspec is unproven. No `Podfile.lock` pins pod versions.
17. **Deployment override and Pods.** Whether a command-line `MACOSX_DEPLOYMENT_TARGET` above the Podfile's `10.15` builds without errors is unproven.
18. **Bundle path.** `build/macos/Build/Products/Release/QFLISQLab.app` and `build/ios/archive/Runner.xcarchive` are inferred from the tool source and sibling workflows.
19. **iOS embedder API.** Whether `AppDelegate.swift` (`FlutterImplicitEngineDelegate`) compiles against the chosen Flutter revision is unproven.

## Caveats / Not found

- The Oracle archives were not downloaded or opened in this session. Items 1-5 above stay open until a run or a separate inspection reads them.
- No macOS 14 or macOS 13 build of 8.4.6 was found under the probed names. A complete listing of Oracle's archive directory was not obtained.
- The sibling workflows were read as files. Their GitHub run results were not checked.
- GitHub runner image contents (Xcode, CMake, Python, CocoaPods versions) were not looked up.
- `usingCISystem` and all Flutter tool behaviour were read from the local Flutter-OH SDK. A different pinned revision can differ.
