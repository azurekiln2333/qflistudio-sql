# Design: GitHub application packages for six platforms

Evidence lives in `research/`. Tags used there (`[read]`, `[verified]`,
`[inferred]`) keep their meaning here. An item marked **unproven** has no run
evidence yet. The first real run decides it.

## 1. Shape

One workflow, one helper, one lock file.

| Piece | Path | Role |
| --- | --- | --- |
| Workflow | `.github/workflows/app-build.yml` | Plan job plus one matrix job |
| Helper | `tool/ci/app_build.py` | Bootstrap, fetch, stage, build, inspect, package |
| Helper tests | `tool/ci/test_app_build.py` | `unittest`, no network |
| Input lock | `tool/ci/app_inputs.lock.json` | Every URL, size, digest and revision |
| Docs | `native/CI.md`, `.trellis/spec/backend/native-ci.md` | Run, download, limits, contracts |

The helper is adapted from `../qfli_lua/tools/ci_app_build.py` (proven in
qfli_lua run 43954515357). Every qfli_lua name, export list, asset list, Web
branch, MSYS2 step and the fixed `MACOSX_DEPLOYMENT_TARGET 11.0` is replaced.
`native-build.yml` is not changed.

### Workflow

- Name: `Application packages`.
- Triggers: `push` to `ci/app-build-20261117`, and `workflow_dispatch`.
- `workflow_dispatch` inputs: `platform` (`all`, `android`, `ios`, `ohos`,
  `linux`, `windows`, `macos`; default `all`).
- `permissions`: `contents: read`, `actions: read` (artifact download).
- `concurrency`: one group per ref, `cancel-in-progress: true`.
- Job `plan` (ubuntu-24.04): runs `app_build.py plan --platform <input>` and
  writes the matrix JSON to `$GITHUB_OUTPUT`. A push selects `all`.
- Job `build`: `needs: plan`, `strategy.matrix: fromJSON(...)`,
  `fail-fast: false`, `timeout-minutes: 90`.

A job-level `if` cannot read `matrix`. The plan job is the mechanism that lets
one selected platform skip every other runner (R10).

### Matrix

| Artifact | Runner | Build command |
| --- | --- | --- |
| `app-android-arm64-v8a` | ubuntu-24.04 | `flutter build apk --release --pub --target-platform android-arm64` |
| `app-android-x86_64` | ubuntu-24.04 | `flutter build apk --release --pub --target-platform android-x64` |
| `app-ohos-arm64` | ubuntu-24.04 | `flutter build hap --release --no-codesign --target-platform ohos-arm64` |
| `app-ios-arm64` | macos-15 | `flutter build ipa --release --no-codesign` |
| `app-linux-x64` | ubuntu-24.04 | `flutter build linux --release` |
| `app-windows-x64` | windows-2025 | `flutter build windows --release` |
| `app-macos-arm64` | macos-15 | `flutter build macos --release` |
| `app-macos-x64` | macos-15-intel | `flutter build macos --release` |

Eight jobs run in parallel. No platform waits for another.

### Checkout layout

`pubspec.yaml` resolves `../qfli_studio_core`. Both repositories are checked
out side by side with the pinned checkout action:

- app into `qfli_sql/`
- `azurekiln2333/qflistudio-core` at
  `573d1b6eecf1c2b392ad753264a5a09f62f8335e` into `qfli_studio_core/`

`defaults.run.working-directory` is `qfli_sql`. The core is used unpatched.

### Step order in `build`

1. Checkout app and core.
2. `setup-python`. Run `tool/ci/test_app_build.py`.
3. Platform prerequisites (apt packages, Java 17, Android SDK, OHOS tools).
4. `app_build.py setup-flutter`.
5. `app_build.py stage` (native inputs for the platform).
6. `app_build.py build`.
7. `app_build.py inspect` then `app_build.py finalize`.
8. Upload `app-<platform>-<arch>` only on success.
9. Upload `app-<platform>-<arch>-logs` with `if: always()`.

## 2. Flutter SDK (all platforms)

Strategy A from `research/toolchain-and-sibling-patterns.md`: the pinned
Flutter-OH tag for every job. `lib/main.dart:49` and
`test/startup_test.dart:93` use `TargetPlatform.ohos`. They do not compile on
upstream Flutter. Strategy A needs no source change and no core patch.

