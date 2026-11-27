# Research: mobile app build inputs (Android APK and OHOS HAP)

- **Query**: What must exist, and in which layout, before `flutter build apk --release` and `flutter build hap --release` can succeed on a GitHub-hosted Linux runner; how the `native-android-<abi>` and `native-ohos-arm64` CI artifacts map to those inputs; signing state; reusable inspection scripts.
- **Scope**: internal (repository, sibling `../qfli_studio_core`, local Flutter OHOS SDK sources, local DevEco SDK metadata). No web search tool was available in this session, so no external fact was verified.
- **Date**: 2026-11-17

Legend used below:

- **[read]** = read directly from a file at the cited path and line.
- **[observed]** = observed on this development machine (ignored file, local tool version, existing build output). Not a repository fact.
- **[inferred]** = derived by reasoning from what was read. Not proven by a run.

No build was run for this research. Signing password values in `ohos/build-profile.json5` are deliberately not copied here; keys are named only.

---

## Findings

### Files found

| File path | Role |
|---|---|
| `android/app/build.gradle.kts` | App module: ABI mapping, NDK, jniLibs/assets source dirs, signing, `checkAndroidMySql` gate |
| `android/settings.gradle.kts` | Reads `local.properties` `flutter.sdk`; AGP and Kotlin plugin versions |
| `android/gradle/wrapper/gradle-wrapper.properties` | Gradle distribution version |
| `android/gradle.properties` | Gradle JVM arguments |
| `android/.gitignore` | Ignored wrapper, `local.properties`, keystores |
| `native/android/build.gradle` | SQLite ffi plugin (`qfli_sqlite_native`) Android library with `externalNativeBuild` |
| `native/runtime/CMakeLists.txt` | CMake project the plugin compiles at app-build time |
| `native/mysql/android/stage.ps1` | Production stager: ELF audit, jniLibs rename, assets zip and manifest |
| `native/mysql/android/export-runtime.sh` | Producer of the `mysql/` runtime layout that the stager consumes |
| `tool/ci/build_android_native.sh` | Producer of the Android artifact package root |
| `tool/ci/audit_android_native.sh` | Runs `stage.ps1` with `pwsh` on Ubuntu inside the native workflow |
| `tool/ci/audit_ohos_native.sh` | OHOS package audit (required files, exports, NEEDED closure) |
| `tool/ci/package_native.py` | Artifact packaging: manifest, inner and outer `SHA256SUMS`, tar.gz |
| `.github/workflows/native-build.yml` | Produces `native-android-<abi>` and `native-ohos-arm64` |
| `native/CI.md` | Human download and local staging instructions |
| `native/CMakeLists.txt` | OHOS NAPI target `qfli_sql`; fails if the Oracle runtime package is missing |
| `ohos/entry/hvigorfile.ts` | Copies the Oracle runtime into `ohos/entry/libs` and `rawfile/mysql` |
| `ohos/entry/build-profile.json5` | `externalNativeOptions` (CMake path, `abiFilters`) |
| `ohos/build-profile.json5` | `signingConfigs`, product SDK versions, `runtimeOS` |
| `ohos/hvigorfile.ts`, `ohos/hvigorconfig.ts` | Load `flutter-hvigor-plugin` from the Flutter SDK |
| `tool/ohos/build_audit_hap.ps1` | Windows wrapper with the proven "unsigned" profile edit |
| `tool/ohos/inspect_audit_hap.py` | Static HAP inspector for the x86_64 debug audit package |
| `tool/ohos/stage_mysql_x64.ps1`, `tool/ohos/sign_audit_hap.ps1` | Windows/WSL-only x86_64 staging and test signing |
| `.trellis/spec/backend/mysql-android-runtime.md` | Android release build contract (section 8) |
| `.trellis/spec/backend/native-ci.md` | Native artifact contracts |
| `.trellis/spec/backend/ohos-audit-packaging.md` | OHOS packaging rules |

---

## Android

### Q1. What must exist on disk before `flutter build apk --release --target-platform android-arm64` succeeds

**The Gradle gate.** `android/app/build.gradle.kts:131-149` registers `checkAndroidMySql` and makes `preBuild` depend on it. [read]

- Base directory: `rootProject.file("../native/build/mysql-android")`, that is `<repo>/native/build/mysql-android`.
- For every selected ABI these six files must exist:
  - `jniLibs/<abi>/libqfli_mysqld_exec.so`
  - `jniLibs/<abi>/libqfli_mysql_launcher_exec.so`
  - `jniLibs/<abi>/libqfli_mysql_bridge.so`
  - `jniLibs/<abi>/libc++_shared.so`
  - `assets/mysql-<abi>.json`
  - `assets/mysql-<abi>.zip`
- Failure text: `Stage Android Oracle $abi using native/mysql/android/stage.ps1: missing $name`.

**ABI selection.** `android/app/build.gradle.kts:67-72`. [read]

- `mysqlAbiMapping = mapOf("android-arm64" to "arm64-v8a", "android-x64" to "x86_64")`.
- The `target-platform` Gradle project property is split on `,`.
- Property absent: both ABIs are required.
- Any other value: `GradleException("Oracle Android supports only android-arm64 and android-x64")`.
- `ndk.abiFilters` is set to the selected ABIs (`:98-101`).

Consequence [inferred]: `--target-platform android-arm64` needs only the `arm64-v8a` set. `--target-platform android-x64` needs only the `x86_64` set. A build without `--target-platform` needs both.

**How Gradle consumes the staged files.** `android/app/build.gradle.kts:104-107`. [read]

- `jniLibs.srcDir("../../native/build/mysql-android/jniLibs")`
- `assets.srcDir("../../native/build/mysql-android/assets")`

Because the whole `assets` directory is a source directory, every `mysql-<abi>.{json,zip}` present there is packaged, regardless of the selected ABI. [inferred]

**Packaging options.** `android/app/build.gradle.kts:109-114`: `useLegacyPackaging = true`, `keepDebugSymbols` for `**/libqfli_mysql*.so` and `**/libc++_shared.so`, `pickFirsts` for `**/libc++_shared.so`. [read]

**Other inputs that must exist.**

| Input | Evidence | Status in a fresh checkout |
|---|---|---|
| `android/local.properties` with `flutter.sdk` | `android/settings.gradle.kts:2-9` requires it [read] | Ignored by `android/.gitignore` [read]. The Flutter tool normally writes it during `flutter build apk` [inferred]. Local content: `sdk.dir=D:\\ProgramData\\Android\\Sdk`, `flutter.sdk=D:\\ProgramFiles\\flutter_ohos` [observed] |
| Gradle wrapper (`gradlew`, `gradle-wrapper.jar`) | `android/.gitignore` ignores `gradle-wrapper.jar`, `/gradlew`, `/gradlew.bat`; only `gradle-wrapper.properties` is tracked (`git ls-files`) [read] | Absent. The Flutter tool normally injects the wrapper [inferred] |
| Sibling repo `../qfli_studio_core` | `pubspec.yaml` `qfli_studio_core: path: ../qfli_studio_core`; `dependency_overrides: re_editor: path: ../qfli_studio_core/vendor/re_editor`; `pubspec.lock:398-411` [read] | Not part of this repository. GitHub remote of the local sibling: `https://github.com/azurekiln2333/qflistudio-core.git` [observed] |
| `native/` plugin sources | `pubspec.yaml` `qfli_sqlite_native: path: native`; `native/android/build.gradle:28-33` [read] | Tracked |
| `GeneratedPluginRegistrant.java` | Ignored by `android/.gitignore` [read] | Generated by `flutter pub get` / build |
| `.flutter-plugins-dependencies` | Root `.gitignore:30` [read] | Generated by `flutter pub get` |

**Integration-test guard (not relevant to a normal release, but fail-closed).** `android/app/build.gradle.kts:32-66` throws a `GradleException` when the build target is `flutter_test_listener` without its marker. [read]

**`--pub` requirement.** `.trellis/spec/backend/mysql-android-runtime.md` section 8 (L103-133): a normal release must run with `--pub`. With the OHOS Flutter SDK, `--no-pub` leaves a stale debug registrant that references `integration_test`, and Java compilation fails on the missing `IntegrationTestPlugin`. [read]

### Q2. Artifact layout, mapping to `stage.ps1 -Runtime`, Linux command sequence, Windows-only assumptions

**Artifact layout.**

- Upload step: `.github/workflows/native-build.yml:121-129` uploads the directory `$RUNNER_TEMP/native-artifact` as `native-android-<abi>` with `compression-level: 0`, `retention-days: 14`. [read]
- That directory holds two files, written by `tool/ci/package_native.py:70-74`: `native-android-<abi>.tar.gz` and an outer `SHA256SUMS` with one line `<sha256>  native-android-<abi>.tar.gz`. [read]
- The tar has no wrapper directory. `package_native.py:71-73` adds each top-level entry of the package root with `arcname=path.name`. [read]
- Package root content (from `tool/ci/build_android_native.sh:49-78`, workflow `:112`, `package_native.py:66-69`): [read]

```text
mysql/                         <- export-runtime.sh output (the stager input)
  bin/mysqld
  bin/qfli_mysql_launcher
  lib/libqfli_mysql_bridge.so
  lib/libc++_shared.so
  share/english/errmsg.sys
  share/charsets/...
  share/icu/icudt77l/...
  licenses/{mysql-LICENSE,mysql-INFO_SRC,openssl-LICENSE.txt,libcxx-config,android-ndk-NOTICE}
  PROVENANCE.txt
sqlite/<abi>/libqfli_sqlite.so
sqlite/qfli_sql_bridge.h
sqlite/LICENSE.txt
CI_PROVENANCE.txt
LICENSE
manifest.json                  <- format 1, target, commit, runId, files -> sha256
SHA256SUMS                     <- inner, "<sha256>  <relative path>" per file, incl. manifest.json
```

The `mysql/` tree is from `native/mysql/android/export-runtime.sh:17-35`. [read]

**Mapping to the stager.**

- `-Runtime` must be `<extract>/mysql`, not the package root. [read + inferred]
  - `.trellis/spec/backend/native-ci.md:24`: "Android package/mysql is the exact Oracle stager input; SQLite stays separate." [read]
  - `native/CI.md:70-71`: "Keep `mysql/` separate from SQLite. The production stager rejects unexpected Oracle ELF files." [read]
  - `stage.ps1:31-37` walks every file under `-Runtime` and throws `Unexpected Android Oracle native file` for any ELF not in its rename map. `sqlite/<abi>/libqfli_sqlite.so` would trigger that if the package root were passed. [read + inferred]
- `stage.ps1` parameters (`:1-5`): `-Abi` (`ValidateSet` `arm64-v8a`, `x86_64`), `-Runtime`, `-ReadElf`; all mandatory. [read]
- Required input files (`stage.ps1:10-16`): `bin/mysqld`, `bin/qfli_mysql_launcher`, `lib/libqfli_mysql_bridge.so`, `lib/libc++_shared.so`, `share/english/errmsg.sys`, `share/charsets/Index.xml`, `share/icu/icudt77l/unames.icu`, `licenses/mysql-LICENSE`, `licenses/openssl-LICENSE.txt`, `licenses/android-ndk-NOTICE`, `PROVENANCE.txt`. [read]
- Rename map (`stage.ps1:18-23`): [read]

| Input under `-Runtime` | Output under `native/build/mysql-android/jniLibs/<Abi>/` |
|---|---|
| `bin/mysqld` | `libqfli_mysqld_exec.so` |
| `bin/qfli_mysql_launcher` | `libqfli_mysql_launcher_exec.so` |
| `lib/libqfli_mysql_bridge.so` | `libqfli_mysql_bridge.so` |
| `lib/libc++_shared.so` | `libc++_shared.so` |

- Output root is fixed: `<repo>/native/build/mysql-android` (`stage.ps1:9,24-27`, resolved from `$PSScriptRoot/../../..`). There is no output parameter. [read]
- Checks per ELF (`stage.ps1:38-72`): ELF64, machine for the ABI, `ET_DYN`, interpreter `/system/bin/linker64` for executables, 16 KiB LOAD alignment, `NEEDED` restricted to `libc.so`, `libm.so`, `libdl.so`, `liblog.so`, `libc++_shared.so` (read through `& $ReadElf --dynamic`, `:66`). [read]
- Assets (`stage.ps1:79-98`): `assets/mysql-<Abi>.json` (version 1, id `<Abi>-<sha256>`, `serverVersion` 8.4.6, api 28, hashes, inputs) and `assets/mysql-<Abi>.zip` holding every non-ELF file. [read]

**`-ReadElf` on Linux for NDK 27.0.12077973.**

- NDK root on the hosted runner: `$ANDROID_HOME/ndk/27.0.12077973` (`.github/workflows/native-build.yml:106`). [read]
- Prebuilt directory: `$NDK/toolchains/llvm/prebuilt/linux-x86_64` (`native/mysql/android/export-runtime.sh:15-16`, with `windows-x86_64` as fallback). [read]
- Resulting path: `$ANDROID_HOME/ndk/27.0.12077973/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf`. The file name `llvm-readelf` under `bin/` is [inferred] from the Windows form `.../windows-x86_64/bin/llvm-readelf.exe` in `native/CI.md:76`.
- Already proven alternative: `tool/ci/audit_android_native.sh:6-10` runs the stager on `ubuntu-24.04` with `-ReadElf "$(command -v llvm-readelf-18)"` (apt package `llvm-18`). [read]

**Exact Linux sequence (artifact download to staged inputs).** See "CI step sketch / Android". Order: outer ZIP extraction, outer `SHA256SUMS`, tar extraction, inner `SHA256SUMS`, `stage.ps1`. This matches `native/CI.md:19-21`. [read]

**Windows-related assumptions in `stage.ps1`.**

| Line | Item | Effect on Linux |
|---|---|---|
| `:32`, `:95` | `.Replace('\','/')` on relative paths | No-op on Linux paths [inferred] |
| `:79` | `[Convert]::ToHexString`, `[SHA256]::HashData` | .NET 5+ APIs. Needs PowerShell 7 (`pwsh`), not Windows PowerShell 5.1 [inferred] |
| `:32`, `:95` | `[IO.Path]::GetRelativePath` | .NET Core API, same requirement [inferred] |
| `:92-96` | `[IO.Compression.ZipFile]`, `ZipFileExtensions` | Available in `pwsh` on Linux; proven by the native workflow run path [inferred from `audit_android_native.sh`] |
| `:31` | `Sort-Object FullName` ordering feeds the content id (`:79`) | Ordering may differ between OS or culture, so the id may differ from a Windows-staged id for the same bytes [inferred, unproven] |
| `:4`, `:8` | `-ReadElf` is a parameter; no `.exe` name is hardcoded | Only documentation uses `llvm-readelf.exe` (`native/CI.md:76`) [read] |
| `:9` | Repo root from `$PSScriptRoot` | Portable [read] |