- Source: `https://gitcode.com/CPF-Flutter/flutter_flutter.git`
- Tag `3.41.9+ohos-1.0.2`, commit `62357a93d653bf844f730bb1f4b7cc9e2139d14e`
- `bin/internal/engine.version` = `42d3d75a56efe1a2e9902f52dc8006099c45d937`
- OHOS engine and HAR version = `4cbeea6a36f7aea39a60f2c5d57b1ffd84bfd106`
- Dart must start with `3.11.5`.

Bootstrap contract (each line is load-bearing in the sibling):

1. `git init`, add the remote, fetch
   `refs/tags/<tag>:refs/tags/<tag>` with `--depth 1`. Three attempts, 900 s each.
2. Verify the peeled commit. `git checkout --detach`.
3. Verify the engine version files.
4. Write `packages/flutter_tools/pubspec_overrides.yaml`. It pins
   `code_assets` and `hooks_runner` to
   `https://gitcode.com/openharmony-sig/fluttertpc_dart_native`, path
   `pkgs/<package>`, ref `9d2eaf45940e5042637b3387b18292ed39223a4a`.
5. `flutter config --no-analytics --enable-ohos` in the OHOS job.
   `--no-enable-ohos` in every other job.
6. `flutter --version --machine`. Enable the desktop target. `flutter precache`.

Environment: `FLUTTER_SUPPRESS_ANALYTICS=true`,
`FLUTTER_STORAGE_BASE_URL=https://storage.googleapis.com`,
`FLUTTER_OHOS_STORAGE_BASE_URL=https://flutter-ohos.obs.cn-south-1.myhuaweicloud.com`,
`PUB_HOSTED_URL=https://pub.dev`, `PYTHONUTF8=1`.

Fallback (not implemented now): upstream Flutter 3.41.9 with the sibling core
patch for the five non-OHOS platforms. It needs a two-line app source change.
Use it only if gitcode or the OBS mirror proves unreliable on runners.

## 3. Input lock

`tool/ci/app_inputs.lock.json` is the single source for pins. The helper
refuses an input that is absent from the lock, has no SHA-256, or mismatches.

| Key | Input | Pin state |
| --- | --- | --- |
| `flutter` | tag, commit, engine versions above | known |
| `core` | `573d1b6eecf1c2b392ad753264a5a09f62f8335e` | known |
| `mysql-source` | `mysql-8.4.6.tar.gz`, sha256 `a1e523dc…f2fb7` | known (`native-build.yml:28`) |
| `mysql-windows-x64` | `mysql-8.4.6-winx64.zip`, sha256 `b6c152f9…cd204` | known (`stage-windows.ps1:6`) |
| `mysql-macos-arm64` | `mysql-8.4.6-macos15-arm64.tar.gz`, 166683072 bytes, MD5 `f297e6f9…286a` | SHA-256 to compute |
| `mysql-macos-x64` | `mysql-8.4.6-macos15-x86_64.tar.gz`, 171124041 bytes, MD5 `e48f65c6…a58d` | SHA-256 to compute |
| `mysql-linux-x64` | `mysql-8.4.6-linux-glibc2.28-x86_64-minimal.tar.xz`, 66009936 bytes, MD5 `bd553c0f…0f70` | SHA-256 to compute |
| `ohos-tools` | ErBWs `26.0.0.821` parts `.aa`, `.ab`, combined sha256 `0cbdf7ac…481f2` | known |
| `native-android-arm64-v8a`, `native-android-x86_64`, `native-ohos-arm64` | artifacts of run 43937691966 | artifact id and digest to read |

All Oracle files come from `https://cdn.mysql.com/archives/mysql-8.4/`.

Rule for the three missing SHA-256 values: download once, check the size and
the MD5 that Oracle publishes, then record the computed SHA-256 in the lock.
CI checks size and SHA-256. No push happens while a lock entry lacks SHA-256.

### Native runtime artifacts (Android, OHOS)

The app jobs do not rebuild Oracle MySQL. They download the artifacts that
`native-build.yml` already published.

- The lock pins run id `43937691966`, each artifact id, size and the
  `sha256:` digest that the GitHub artifacts API reports.
- The helper downloads the artifact ZIP through the REST API with
  `GITHUB_TOKEN`. It checks the ZIP digest, the outer `SHA256SUMS`, then the
  inner `SHA256SUMS` after extraction.
- These artifacts expire on 2026-12-01. After expiry the job fails with a
  message that names the fix: run `Mobile native builds`, then update the three
  lock entries. A durable store (release asset or cache) is deferred.

## 4. Platform contracts

### Android (per ABI)