No drive letter, registry access, or `cmd.exe` call was found in the script. [read]

Evidence that it already runs on Linux: `tool/ci/audit_android_native.sh:9-10` invokes it with `pwsh -NoProfile -File` in the `android` job of `native-build.yml` (`:108-111`). That job thereby writes `native/build/mysql-android` on the runner, but does not upload it. [read + inferred]

### Q3. Toolchain versions; does the SQLite ffi plugin need CMake/NDK at app-build time

| Item | Value | Anchor |
|---|---|---|
| NDK (app) | `27.0.12077973` | `android/app/build.gradle.kts:77` [read] |
| NDK (plugin) | `27.0.12077973` | `native/android/build.gradle:19` [read] |
| CMake (plugin) | `3.22.1` | `native/android/build.gradle:28-33` [read] |
| compileSdk (app) | `flutter.compileSdkVersion` | `android/app/build.gradle.kts:76` [read] |
| compileSdk (plugin) | `36` | `native/android/build.gradle:18` [read] |
| compileSdk (`qfli_studio_core`) | `flutter.compileSdkVersion` | `../qfli_studio_core/android/build.gradle` [read] |
| minSdk (app) | `maxOf(28, flutter.minSdkVersion)` | `android/app/build.gradle.kts:94` [read] |
| minSdk (plugin) | `24` | `native/android/build.gradle:21` [read] |
| targetSdk (app) | `flutter.targetSdkVersion` | `android/app/build.gradle.kts:95` [read] |
| Java source/target | 17 | `android/app/build.gradle.kts:79-86` [read] |
| Gradle | `8.14` (`gradle-8.14-all.zip`) | `android/gradle/wrapper/gradle-wrapper.properties:5` [read] |
| AGP | `8.11.1` | `android/settings.gradle.kts:22`; `native/android/build.gradle:10` [read] |
| Kotlin Gradle plugin | `2.2.20` | `android/settings.gradle.kts:23` [read] |
| Gradle JVM args | `-Xmx8G -XX:MaxMetaspaceSize=4G -XX:ReservedCodeCacheSize=512m -XX:+HeapDumpOnOutOfMemoryError` | `android/gradle.properties:1` [read] |
| Gradle build dir | redirected to `<repo>/build` | `android/build.gradle.kts:8-17` [read] |
| Application id / namespace | `com.azurekiln.qfli.sqlab` | `android/app/build.gradle.kts:75` [read] |

Flutter-provided defaults in the local Flutter SDK (`D:\ProgramFiles\flutter_ohos\packages\flutter_tools\gradle\src\main\kotlin\FlutterExtension.kt:22-42`): `compileSdkVersion = 36`, `minSdkVersion = 24`, `targetSdkVersion = 36`, `ndkVersion = "28.2.13676358"` (the app overrides the NDK). [observed]

Minimums enforced by that Flutter SDK (`DependencyVersionChecker.kt:93-108`): Gradle error below 8.3.0, Java error below 17, AGP error below 8.1.1, KGP error below 1.8.10. [observed]

Resulting SDK components for a runner [inferred]: Android platform 36, build-tools matching AGP 8.11.1, `ndk;27.0.12077973`, `cmake;3.22.1`, a JDK of at least 17. The JDK version that AGP 8.11.1 with Gradle 8.14 accepts as an upper bound was not read from any repository file.

**SQLite ffi plugin.** Yes, it needs CMake and the NDK at app-build time. [read]

- `native/android/build.gradle:28-33`: `externalNativeBuild { cmake { path '../runtime/CMakeLists.txt'; version '3.22.1' } }`; `:24` passes `-DANDROID_STL=c++_shared`.
- `native/runtime/CMakeLists.txt` builds `qfli_sqlite` as a SHARED library from `../third_party/sqlite/sqlite3.c` and `../src/qfli_sql_bridge.c`; `:23-25` adds `-Wl,-z,max-page-size=16384` for Android.
- `native/CI.md:81-83`: "The SQLite plugin still compiles its small C library from source. The separate SQLite binary is an optional integration artifact; this task does not switch the plugin to prebuilts."
- `native/pubspec.yaml`: plugin `qfli_sqlite_native`, `ffiPlugin` for android, windows, linux, ios, macos. No ohos entry.

The artifact's `sqlite/<abi>/libqfli_sqlite.so` is therefore not consumed by the Gradle build. [inferred]

**Memory guidance.** `.trellis/spec/backend/mysql-android-runtime.md` section 8: on a memory-constrained host use one Gradle worker, Kotlin in-process, and `--extra-gen-snapshot-options=--old_gen_heap_size=512`. `android/gradle.properties:1` requests an 8 GiB Gradle heap. [read]

### Q4. Signing

- `android/app/build.gradle.kts:123-127`: the `release` build type sets `signingConfig = signingConfigs.getByName("debug")`, with the comment "Signing with the debug keys for now". [read]
- `git grep -i` for `keystore`, `.jks`, `key.properties`, `storeFile`, `storePassword`, `signingConfig` across tracked files (excluding `ohos/build-profile.json5`, `.trellis`, `tool/ohos`) returns only `android/.gitignore:10-14` and `android/app/build.gradle.kts:126`. [read]
- `android/.gitignore:12-14` ignores `key.properties`, `**/*.keystore`, `**/*.jks`. [read]

Conclusion: no tracked Android file references a local keystore. A release APK is signed with the debug keystore of the build machine. On a fresh runner AGP normally creates `~/.android/debug.keystore` on first use, so the signing certificate differs per runner. [inferred]

---

## OHOS

### Q5. What must exist before `flutter build hap --release --target-platform ohos-arm64` succeeds; which hvigor/CMake files consume the MySQL runtime

**Consumer 1: CMake (`native/CMakeLists.txt`).** Referenced from `ohos/entry/build-profile.json5:6` (`"path": "../../native/CMakeLists.txt"`). [read]

- Builds the NAPI target `qfli_sql` (SHARED) from `sqlite3.c`, `src/qfli_sql_bridge.c`, `../ohos/entry/src/main/cpp/qfli_sql_validation.cpp` and `qfli_sql_napi.cpp`. Links `libace_napi.z.so` and `libhilog_ndk.z.so`.
- `:40-44` detects the ABI (`arm64-v8a` or `x86_64`).
- `:46-56` for either ABI:
  - requires `<repo>/build/mysql-port/package/rawfile/mysql/runtime.json`, else `FATAL_ERROR "Oracle MySQL runtime resources are missing; build native/mysql first"`;
  - requires `<repo>/build/mysql-port/package/libs/<abi>/lib{qfli_mysql,qfli_mysql_server,qfli_mysql_launcher,qfli_mysql_server_proto}.so`, else `FATAL_ERROR "Real Oracle MySQL <abi> runtime is missing: ..."`.
- `:57-67` builds a stub only for other architectures.
- There is no `CMakeLists.txt` under `ohos/entry/src/main/cpp`. [read]

**Consumer 2: Hvigor (`ohos/entry/hvigorfile.ts:10-41`).** [read]

- `mysqlPackage = path.resolve(__dirname, '../../build/mysql-port/package')`.
- Runs only if `rawfile/mysql/runtime.json` exists (`:11`).
- For `['arm64-v8a', 183]` and `['x86_64', 62]`: a missing `libs/<abi>` directory is skipped (`:14`, `continue`).
- For a present directory: the four libraries must exist (`:15-20`, error `Oracle MySQL ${abi} runtime package is incomplete`), and each must be ELF64 little-endian with the right machine (`:21-32`).
- `:34-36` copies the **whole** `libs/<abi>` directory to `ohos/entry/libs/<abi>` with `fs.cpSync(..., { recursive: true })`.
- `:38-40` copies `rawfile/mysql` to `ohos/entry/src/main/resources/rawfile/mysql`.

**Required runtime layout, summarized.**

```text
<repo>/build/mysql-port/package/
  libs/arm64-v8a/libqfli_mysql.so
  libs/arm64-v8a/libqfli_mysql_server.so
  libs/arm64-v8a/libqfli_mysql_server_proto.so
  libs/arm64-v8a/libqfli_mysql_launcher.so
  rawfile/mysql/runtime.json
  rawfile/mysql/share/...
  rawfile/mysql/licenses/...
```

Plus the same four libraries under `libs/x86_64/` for as long as `abiFilters` contains `x86_64` (see Q7). [inferred from `native/CMakeLists.txt:46-56` and `ohos/entry/build-profile.json5:9`]

**Staging scripts.**

| Script | What it does | Portability |
|---|---|---|
| `native/mysql/package-runtime.cmake` | Producer side: writes `${QFLI_MYSQL_PORT_ROOT}/package/libs/arm64-v8a` and `rawfile/mysql` with `runtime.json` (version 8.4.6 plus file list) | Used when building the runtime, not by the app build [read] |
| `ohos/entry/hvigorfile.ts` | App-build-time copy into `ohos/entry` | Node, portable [read] |
| `tool/ohos/stage_mysql_x64.ps1` | Stages x86_64 libraries from WSL (`\\wsl.localhost\...`) into `build/mysql-port/package/libs/x86_64` and writes `staging.json` | Windows/WSL only [read] |
| `native/CI.md:49-50` | Manual instruction: "Extract `native-ohos-arm64.tar.gz` under `build/mysql-port/package/`" | Instruction, no script [read] |

No repository script stages the arm64 CI artifact into `build/mysql-port/package`. The native workflow itself uses a symlink for its own CMake check (`.github/workflows/native-build.yml:209-211`). [read]

**Flutter OHOS tool prerequisites** (local Flutter SDK sources under `D:\ProgramFiles\flutter_ohos\packages\flutter_tools`). [observed]

- `lib/src/commands/build_hap.dart:40-42`: `--target-platform` defaults to `ohos-arm64`; allowed `ohos-arm64`, `ohos-arm`, `ohos-x64`.
- `build_hap.dart:46-49,61`: `--codesign` flag, default on.
- `build_hap.dart:71-73`: exits with "No Hmos SDK found. Try setting the HOS_SDK_HOME environment variable." when `globals.hmosSdk == null` (`lib/src/globals.dart:78`).
- `lib/src/ohos/ohos_sdk.dart:291-325`: HmosSdk lookup order is config `ohos-sdk`, then `DEVECO_SDK_HOME`, then `HOS_SDK_HOME`, then `hdc` on `PATH`. `:338-381`: valid if it has `hmscore` and `openharmony` directories, or sub-directories with `sdk-pkg.json` `data.apiVersion`.
- `lib/src/ohos/hvigor.dart:97-110`: uses `ohos/hvigorw` if present, else `hvigorw` from `PATH`. No `hvigorw` is tracked under `ohos/`. [read]
- `hvigor.dart:120-127`: runs `ohpm install --all`.
- `hvigor.dart:140-157`: runs `hvigorw assembleHap -p product=<flavor> -p buildMode=<mode> --no-daemon` plus `-p FLUTTER_TARGET=...` and `-p TARGET_PLATFORM=ohos-arm64`.
- `lib/src/ohos/hvigor_utils.dart:32-92`: writes `ohos/local.properties` (`hwsdk.dir`, `nodejs.dir` from `NODE_HOME`, `flutter.sdk`, version name and code).
- `hvigor_utils.dart:183-216`: rewrites `ohos/package.json` and runs `npm install` in `ohos/`.
- `hvigor/src/plugin/flutter-hvigor-plugin.ts:55-56,469-478`: reads `ohos/local.properties` `flutter.sdk` and `.flutter-plugins-dependencies` `plugins.ohos`.
- `flutter-hvigor-plugin.ts:152-173`: overrides `@ohos/flutter_ohos` with `<flutter>/bin/cache/artifacts/engine/ohos-arm64-release/flutter_embedding_release.har` and `flutter_native_arm64_v8a` with `arm64_v8a_release.har`.
- `flutter-hvigor-plugin.ts:251-410`: runs `flutter assemble ... ohos_aot_bundle_release_ohos-arm64` and copies `flutter_assets` and `libapp.so` into `ohos/entry`.
- `hvigor/package.json`: devDependency `@ohos/hvigor` 5.2.2.

So the tools that must be on `PATH` are `hvigorw`, `ohpm`, `npm`/`node`, and a JDK, alongside a HarmonyOS SDK directory. [inferred from the above]

**Project wiring.** `ohos/hvigorfile.ts` uses `appTasks` plus `flutterHvigorPlugin(path.dirname(__dirname))`; `ohos/hvigorconfig.ts` calls `injectNativeModules(__dirname, path.dirname(__dirname))`. Both import from `flutter-hvigor-plugin`, which resolves through the generated `ohos/package.json`. [read]

**OHOS plugins in use** (`.flutter-plugins-dependencies`, generated): `path_provider_ohos` 2.2.1 (hosted on pub.dev per `pubspec.lock:327-333`) and `integration_test` (dev dependency). [observed + read]

### Q6. How `native-ohos-arm64` maps to the expected locations; extraction on Linux; `.gitignore` entries

**Artifact content.** Same packaging as Android (`package_native.py`): outer `SHA256SUMS` plus `native-ohos-arm64.tar.gz`, no wrapper directory. Package root is `$QFLI_MYSQL_PORT_ROOT/package` (`.github/workflows/native-build.yml:232-235`). [read]

```text
libs/arm64-v8a/libqfli_sql.so                 <- added by the workflow (:218)
libs/arm64-v8a/libqfli_mysql.so
libs/arm64-v8a/libqfli_mysql_server.so
libs/arm64-v8a/libqfli_mysql_server_proto.so
libs/arm64-v8a/libqfli_mysql_launcher.so
rawfile/mysql/runtime.json
rawfile/mysql/share/...
rawfile/mysql/licenses/...
ohos-sdk.json                                 <- (:219)
sdk-archive.sha256                            <- (:220)
CI_PROVENANCE.txt                             <- (:221-229)
LICENSE                                       <- (:234)
manifest.json, SHA256SUMS                     <- package_native.py
```

Library and resource layout is confirmed by `native/CI.md:52-61` and `.trellis/spec/backend/native-ci.md:25`. Whether `libs/arm64-v8a` holds additional dependency-closure libraries ("dependency closure" in the `native/CI.md:32` table) was not read from a real artifact. [read; closure content unverified]

**Mapping.** The tar root maps one-to-one onto `<repo>/build/mysql-port/package/` (`native/CI.md:49`). After extraction, `libs/arm64-v8a/*` and `rawfile/mysql/*` sit exactly where `native/CMakeLists.txt:46-56` and `ohos/entry/hvigorfile.ts:10` look. [read + inferred]