- Tools: Java 17 (Temurin), Android SDK, NDK `27.0.12077973`, CMake `3.22.1`,
  `llvm-18` for `llvm-readelf-18`, `pwsh`.
- Stage: extract `native-android-<abi>.tar.gz`. Run
  `pwsh -NoProfile -File native/mysql/android/stage.ps1 -Abi <abi> -Runtime <extract>/mysql -ReadElf <llvm-readelf-18>`.
  `-Runtime` is the `mysql/` directory, not the package root.
- The Gradle gate `checkAndroidMySql` (`android/app/build.gradle.kts:131-149`)
  stays active. No bypass.
- Build one ABI per job. Do not use `--split-per-abi`. `--pub` is required
  (`.trellis/spec/backend/mysql-android-runtime.md` §8).
- Output: `build/app/outputs/flutter-apk/app-release.apk`.
- Inspect: `lib/<abi>/` holds `libqfli_mysqld_exec.so`,
  `libqfli_mysql_launcher_exec.so`, `libqfli_mysql_bridge.so`,
  `libc++_shared.so`, `libflutter.so`, `libapp.so` and the SQLite library. No
  other ABI directory exists. `mysql-<abi>.json` and `mysql-<abi>.zip` are in
  the assets. `apksigner verify --print-certs` output is saved.
- Signing state: `debug_key_for_testing_not_store_release`. The key is the
  runner's own debug keystore, so two runs produce different signatures.

### OHOS (arm64)

- Tools: Java 17, ErBWs command-line tools `26.0.0.821`. Require
  `sdk-pkg.json` `data.apiVersion == "26"`. Set `HOS_SDK_HOME` and
  `DEVECO_SDK_HOME` to `<tools>/sdk`, `DEVECO_NODE_HOME` to
  `<tools>/tool/node`, add `<tools>/bin` and `<tools>/tool/node/bin` to `PATH`.
- Stage: extract `native-ohos-arm64.tar.gz` into `build/mysql-port/package/`.
  Skip `libs/arm64-v8a/libqfli_sql.so`. Hvigor builds that library itself and
  `ohos/entry/hvigorfile.ts:36` would copy a second one.
- CI-copy edits (checkout only, refused unless `GITHUB_ACTIONS=true`):
  - `ohos/build-profile.json5`: `app.signingConfigs = []`, drop
    `products[*].signingConfig`, drop `compileSdkVersion`.
  - `ohos/entry/build-profile.json5`: `abiFilters` becomes `["arm64-v8a"]`.
    Otherwise `native/CMakeLists.txt:51-56` fails for the absent x86_64 runtime.
  - The helper never prints the original signing values.
- Output: `ohos/entry/build/default/outputs/default/entry-default-unsigned.hap`.
- Inspect: the HAP holds `libs/arm64-v8a/` with the four Oracle libraries and
  exactly one `libqfli_sql.so`, plus `resources/rawfile/mysql/runtime.json`.
  No x86_64 directory exists.
- Signing state: `unsigned_requires_signing_before_device_installation`.

### iOS

- No Oracle input. The package says it contains SQLite only.
- Flutter generates the Podfile. `IPHONEOS_DEPLOYMENT_TARGET` stays 13.0.
- Output: `build/ios/archive/Runner.xcarchive`. Package with
  `ditto -c -k --sequesterRsrc --keepParent`.
- Inspect: `Products/Applications/Runner.app/Runner` is arm64 and exports
  `qfli_sql_execute`. No embedded provisioning profile exists.
- Signing state: `unsigned_requires_signing_before_device_installation`.

### macOS (one architecture per runner)

- Inputs: the Oracle archive for the runner architecture, and
  `extra/rapidjson` from the verified source tarball.
- Environment for the build: `QFLI_MYSQL_MACOS_ARM64` or
  `QFLI_MYSQL_MACOS_X64`, `QFLI_MYSQL_SOURCE`, `FLUTTER_XCODE_ARCHS=<arch>`,
  `FLUTTER_XCODE_ONLY_ACTIVE_ARCH=YES`, `FLUTTER_XCODE_CODE_SIGN_IDENTITY=-`,
  `FLUTTER_XCODE_CODE_SIGN_STYLE=Manual`,
  `FLUTTER_XCODE_CODE_SIGNING_REQUIRED=YES`. Do not pass `--ci`.
- Deployment target: see decision K4.
- The Runner phase `Bundle Oracle MySQL` runs `native/mysql/macos/bundle.py`
  on every build. It stays unchanged.