**Difference from the local staged state.** Locally `build/mysql-port/package/libs/arm64-v8a` holds the four MySQL libraries and no `libqfli_sql.so`; `libs/x86_64` holds four libraries plus `staging.json`. [observed] The CI artifact adds `libqfli_sql.so`, and `hvigorfile.ts:36` copies every file of that directory into `ohos/entry/libs/arm64-v8a`, while Hvigor's CMake step also builds `libqfli_sql.so` (`native/CI.md:63`: "The current app build still compiles the small SQLite NAPI target"). The result of having both was not run. `.trellis/spec/backend/ohos-audit-packaging.md:246-251` records a duplicate-library / `pickFirst` warning case for `libqfli_mysql.so`. [inferred, unproven]

**Extraction on Linux.** See "CI step sketch / OHOS".

**`.gitignore` entries hiding generated inputs.**

Root `.gitignore`: [read]

| Line | Pattern | Hides |
|---|---|---|
| 30 | `.flutter-plugins-dependencies` | Plugin list read by the hvigor plugin |
| 36 | `**/build/` | `build/mysql-port/package` (the runtime package), `build/ohos/hap` |
| 63 | `**/ohos/**/build/` | Hvigor outputs, including the HAP |
| 64 | `**/ohos/**/oh_modules/` | ohpm modules |
| 65 | `**/ohos/**/node_modules/` | npm modules (`flutter-hvigor-plugin`) |
| 66 | `**/ohos/**/.hvigor/` | Hvigor cache |
| 67 | `**/ohos/entry/libs/` | Staged Oracle libraries |
| 68 | `**/ohos/entry/src/main/resources/rawfile/mysql/` | Staged Oracle resources |
| 71 | `**/native/build/` | `native/build/mysql-android` (Android staging) |

`ohos/.gitignore`: `/node_modules`, `/oh_modules`, `/local.properties`, `**/build`, `/.hvigor`, `.cxx`, `**/BuildProfile.ets`, `**/oh-package-lock.json5`, `/package.json`, `/package-lock.json`, `flutter_assets`, `libapp.so`, `libflutter.so`, `libvmservice_snapshot.so`. [read]

`ohos/entry/.gitignore`: `/oh_modules`, `/build`, `/.cxx`, `GeneratedPluginRegistrant.ets`. [read]

### Q7. Unsigned HAP: what a CI copy of `ohos/build-profile.json5` must change; SDK API level; `abiFilters`

**Signing content of the tracked file.** `ohos/build-profile.json5`. [read]

- `app.signingConfigs` (`:3-30`) has two entries:
  - `default` (`:5`, type `HarmonyOS`): `certpath`, `profile`, `storeFile` point to `<private-signing-directory>/application.{cer,p7b,p12}`; `keyAlias` `debugKey`; plus `keyPassword`, `storePassword`, `signAlg`.
  - `releaseKey` (`:18`, type `HarmonyOS`): `certpath` `<private-signing-directory>/release.cer`, `profile` `<private-signing-directory>/release.p7b`, `storeFile` `<private-signing-directory>/release.p12`; `keyAlias` `suanxiwanjie`; plus `keyPassword`, `storePassword`, `signAlg`.
- `app.products[0]` (`:32-38`): `name` `default`, `signingConfig: "releaseKey"` (`:34`), `compatibleSdkVersion: "5.1.0(18)"` (`:35`), `runtimeOS: "HarmonyOS"` (`:36`), `targetSdkVersion: "6.1.1(24)"` (`:37`).
- `buildModeSet`: `debug`, `profile`, `release`. Module `entry`.

**Edit that the repository already uses for an unsigned build.** `tool/ohos/build_audit_hap.ps1:112-123`: [read]

```js
profile.app.signingConfigs = [];
for (const product of profile.app.products) delete product.signingConfig;
```

So the keys to change are:

1. `app.signingConfigs` -> empty array (removes both `default` and `releaseKey` with all `material` fields).
2. `app.products[*].signingConfig` -> key deleted (`:34`).

The same script also rewrites `app.bundleName` for the audit package; that part is specific to the audit build. It then builds with `flutter build hap --debug --target-platform <arch> --no-codesign --no-pub --target <target>` (`:131-132`) and reads `ohos/entry/build/default/outputs/default/entry-default-unsigned.hap` (`:142`). [read]

**Why `--no-codesign` is required with that edit.** `lib/src/ohos/hvigor.dart:326-335` (`checkOhosSignedInfo`) throws when `signingConfigs` is an empty list. It is called only when codesign is on (`hvigor.dart:433-435`). [observed]

**Output file.** `lib/src/project.dart:1305-1347` (`getSignedFile`): `ohos/entry/build/<flavor>/outputs/<flavor>/entry-<flavor>-{signed|unsigned}.hap`. `hvigor.dart:438-453` copies the bundle to `build/ohos/hap/<name>`. [observed]

Local outputs exist at `ohos/entry/build/default/outputs/default/entry-default-{signed,unsigned}.hap`, about 380 MB each. [observed]

**SDK API level.**

- Declared by the project: compatible `5.1.0(18)`, target `6.1.1(24)`, `runtimeOS` `HarmonyOS` (`ohos/build-profile.json5:35-37`; `ohos/entry/build-profile.json5:20`). [read]
- `ohos/oh-package.json5` and `ohos/hvigor/hvigor-config.json5`: `modelVersion` `5.1.0`. [read]
- The existing local release HAP's `module.json` records `minAPIVersion 50100018`, `targetAPIVersion 60101024`, `compileSdkType "HarmonyOS"`, `compileSdkVersion "26.0.0.105"`, `apiReleaseType "Release"`; `pack.info` records `compatible 18`, `target 24`. [observed]
- Local SDK used for that build: DevEco Studio 26.0.0.821, `sdk/default/sdk-pkg.json` `apiVersion` 26 (HarmonyOS 26.0.0, 26.0.0.105), with `hms` and `openharmony` components; hvigor 6.26.4, hvigor-ohos-plugin 6.26.4, ohpm 26.0.0.630, node v24.14.1, JBR OpenJDK 25.0.2, SDK CMake 3.28.2, OHOS clang 15.0.4. [observed]
- Device target named by the spec: MRT-AL10, API 26, arm64 (`.trellis/spec/backend/mysql-ohos-runtime.md`). [read]

The minimum SDK API level that still compiles `targetSdkVersion 6.1.1(24)` was not determined. The SDK must be at least API 24 to satisfy the target version. [inferred]

The native workflow uses a different SDK: `openharmony-rs/setup-ohos-sdk` version `6.1`, component `native` only, API 23 / 6.1.0.31 (`.github/workflows/native-build.yml:159-175`). That is an OpenHarmony native SDK, not a HarmonyOS SDK with `hms`. [read]

**`abiFilters`.** `ohos/entry/build-profile.json5:9`: `"abiFilters": ["arm64-v8a", "x86_64"]`. [read]

- `.trellis/spec/backend/ohos-audit-packaging.md:82-85` requires "hash-checked real native inputs for every ABI in `abiFilters`". [read]
- `native/CI.md:65`: "OHOS x86_64 is not built by this workflow." [read]
- With only the arm64 artifact staged and `abiFilters` unchanged, the x86_64 CMake configure reaches `native/CMakeLists.txt:51-56` and fails on the missing `libs/x86_64` libraries. [inferred, unproven]
- The existing local HAP contains both `libs/arm64-v8a` and `libs/x86_64` (eight libraries each, including `libapp.so` and `libflutter.so` for x86_64) although it is the output of the local release build. [observed] The hvigor plugin's default `TARGET_PLATFORM` is `[ohos-arm64, ohos-x64]` (`flutter-hvigor-plugin.ts:30-33`). [observed]