- Output: `build/macos/Build/Products/Release/QFLISQLab.app`.
- Inspect: main binary and helper pass `lipo -verify_arch <arch>`.
  `Contents/Helpers/QfliMySql-<arm64|x64>.app` and
  `Contents/Resources/qfli-mysql-runtime.json` exist.
  `codesign --verify --deep --strict` passes before packaging and again after a
  `tar.gz` round trip.
- Package: `tar.gz` (keeps symlinks). Signing state: `ad_hoc_not_notarized`.

### Windows x64

- Inputs: the Oracle ZIP and `extra/rapidjson` from the source tarball.
- Stage: `native/mysql/desktop/stage-windows.ps1 -Archive <zip>`. The default
  destination equals the default `QFLI_ORACLE_HOME`. Set `QFLI_MYSQL_SOURCE`.
- Output: `build/windows/x64/runner/Release/`.
- Inspect: `qfli_sql.exe`, `flutter_windows.dll`, `qfli_sqlite.dll`,
  `data/app.so`, `data/icudtl.dat`, `data/flutter_assets/`, and under
  `qfli_mysql/`: `bin/mysqld.exe`, `bin/qfli_mysql_launcher.exe`,
  `bin/qfli_mysql_bridge.dll`, `bin/libmysql.dll`, `lib/plugin/`,
  `share/english/errmsg.sys`, `LICENSE`, `runtime.json`.
  `qfli_mysql/bin/mysqld.exe --no-defaults --version` reports `8.4.6`.
- Package: `.zip`. Signing state: `unsigned_executable`.
- Limit to document: the target host needs the Microsoft Visual C++ runtime.

### Linux x64

- apt: `clang cmake ninja-build pkg-config libgtk-3-dev libstdc++-12-dev`.
- Input: the Oracle generic minimal tarball, used directly as
  `QFLI_ORACLE_HOME`. `stage-linux.sh` is not used: it copies whatever MySQL
  the host has, which cannot be pinned (R7) and is 8.0.x on the runner image.
- After extraction the helper requires `bin/mysqld`, `include/mysql.h`,
  `lib/libmysqlclient.so`, `lib/plugin/`, `share/`, `LICENSE` and
  `lib/pkgconfig/mysqlclient.pc`. It rewrites the `prefix=` line of that
  extracted `.pc` copy to the extraction path, sets `PKG_CONFIG_PATH`, and
  checks `pkg-config --variable=libdir mysqlclient`.
- Output: `build/linux/x64/release/bundle/`.
- Inspect: `qfli_sql`, `lib/libflutter_linux_gtk.so`, `lib/libapp.so`,
  `lib/libqfli_sqlite.so`, `data/icudtl.dat`, `data/flutter_assets/`, and under
  `qfli_mysql/`: `bin/mysqld`, `bin/qfli_mysql_launcher`,
  `lib/libqfli_mysql_bridge.so`, `lib/plugin/`, `share/english/errmsg.sys`,
  `LICENSE`. `mysqld` and the launcher are executable.
  `qfli_mysql/bin/mysqld --no-defaults --version` reports `8.4.6`.
  `ldd` on the bridge resolves `libmysqlclient` inside the bundle.
- Package: `.tar.gz`. Signing state: `not_applicable`.
- The tarball layout is **unproven**. The first run decides it. The fallback
  is the full `glibc2.28-x86_64` tarball from the same archive directory.

## 5. Changes to tracked build files

Two packaging defects block a complete desktop bundle. Both fixes stay inside
`native/`. Neither changes application behaviour.

1. **Windows install destination** [read]. `windows/CMakeLists.txt:65-70` sets
   `CMAKE_INSTALL_PREFIX` to the generator expression
   `$<TARGET_FILE_DIR:qfli_sql>`. `native/mysql/desktop/CMakeLists.txt:53-74`
   uses relative destinations (`qfli_mysql/...`). A relative destination is
   joined to the unevaluated expression at install time, so the path is
   invalid. Fix: the desktop project installs under a variable
   (`QFLI_MYSQL_INSTALL_DIR`, default `qfli_mysql`).
   `native/windows/CMakeLists.txt` sets it to
   `$<TARGET_FILE_DIR:${BINARY_NAME}>/qfli_mysql` when it is built inside the
   Flutter runner. The install rule also names an `ARCHIVE` destination
   (`${QFLI_MYSQL_INSTALL_DIR}/lib`). Without it the MSVC import library of
   the bridge falls back to the relative default `lib`, which fails under the
   same prefix. One standalone path changes as a result: the import library
   installs to `qfli_mysql/lib/` instead of `lib/`. No repository file reads
   that path. Every other standalone `cmake --install --prefix` path is unchanged.