### Q8. Other machine-local absolute paths and generated files

| File | State | Machine-local content |
|---|---|---|
| `ohos/build-profile.json5` | Tracked | Six absolute signing paths under `<private-default-signing-directory>` and `<private-release-signing-directory>` (`:8,11,13,21,24,26`) [read] |
| `ohos/local.properties` | Ignored (`ohos/.gitignore`) | `hwsdk.dir=D:\\ProgramFiles\\Huawei\\DevEco Studio\\sdk`, `flutter.sdk=D:\\ProgramFiles\\flutter_ohos`, `nodejs.dir=...\\tools\\node`, version name and code. Written by the Flutter tool (`hvigor_utils.dart:32-92`) [observed] |
| `ohos/package.json` | Ignored | `flutter-hvigor-plugin: file:D:\\ProgramFiles\\flutter_ohos\\packages\\flutter_tools\\hvigor`. Rewritten by the Flutter tool (`hvigor_utils.dart:183-216`) [observed] |
| `ohos/oh_modules`, `ohos/entry/oh_modules` | Ignored | Links to `flutter_native_arm64_v8a` / `x86_64` hars, `integration_test` in the Flutter SDK, `path_provider_ohos` in the pub cache [observed] |
| `ohos/node_modules` | Ignored | npm install of `flutter-hvigor-plugin` [observed] |
| `ohos/entry/libs/` | Ignored | Copied by `hvigorfile.ts` [read] |
| `ohos/entry/src/main/resources/rawfile/mysql/` | Ignored | Copied by `hvigorfile.ts` [read] |
| `ohos/entry/src/main/resources/rawfile/flutter_assets/`, `libapp.so`, `libflutter.so` | Ignored | Written by `flutter-hvigor-plugin` [observed] |
| `GeneratedPluginRegistrant.ets`, `BuildProfile.ets`, `oh-package-lock.json5` | Ignored | Generated [read] |
| `.flutter-plugins-dependencies` | Ignored | Generated by `flutter pub get` [read] |
| `ohos/entry/.cxx/`, `ohos/.hvigor/` | Ignored | Caches. `.trellis/spec/backend/ohos-audit-packaging.md:118-123`: do not copy stale `.cxx`, `.hvigor`, `entry/libs`, module caches [read] |
| `ohos/entry/src/main/resources/rawfile/buildinfo.json5` | Tracked | Present in the built HAP [read + observed] |
| `ohos/hvigorw`, `ohos/hvigorw.bat` | Not present, not tracked | `tool/ohos/build_audit_hap.ps1` refuses to run if `ohos/hvigorw.bat` exists [read] |

Dependencies outside the repository: [read + observed]

- `../qfli_studio_core` (path dependency, plus `vendor/re_editor`). It depends on `path_provider_ohos ^2.2.1`.
- Flutter OHOS SDK. Local checkout `D:\ProgramFiles\flutter_ohos`, origin `https://gitcode.com/openharmony-tpc/flutter_flutter.git`. Git HEAD is detached at tag `3.27.5-ohos-1.0.1`, but the working tree has thousands of modified files and its content is of the `3.41.9-ohos-1.0.0` class: `CHANGELOG_OHOS.md` top entry `3.41.9-ohos-1.0.0`, `release-candidate-branch.version` `flutter-3.41-candidate.0`, Dart 3.11.5, changelog links to `https://gitcode.com/CPF-Flutter/flutter_flutter`, artifact base `https://flutter-ohos.obs.cn-south-1.myhuaweicloud.com` (`FLUTTER_OHOS_STORAGE_BASE_URL`). `flutter.version.json` still reports `3.27.5-ohos-1.0.1`. [observed]
- `pubspec.yaml:7` `sdk: ^3.11.5`; `pubspec.lock:538-539` `dart: ">=3.11.5 <4.0.0"`, `flutter: ">=3.27.0"`. `pubspec.lock` is tracked. [read]
- Environment set by the local wrapper `tool/ohos/build_audit_hap.ps1:84-89`: `NODE_HOME`, `JAVA_HOME`, `DEVECO_SDK_HOME` = `HOS_SDK_HOME` = `<DevEco>/sdk`, `npm_config_prefix`, cleared `OHOS_HOME` / `OHOS_SDK_HOME`, and `PATH` prefixed with node, `ohpm/bin`, `hvigor/bin`, `jbr/bin`, `sdk/default/openharmony/toolchains`. It also checks `.flutter_settings` `ohos-sdk`. [read]
- `.trellis/spec/backend/ohos-audit-packaging.md:73-81`: `.flutter_settings` `ohos-sdk` takes precedence; the SDK root is `<DevEco>/sdk` with `default/sdk-pkg.json`. `:118-123`: `--no-pub` does not suppress npm/OHPM setup. `:157-159`: Hvigor may strip shared objects. [read]

---

## Validation scripts already in the repository

### HAP

| Script | What it checks | Usable on a Linux runner as-is |
|---|---|---|
| `tool/ohos/inspect_audit_hap.py` (434 lines) | Static inspection of the **x86_64 debug audit** HAP under `build/ohos-audit/`. Unique and safe ZIP names; `module.json` bundle and entry; permissions exactly `ohos.permission.INTERNET` + `ohos.permission.READ_PASTEBOARD`; `pack.info` bundle; catalog assets byte-equal to `assets/content/sql_{examples,tutorials}.json` (126 examples / 372 scripts); audit sources in `kernel_blob`; Oracle resources (`runtime.json` version 8.4.6, 70 files, byte-equal to `build/mysql-port/package/rawfile/mysql`); ELF machine per ABI directory; required libraries (four MySQL libraries, `libqfli_sql.so`, `libflutter.so`, `libc++_shared.so`); SDK `llvm-strip --strip-all` transform identity; `NEEDED` resolution; private image `NEEDED == [libc.so]`; private exports; symbol closure. `--unsigned` skips signature verification | No. It hardcodes `llvm-*.exe` and `java.exe`, defaults `--sdk` to `D:/ProgramFiles/Huawei/DevEco Studio/sdk/default/openharmony`, and requires `build.json`, `metadata["architecture"] == "ohos-x64"` (`:237`), `app["debug"] is True` (`:272`), the audit bundle name pattern and `staging.json` [read] |
| `tool/ohos/test_inspect_audit_hap.py` (525 lines) | `unittest` suite for the inspector: source binding, package guards (catalog denominators, ambiguous ZIP names, non-ELF), permission set, signed and unsigned modes, CLI defaults, build lock cleanup | Tests the inspector, not a HAP [read] |
| `tool/ohos/test_build_audit_hap.py` (239 lines) | `unittest` suite for the Windows build wrapper: toolchain selection, environment restore, preflight rejections | Windows wrapper tests [read] |
| `tool/ohos/test_collect_curriculum_audit.py` (368 lines) | Not read in detail | Unknown |
| `tool/ci/audit_ohos_native.sh` | Works on the native package directory, not on a HAP: required files; exports `register_qfli_sql_module` and `qfli_sql_version`; ELF64 AArch64; `NEEDED` within packaged libraries plus `libc.so`, `libc++_shared.so`, `libace_napi.z.so`, `libhilog_ndk.z.so`, `libm.so`, `libdl.so`, `libpthread.so`; `libqfli_mysql_server_proto.so` `NEEDED == {libc.so}` | Yes, on Ubuntu with `llvm-18` (already run in `native-build.yml:233`). Could be pointed at an extracted HAP `libs/arm64-v8a` only after checking its required-file list against HAP layout [inferred] |