2. **Linux executable bits** [read + inferred]. `install(DIRECTORY ...)` at
   `native/mysql/desktop/CMakeLists.txt:61-64` has no
   `USE_SOURCE_PERMISSIONS`, so CMake installs `bin/mysqld` with mode 644.
   The earlier evidence ran on a Windows-mounted WSL path, where every file
   reads as executable. Fix: add `USE_SOURCE_PERMISSIONS`.

No other tracked product file changes. `ohos/build-profile.json5`, the Xcode
project, `bundle.py`, the stagers and `native-build.yml` stay as they are.

## 6. Package and provenance contract

Artifact `app-<platform>-<arch>` layout:

```text
packages/<package file>
reports/<inspection output>
licenses/LICENSE (+ upstream notices that the bundle carries)
manifest.json
SHA256SUMS
```

| Platform | Package file |
| --- | --- |
| Android | `QFLISQLab-<version>-android-<abi>.apk` |
| OHOS | `QFLISQLab-<version>-ohos-arm64-unsigned.hap` |
| iOS | `QFLISQLab-<version>-ios-arm64-unsigned.xcarchive.zip` |
| Linux | `QFLISQLab-<version>-linux-x64.tar.gz` |
| Windows | `QFLISQLab-<version>-windows-x64.zip` |
| macOS | `QFLISQLab-<version>-macos-<arch>.app.tar.gz` |

`manifest.json` records: schema version, app name and version, source commit,
platform, architecture, runner image, Flutter tag, commit, engine and Dart,
core revision, every input with URL and SHA-256, the native run id, signing
state, the checks that ran, the checks that did not run, and for macOS the
deployment target with the Oracle minimum OS that was read.

Rules:

- The helper stages the package in a temporary directory. It moves the package
  into `packages/` only after inspection passes.
- On failure the helper removes `packages/`, keeps `reports/`, and exits
  non-zero. The success upload step does not run. The logs upload runs.
- Uploads use `retention-days: 14`, `compression-level: 0`,
  `if-no-files-found: error` for packages.
- Each job writes a download hint and the signing state to `$GITHUB_STEP_SUMMARY`.

## 7. Key decisions

- K1: Flutter-OH tag for all six platforms (section 2).
- K2: OHOS tools from the ErBWs `26.0.0.821` mirror, pinned by SHA-256. The
  dbankcdn ZIP in `../qfli_dart/tool/ci/ohos-command-line-tools.lock.json` is
  the alternative source.
- K3: Android and OHOS reuse the published native artifacts by pinned run id.
- K4: macOS deployment target. The tracked project stays at 10.15. CI reads the
  minimum OS from the Oracle binaries (`xcrun vtool -show-build`) and passes it
  as `FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET` for that build only. The manifest,
  the step summary and `native/CI.md` state that the CI macOS package requires
  that macOS version. This is recorded, not silent
  (`native/mysql/macos/README.md:32`). No official 8.4.6 archive for an older
  macOS exists under the archive path. The user approved this decision on 2026-11-17.
- K5: Linux uses the official 8.4.6 generic tarball instead of the host MySQL.
- K6: Desktop packages are portable archives. Installers (Inno Setup, `.deb`,
  `.dmg`) are deferred.
- K7: Sub-agents run on `claude-fable-5-2` (`model: "fable"` on every dispatch).

## 8. Unproven items the first run decides

- Flutter-OH with this app's FFI plugin on Windows and macOS runners.
- MSVC compilation of the bridge, the launcher and SQLite.
- clang with `-Wall -Wextra -Werror` for the Linux bridge.
- Layout and `mysqlclient.pc` of the Linux minimal tarball.
- Oracle macOS minimum OS, `cmake` on `PATH` in the Xcode script phase,
  `/usr/bin/python3` version.
- Anonymous checkout of `azurekiln2333/qflistudio-core` from this repository's
  workflow (the sibling workflows do it).
- Hvigor ABI narrowing and the single `libqfli_sql.so`.
- Gradle with an 8 GiB heap on a 16 GiB runner.

Each failure gets a scoped fix on the CI branch. A platform that still fails
is reported as failed with its cause (R11).

## 9. Rollback

The work adds one workflow, three files under `tool/ci/`, and two CMake edits.
Reverting the commits on the CI branch restores the previous state. Nothing
runs on `main` until the merge. Local build trees and `build/mysql-port` are
never touched.