Pure functions in `inspect_audit_hap.py` that do not depend on Windows tools: `check_names`, `elf_machine`, `check_permissions`, `check_catalog`. [read]

Reference content of the existing local release HAP (`entry-default-unsigned.hap`, 122 entries): top-level `ets`, `libs`, `module.json`, `pack.info`, `pkgSdkInfo.json`, `resources`, `resources.index`; `libs/arm64-v8a/` holds `libapp.so`, `libc++_shared.so`, `libflutter.so`, `libqfli_mysql.so`, `libqfli_mysql_launcher.so`, `libqfli_mysql_server.so`, `libqfli_mysql_server_proto.so`, `libqfli_sql.so`; 73 entries under `resources/rawfile/mysql/`; `app.debug false`, `buildMode release`, `bundleName com.azurekiln.qfli.sql`, `versionName 1.0.0`, `versionCode 1000000`. [observed]

### APK

- No APK inspection script exists in the repository. `git grep -i` for `aapt2`, `apksigner`, `apkanalyzer`, `.apk` (outside `.trellis/tasks`) matches only `.trellis/spec/backend/mysql-android-runtime.md`. [read]
- That spec (section 8) names the manual checks: inspect the APK with `aapt2` and `apksigner` for package, version, ABI and `debuggable=false`; "Audit every final APK native input". [read]
- Input-side checks that exist: `native/mysql/android/stage.ps1` (ELF audit of the Oracle runtime) and `tool/ci/package_native.py check-android-sqlite <so> <abi>` (ELF64, machine, 16 KiB LOAD, exports `qfli_sql_execute` / `qfli_sql_result_free` / `qfli_sql_version` via `llvm-nm-18`, `NEEDED` within `libc.so` / `libm.so` / `libdl.so` via `llvm-readelf-18`). The second one takes any `.so` path, so it can be pointed at `lib/<abi>/libqfli_sqlite.so` extracted from an APK. [read + inferred]

### Dart tests

- `test/*.dart` (22 files) are host unit and widget tests. `integration_test/*.dart` (6 files plus `support/`) need a device or emulator. Neither inspects a packaged APK or HAP. [read, file list only]

---

## CI step sketch

These sketches assemble commands that were read from repository files. They were not executed. Items marked `# ASSUMED` are not backed by a repository file.

### Android (ubuntu-24.04, one ABI)

```bash
set -euo pipefail
ABI=arm64-v8a                 # or x86_64
TARGET=android-arm64          # or android-x64   (android/app/build.gradle.kts:67)
NDK="$ANDROID_HOME/ndk/27.0.12077973"            # native-build.yml:106

# 0. Layout: this repo and the sibling core repo side by side (pubspec.yaml path deps).
#    <work>/qfli_sql            <- this repository
#    <work>/qfli_studio_core    <- https://github.com/azurekiln2333/qflistudio-core.git (ref not pinned in this repo)

# 1. Toolchain.
sdkmanager --install 'ndk;27.0.12077973' 'cmake;3.22.1' 'platforms;android-36'   # versions: Q3; package ids ASSUMED
#    JDK >= 17; Flutter SDK with Dart >= 3.11.5 (see Unknowns); pwsh (preinstalled on hosted Ubuntu images: ASSUMED,
#    but audit_android_native.sh already calls pwsh on ubuntu-24.04).

# 2. Artifact. With actions/download-artifact the outer ZIP is already expanded into $DL.
#    With a manually downloaded ZIP:
DL="$RUNNER_TEMP/native-android-$ABI"
mkdir -p "$DL"
unzip -q "native-android-$ABI.zip" -d "$DL"      # yields native-android-$ABI.tar.gz + SHA256SUMS

# 3. Outer checksum (native/CI.md:19-20).
( cd "$DL" && sha256sum --check SHA256SUMS )

# 4. Inner archive into a new, empty directory (no wrapper directory in the tar).
PKG="$RUNNER_TEMP/native-android-$ABI-pkg"
mkdir -p "$PKG"
tar --no-same-owner -xzf "$DL/native-android-$ABI.tar.gz" -C "$PKG"

# 5. Inner checksum (native/CI.md:21).
( cd "$PKG" && sha256sum --check SHA256SUMS )

# 6. Stage. -Runtime is the mysql/ directory, not the package root.
pwsh -NoProfile -File native/mysql/android/stage.ps1 \
  -Abi "$ABI" \
  -Runtime "$PKG/mysql" \
  -ReadElf "$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf"   # file name inferred
#    Proven alternative: -ReadElf "$(command -v llvm-readelf-18)"   (tool/ci/audit_android_native.sh:10)

# 7. Expected result (android/app/build.gradle.kts:131-149).
ls native/build/mysql-android/jniLibs/$ABI/{libqfli_mysqld_exec.so,libqfli_mysql_launcher_exec.so,libqfli_mysql_bridge.so,libc++_shared.so}
ls native/build/mysql-android/assets/mysql-$ABI.{json,zip}

# 8. Build. --pub is required (.trellis/spec/backend/mysql-android-runtime.md section 8).
flutter build apk --release --pub --target-platform "$TARGET"

# 9. Output location: build/app/outputs/flutter-apk/app-release.apk   # ASSUMED: standard Flutter path;
#    android/build.gradle.kts:8-17 redirects the Gradle build dir to <repo>/build.

# 10. Inspection named by the spec (no repository script).
aapt2 dump badging build/app/outputs/flutter-apk/app-release.apk
apksigner verify --print-certs build/app/outputs/flutter-apk/app-release.apk
unzip -l build/app/outputs/flutter-apk/app-release.apk 'lib/*' 'assets/mysql-*'
```

For both ABIs in one APK: repeat steps 2-7 for the second artifact, then build with `--target-platform android-arm64,android-x64` (`native/mysql/android/README.md:49-62`).

### OHOS (arm64 only, unsigned)

```bash
set -euo pipefail

# 0. Same side-by-side layout with ../qfli_studio_core.

# 1. Toolchain on PATH: hvigorw, ohpm, node/npm, JDK; plus a HarmonyOS SDK directory.
export DEVECO_SDK_HOME=/path/to/sdk          # ASSUMED location; lookup order: ohos_sdk.dart:291-325
export HOS_SDK_HOME="$DEVECO_SDK_HOME"
export NODE_HOME=/path/to/node               # written to ohos/local.properties (hvigor_utils.dart:32-92)
unset OHOS_HOME OHOS_SDK_HOME                # as in tool/ohos/build_audit_hap.ps1:84-89
#    Flutter OHOS SDK of the 3.41.9-ohos class on PATH (see Unknowns).

# 2. Artifact: outer ZIP -> outer checksum.
DL="$RUNNER_TEMP/native-ohos-arm64"
mkdir -p "$DL"
unzip -q native-ohos-arm64.zip -d "$DL"      # skipped when actions/download-artifact already expanded it
( cd "$DL" && sha256sum --check SHA256SUMS )

# 3. Inner archive into a new, empty directory -> inner checksum.
PKG="$RUNNER_TEMP/native-ohos-arm64-pkg"
mkdir -p "$PKG"
tar --no-same-owner -xzf "$DL/native-ohos-arm64.tar.gz" -C "$PKG"
( cd "$PKG" && sha256sum --check SHA256SUMS )

# 4. Place at the location native/CMakeLists.txt:46-56 and ohos/entry/hvigorfile.ts:10 read.
mkdir -p build/mysql-port/package
cp -a "$PKG/libs" "$PKG/rawfile" build/mysql-port/package/
#    native/CI.md:49 extracts the whole tar there. Copying only libs/ and rawfile/ is a narrowing of that instruction.
#    The artifact's libs/arm64-v8a/libqfli_sql.so is copied too; see Unknowns item 3.

# 5. CI-local edits of the two build profiles (not committed).
node - <<'EOF'
const fs = require('fs');
// ohos/build-profile.json5 is JSON5; the repository wrapper parses it with a JSON5-capable reader
// (tool/ohos/build_audit_hap.ps1:112-123). The parser to use on Linux is ASSUMED.
EOF
#    Required changes:
#      ohos/build-profile.json5        app.signingConfigs = []                      (tool/ohos/build_audit_hap.ps1:112-123)
#      ohos/build-profile.json5        delete app.products[*].signingConfig         (same)
#      ohos/entry/build-profile.json5  buildOption.externalNativeOptions.abiFilters = ["arm64-v8a"]   (inferred; :9)

# 6. Build. --no-codesign is required once signingConfigs is empty (hvigor.dart:326-335, 433-435).
flutter build hap --release --pub --no-codesign --target-platform ohos-arm64

# 7. Outputs (project.dart:1305-1347; hvigor.dart:438-453).
ls ohos/entry/build/default/outputs/default/entry-default-unsigned.hap
ls build/ohos/hap/

# 8. Minimal inspection without the Windows-bound inspector.
unzip -l ohos/entry/build/default/outputs/default/entry-default-unsigned.hap 'libs/*'
unzip -p ohos/entry/build/default/outputs/default/entry-default-unsigned.hap module.json
```

What the Flutter tool does inside step 6, in order [observed in tool sources]: writes `ohos/local.properties`; rewrites `ohos/package.json` and runs `npm install` in `ohos/`; runs `ohpm install --all`; runs `hvigorw assembleHap -p product=default -p buildMode=release --no-daemon -p TARGET_PLATFORM=ohos-arm64 ...`; the hvigor plugin runs `flutter assemble ... ohos_aot_bundle_release_ohos-arm64`; `ohos/entry/hvigorfile.ts` stages the Oracle runtime; Hvigor configures `native/CMakeLists.txt` per ABI in `abiFilters`.

---

## Unknowns / must be proven by a real run

### Android

1. **Flutter SDK choice.** All local Android builds use the OHOS fork (`android/local.properties` `flutter.sdk=D:\\ProgramFiles\\flutter_ohos`). Whether stock Flutter 3.41.x (Dart 3.11.x) resolves and builds this project was not tested. `path_provider_ohos` is a hosted pub.dev package, and `pubspec.lock` requires `flutter >= 3.27.0`, `dart >= 3.11.5`. The `--pub` note in the spec is specific to the OHOS Flutter SDK.
2. **`llvm-readelf` file name** under `linux-x86_64/bin/` of NDK 27.0.12077973 is inferred. `llvm-readelf-18` from apt is the proven path.
3. **Content id stability.** `stage.ps1:31,79` hashes in `Sort-Object FullName` order. Whether Linux produces the same `mysql-<Abi>.json` id as Windows for identical bytes is unproven. Nothing read so far compares ids across machines.
4. **`cmake;3.22.1` and platform 36 package ids**, and the automatic download of missing SDK components by AGP on a runner, were not verified.
5. **Memory.** `android/gradle.properties:1` asks for an 8 GiB Gradle heap. Behaviour on a hosted runner is unproven; the spec lists low-memory settings.
6. **Artifact availability.** Artifacts expire after 14 days and come from a different workflow (`native-build.yml`, triggered by push to `ci/native-build-20261117` or `workflow_dispatch`). How a new workflow obtains them (same-run job, cross-run download with a run id, or a rebuild taking up to the 360-minute timeout) is not defined in the repository.
7. **Signing identity.** A release APK is debug-signed with a per-runner debug keystore. No release keystore is referenced anywhere in tracked files.
8. **Sibling repository ref.** No file in this repository pins a commit of `qfli_studio_core`.
9. **APK output path** (`build/app/outputs/flutter-apk/app-release.apk`) is the standard Flutter location and was not confirmed against a local output listing.

### OHOS

1. **HarmonyOS SDK and command-line tools on Linux.** `flutter build hap` exits without an `HmosSdk` (`build_hap.dart:71-73`) and needs `hvigorw`, `ohpm`, `node`. The repository only shows a Windows DevEco Studio installation and an OpenHarmony `native`-only SDK action (API 23). Whether a Linux HarmonyOS SDK (API 24 or higher, with the `hms` component, hvigor, ohpm) can be installed on a GitHub-hosted runner, and from where, was not verified. No web search tool was available.
2. **`abiFilters` versus the arm64-only artifact.** `ohos/entry/build-profile.json5:9` lists `x86_64`; no workflow builds OHOS x86_64 (`native/CI.md:65`). The expected `FATAL_ERROR` at `native/CMakeLists.txt:51-56` and the sufficiency of narrowing `abiFilters` to `["arm64-v8a"]` together with `--target-platform ohos-arm64` are inferred.
3. **Duplicate `libqfli_sql.so`.** The artifact ships `libs/arm64-v8a/libqfli_sql.so`; `hvigorfile.ts:36` copies it into `ohos/entry/libs/arm64-v8a`; Hvigor's CMake builds the same library name. Whether Hvigor fails, warns, or picks one is unproven. Locally the staged directory has no `libqfli_sql.so`.
4. **SDK version mismatch.** The artifact was built with OpenHarmony API 23 / 6.1.0.31 and Clang 18. The local app build used a HarmonyOS SDK API 26 with OHOS clang 15.0.4. `native/CI.md:114-115` states CI "does not claim the resulting binaries are byte-identical". Device acceptance of a HAP that combines them is not established (`native/CI.md:39-40`).
5. **Flutter OHOS SDK source and ref.** The local checkout's git tag (`3.27.5-ohos-1.0.1`) contradicts its content (`3.41.9-ohos-1.0.0` class, Dart 3.11.5). The exact repository, branch or tag that a runner must clone, and reachability of `https://flutter-ohos.obs.cn-south-1.myhuaweicloud.com` engine artifacts from GitHub runners, are unknown.
6. **JSON5 edit tool on Linux.** The proven edit is embedded in a Windows PowerShell wrapper. The parser and writer to use on a runner are not defined by the repository.
7. **`--release` unsigned build.** The repository's proven unsigned path uses `--debug --no-codesign --no-pub`. A `--release --no-codesign` unsigned build exists locally as an output file (`entry-default-unsigned.hap`, `buildMode release`), but the command that produced it is not recorded in a tracked file.
8. **Whether an unsigned HAP is installable or useful** to a recipient is outside what the repository states. `build_hap.dart:80-83` warns that the bundle must be signed manually before deployment.
9. **`dependency closure` content** of the real `native-ohos-arm64` artifact (extra libraries in `libs/arm64-v8a`, if any) was not inspected; no artifact was downloaded.
10. **`ohos/hvigor/hvigor-config.json5` `modelVersion 5.1.0`** against a newer or older hvigor on Linux is untested. The local hvigor is 6.26.4; the Flutter hvigor plugin declares `@ohos/hvigor` 5.2.2.

### Both

- No build, artifact download, or workflow run was performed for this research. Every command in "CI step sketch" is unexecuted.
- `tool/ohos/test_collect_curriculum_audit.py` and the scripts under `native/tests/` were listed but not read in detail.
