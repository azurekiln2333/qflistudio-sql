# Mobile native builds on GitHub

`.github/workflows/native-build.yml` defines native-input builds for OHOS,
Android and iOS. It uses hosted runners without Flutter or `qfli_studio_core`.
It does not compile Windows or Linux distributions.

Status on **2026-11-27: PARTIAL, statically inspected, not cloud-validated**.
Configured targets and packaging paths below are not successful build, install
or device results for this frozen source. Historical artifacts do not validate
this working tree. ARMv7 remains required and blocked by Oracle's upstream
64-bit-only guard. No target removal, pointer-size spoof or guard bypass is
accepted. The default `all` and `android` orchestration therefore fail closed;
application packaging waits for all selected native producers.

## Run and download

Direct native runs use pushes to `ci/native-build-**` or `workflow_dispatch`.
The manual button requires the workflow on the default branch. For a manual
run, select `target`: `all` (default), `android`, `ohos`, or `ios`.
Selecting one platform retries its native jobs and corresponding source inputs.
Android still selects all three required ABIs, including blocked ARMv7.

Main pushes and pull requests targeting `main` enter through `app-build.yml`,
which calls this reusable workflow once for the selected platform. Desktop-only
app runs select no native producer. Direct native pushes select all platforms.
The reusable `none` target is not a manual choice.

1. Open https://github.com/azurekiln2333/qflistudio-sql/actions.
2. Select **Mobile native builds**, then a run and its source commit.
3. Inspect each job result. Successful platforms remain downloadable if another fails.
4. Sign in and download the named item under **Artifacts**.
5. Extract the Actions ZIP. Verify its outer `SHA256SUMS` before extracting
   the native `.tar.gz`, including the iOS archive.
6. Verify the inner `SHA256SUMS` from the extracted package directory.

Artifacts expire after **14 days**. Download accepted packages and their matching
source inputs for longer retention. This workflow does not publish GitHub Releases.
Every runtime archive contains per-file hashes and source/ABI provenance. Logs
upload separately even after a failure. Logs alone are not runtime packages.
Packages built with the license packaging step include the repository `LICENSE`
and upstream license notices. Check the run's source commit for older artifacts.

| Artifact | Native payload |
| --- | --- |
| `native-ohos-arm64` | SQLite NAPI, four Oracle libraries, dependency closure, resources and licenses |
| `native-android-armeabi-v7a` | Required ARMv7 Oracle/SQLite target; blocked, not a delivered runtime |
| `native-android-arm64-v8a` | ARM64 Oracle export under `mysql/`, SQLite under `sqlite/arm64-v8a/` |
| `native-android-x86_64` | x86_64 Oracle export under `mysql/`, SQLite under `sqlite/x86_64/` |
| `native-ios-sqlite` | XCFramework with device arm64 and simulator arm64/x86_64 static libraries |
| `native-source-inputs` | Pinned MySQL/OpenSSL archives, 57-path repository source/license/workflow allowlist, member report, provenance and checksums |
| `native-*-logs` | Build, audit and resource logs |

These are native dependencies, not APK, HAP, IPA or application installers.
Application packages come from a separate workflow. See
[Application packages](#application-packages-on-github).
Compilation and ABI/dependency checks do not establish device runtime acceptance.

## Hosted staging contract

The layouts and commands below describe GitHub-hosted staging only. Do not run
local dependency resolution, staging, builds or tests. Do not spoof hosted-runner
guards. Use a fresh runner directory and verify hashes before staging a package.
Preserve existing local database backups and accepted packages.

### OHOS

Extract `native-ohos-arm64.tar.gz` under `build/mysql-port/package/` after preserving
an existing package. Its layout is:

```text
libs/arm64-v8a/libqfli_sql.so
libs/arm64-v8a/libqfli_mysql.so
libs/arm64-v8a/libqfli_mysql_server.so
libs/arm64-v8a/libqfli_mysql_server_proto.so
libs/arm64-v8a/libqfli_mysql_launcher.so
rawfile/mysql/runtime.json
rawfile/mysql/share/...
rawfile/mysql/licenses/...
```

The application workflow is configured to compile the small SQLite NAPI target
on its hosted runner. The downloaded `libqfli_sql.so` records the native SDK
compilation check; app staging omits it so Hvigor builds that library. The Oracle image remains
`libqfli_mysql_server_proto.so`, not `server_private.so`.
OHOS x86_64 is not built by this workflow.
Platform libc, NAPI and the app's compatible C++ runtime remain platform inputs.

### Android

Keep `mysql/` separate from SQLite. The production stager rejects unexpected
Oracle ELF files. Stage each ABI with the existing script:

```powershell
./native/mysql/android/stage.ps1 -Abi arm64-v8a `
  -Runtime "$env:RUNNER_TEMP/native-android-arm64-v8a/mysql" `
  -ReadElf (Get-Command llvm-readelf-18).Source
```

The stager also accepts `-Abi x86_64` and `-Abi armeabi-v7a` with matching
inputs. ARMv7 ELF32 staging support does not resolve Oracle's 32-bit build block.
The stager validates architecture, interpreter, dependencies and 16 KiB alignment.
It writes `native/build/mysql-android/jniLibs` and `assets`. The SQLite plugin
still compiles its small C library from source. The separate SQLite binary is an
optional integration artifact; this task does not switch the plugin to prebuilts.

### iOS and macOS

`tool/ci/build-ios-sqlite.sh` uses Xcode to build retained SQLite 3.50.0 and the
project bridge. The current CocoaPods integration still compiles these sources.
The XCFramework is optional native input, not an automatically packaged Flutter app.
There is no iOS Oracle MySQL server host in this project. CI does not substitute
SQLite for MySQL or report an iOS MySQL result.

macOS uses official Oracle MySQL binaries. `native/mysql/macos/bundle.py` compiles
the project bridge/launcher, relocates dependencies and signs helpers. See
[macOS packaging](mysql/macos/README.md) for SDK directories and deployment checks.
Official binary availability does not establish helper/app sandbox acceptance.

The official MySQL 8.4.6 archives below returned HTTP 200 on 2026-11-17:

- ARM64: https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-macos15-arm64.tar.gz
- x86_64: https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-macos15-x86_64.tar.gz

This availability check did not download or verify the archives. Verify their
provenance before use. Inspect the encoded minimum OS before using the current
app's macOS 10.15 deployment setting; do not silently raise app compatibility.

## Inputs and limits

- MySQL 8.4.6 and OpenSSL 3.5.3 hashes match the existing native port scripts.
- Android uses NDK 27.0.12077973, API28, Clang18 and two compiler jobs.
- OHOS uses API23 SDK6.1.0.31 and Clang18. The SDK comes from the
  `openharmony-rs/ohos-sdk` mirror, not an official OpenHarmony GitHub mirror.
  CI checks its pinned archive checksum, installed metadata and required paths.
  The Linux release is 6.1.0.31; the local Windows SDK is 6.1.0.32. CI records
  this difference and does not claim the resulting binaries are byte-identical.
- Fresh runner trees and job timeouts bound builds. Disk, memory or time limits
  remain possible; actual logs determine the result.
- Keep corresponding source archives and licenses with redistributed runtimes.

## Local space

Remote builds avoid keeping local compiler object trees. They do not remove
existing files. `.dart_tool/flutter_build`, Gradle and Hvigor intermediates are
rebuildable caches. Old APK/HAP copies are historical outputs. `build/mysql-port`
also contains production database backups and accepted runtime packages. Never
remove that directory wholesale. The shared WSL disk also contains other projects.

## Workflow validation

Run actionlint, shell syntax checks, Python contracts and native package audits
on GitHub-hosted runners only after source publication and workflow approval.
This documentation closeout ran no tests, builds, downloads or dispatches.
Static inspection is not a native build pass. Real cloud builds and separate
device acceptance remain required.

# Application packages on GitHub

`.github/workflows/app-build.yml` defines QFLISQLab application packaging for
Android, OHOS, iOS, Linux, Windows and macOS on hosted runners. The helper is
`tool/ci/app_build.py`. The tracked input baseline is
`tool/ci/app_inputs.lock.json`; each packaging job uses the same checksum-bound
resolved candidate through `QFLI_APP_INPUTS_LOCK`. These implementation paths
remain unexecuted for this frozen delivery.

## Run and download

The workflow runs on pushes to `main` or `ci/app-build-**`, pull requests
targeting `main`, and `workflow_dispatch`. Its manual button requires the workflow
on the default branch. Select `platform`: `all` (default), `android`, `ios`,
`ohos`, `linux`, `windows` or `macos`. Empty push/PR input means `all`.
The planner selects the app matrix and only its required native platform.
iOS also builds the SQLite native package, but the app compiles SQLite sources.
Desktop-only runs skip native producers.

The shared resolver waits for every selected native job. Required ARMv7 currently
fails Oracle's unchanged pointer-size guard, so `all` and `android` cannot reach
any app packaging job. Targeted non-Android runs do not remove ARMv7 from scope;
they still require hosted validation. After resolution succeeds, app matrix jobs
use `fail-fast: false`, so one app failure need not cancel another.

1. Open https://github.com/azurekiln2333/qflistudio-sql/actions.
2. Select **Application packages**, then a run and its source commit.
3. Inspect producer, resolver and app job results; a shared-gate failure skips packaging.
4. Sign in and download an artifact only from a successful matching app job.
5. Extract the Actions ZIP. Run `sha256sum --check SHA256SUMS` in its root.
6. Read `manifest.json` for the signing state and the checks that ran.

Application packages, logs and `app-input-resolution` expire after **14 days**.
Selected Android Flutter intermediates expire after **7 days**. This workflow
does not publish GitHub Releases. The table lists configured outputs, not
artifacts produced or accepted by this frozen delivery.

| Artifact | Runner | Package | Signing state |
| --- | --- | --- | --- |
| `app-android-armeabi-v7a` (blocked) | ubuntu-24.04 | `QFLISQLab-<version>-android-armeabi-v7a.apk` | `debug_key_for_testing_not_store_release` |
| `app-android-arm64-v8a` | ubuntu-24.04 | `QFLISQLab-<version>-android-arm64-v8a.apk` | `debug_key_for_testing_not_store_release` |
| `app-android-x86_64` | ubuntu-24.04 | `QFLISQLab-<version>-android-x86_64.apk` | `debug_key_for_testing_not_store_release` |
| `app-ohos-arm64` | ubuntu-24.04 | `QFLISQLab-<version>-ohos-arm64-unsigned.hap` | `unsigned_requires_signing_before_device_installation` |
| `app-ios-arm64` | macos-15 | `QFLISQLab-<version>-ios-arm64-unsigned.xcarchive.zip` | `unsigned_requires_signing_before_device_installation` |
| `app-linux-x64` | ubuntu-24.04 | `QFLISQLab-<version>-linux-x64.deb` | `unsigned_debian_package` |
| `app-windows-x64` | windows-2025 | `QFLISQLab-<version>-windows-x64-setup.exe` | `unsigned_installer_and_executables` |
| `app-macos-arm64` | macos-15 | `QFLISQLab-<version>-macos-arm64.dmg` | `ad_hoc_application_not_notarized_unsigned_dmg` |
| `app-macos-x64` | macos-15-intel | `QFLISQLab-<version>-macos-x64.dmg` | `ad_hoc_application_not_notarized_unsigned_dmg` |
| `app-*-logs` | | Build and inspection logs, uploaded after a failure too | |

Each successful package artifact holds `packages/`, `reports/`, `licenses/`,
`manifest.json` and `SHA256SUMS`. The helper promotes packages only after
inspection. Failed jobs do not upload a successful app package; reports and the
manifest are uploaded when available. A separately uploaded Android intermediate
is not a successful app package or installation result.

### Selected Flutter intermediate

After an Android build, `flutter-intermediate-android-<abi>` contains only the
release AOT `app.so`, `manifest.json` and `SHA256SUMS`, staged in runner temporary
storage. The collector caps `app.so` at 256 MiB and binds its ELF target and
build evidence to the source, input-lock digest, ABI, repository, run and attempt.
It does not upload caches or the whole build tree. Non-Android intermediate
collection is not implemented; a desktop-only retry produces none. This remains
an acceptance gap, not removed scope. ARMv7 currently blocks `all`/Android runs
before this collection step.

## Inputs

- Flutter-OH tag `3.41.9+ohos-1.0.2` builds every platform. The app uses
  `TargetPlatform.ohos`, which upstream Flutter does not define.
- SQL checks out as `qfli_sql/`; `azurekiln2333/qflistudio-core` checks out as
  sibling `qflistudio-core/` at the published migration pin
  `1ae4674a4b153701b0c3b3ff04b1a1b77a318611`. The candidate must keep
  `migrationFinal=true`, recording core publication, not SQL test acceptance.
  Both workflows invoke the core preparation script in `ohos` mode after
  SDK bootstrap, preserving the OHOS view for every Flutter-OH platform.
  The Dart package remains `qfli_studio_core`, resolved from
  `../qflistudio-core`; `re_editor` resolves from its `vendor/re_editor`.
- Android and OHOS select fresh native producers from the same app workflow run.
  The resolver reads native artifact metadata, not ZIP bytes, and uploads one
  `app-input-resolution` candidate. Every app job checks its SHA-256 against
  the resolver output and persists `QFLI_APP_INPUTS_LOCK` through `GITHUB_ENV`
  before invoking packaging helpers. The tracked lock is not overwritten.
- The helper validates artifact ID, name, size, digest, expiry and the selected
  completed-success producer. Current-run provenance binds the exact parent
  workflow, hosted repository/run/event/attempt and actual checkout SHA.
  `headSha` identifies the API run head; `sourceSha` identifies the built event
  checkout, including a PR merge SHA. Artifact creation must fall within the
  producer job interval. Duplicate live names fail closed; stale retry bytes
  are not a fallback. Inner manifests bind target, source and run ID; they do
  not contain or require an inner `runAttempt`.
- Historical standalone native runs remain consumable only when the selected
  producer succeeds and all metadata/checksums validate, even if another job
  made the aggregate run fail. Expired inputs fail closed. Use an approved
  fresh hosted run and review its candidate rather than relabeling old inputs.
- Windows, Linux and macOS use the official Oracle MySQL 8.4.6 archives from
  `https://cdn.mysql.com/archives/mysql-8.4/`. Linux uses the generic
  `glibc2.28` minimal tarball, not the MySQL of the runner image.
- The OHOS command-line tools come from the `ErBWs/ohos-sdk` mirror release
  `26.0.0.821`, not from an official Huawei download. CI checks both part
  digests, the combined digest and the API version in the SDK metadata.
- The helper refuses an input that is absent from the candidate, lacks a required
  SHA-256 or artifact ID, or fails size, digest or provenance checks. All helper
  commands except `plan` require both `GITHUB_ACTIONS=true` and
  `RUNNER_ENVIRONMENT=github-hosted`. Never spoof these guards.

## What each package is

- **Android**: release APK for one ABI, signed with the debug key that the
  runner generates. Two runs produce different signatures. An APK from one run
  does not update an APK from another run. It is not a store release.
- **OHOS**: unsigned arm64 HAP. Sign it before device installation. P6 sanitized
  the tracked source to unsigned after private preservation; current source
  contains no signing credentials. Hosted-runner profile generation preserves
  product/module/build fields except for the explicit unsigned configuration,
  verified bundled compile-SDK default and `abiFilters` narrowed to `arm64-v8a`.
- **iOS**: unsigned `Runner.xcarchive` in a ZIP. It contains SQLite only; this
  project has no iOS MySQL host. It is not installable without Apple signing,
  and CI does not export an `.ipa`.
- **Windows**: Inno Setup `-setup.exe` embedding the inspected app and
  `qfli_mysql/`, not a renamed ZIP. The helper checks compiler success, nonempty
  output and the MZ header; it does not extract or install the EXE. The installer
  and executables are unsigned. The host needs Windows x64 and the Microsoft
  Visual C++ 2015-2022 x64 runtime. Installation and SmartScreen acceptance
  remain unvalidated.
- **Linux**: unsigned amd64 `.deb` with the app under `/opt/qflisqlab`, a launcher,
  desktop entry, icon and license. The helper builds and extracts it with
  `dpkg-deb` and compares the bundle. It declares Ubuntu 24.04 or compatible
  glibc 2.39/GTK3 t64 host requirements. Dependency inspection runs `ldd` on
  exactly the Oracle bridge, `mysqld` and launcher; full Flutter/plugin/bundle
  dependency closure and installation remain unvalidated.
- **macOS**: `.dmg` containing `QFLISQLab.app` and an Applications shortcut, one
  architecture per package. The helper verifies the image, mounts it read-only,
  compares the app and checks its signature. The app is ad hoc signed; the DMG
  is unsigned and the app is not notarized. Installation and Gatekeeper
  acceptance remain unvalidated. Do not disable platform security globally.

### macOS minimum OS

The tracked Xcode project keeps `MACOSX_DEPLOYMENT_TARGET = 10.15`. Oracle
publishes MySQL 8.4.6 for macOS 15 only, and `bundle.py` rejects an Oracle
binary that needs a newer OS than the deployment target. The CI job reads the
minimum OS from the Oracle Mach-O files and passes it as
`FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET` for that build only. The CI macOS
package therefore requires the applied deployment target, not an assumed 10.15.
The manifest's `macos` object records `oracleMinimumOS`,
`appliedDeploymentTarget` and `trackedProjectTargetUnchanged`. Inspection checks
the app's minimum OS against that applied target. The job fails if the build
changes the protected Xcode project.

## Limits

- Source implements architecture, declared-asset, required-file and applicable
  signature checks, plus packaged `mysqld --version` on Windows/Linux. Those
  checks and the new hosted-only test definitions have not run for this frozen
  delivery. No job establishes package installation, device/emulator execution
  or the packaged app's real database lifecycle. Read `checksRun` and
  `checksNotRun`; a definition is not a pass.
- Desktop installer creation is implemented, not hosted-validated or accepted
  on target hosts. Store signing, macOS notarization, Windows installer execution
  and full Linux dependency closure remain open.
- Required ARMv7 remains blocked by Oracle MySQL 8.4.6's unchanged 64-bit-only
  pointer-size guard. No supported ARMv7 runtime or default-all pass is claimed.
- Non-Android Flutter intermediate collection remains unimplemented.
- iOS remains SQLite-only. Unsigned iOS/OHOS outputs require signing and
  provisioning before device installation. OHOS x86_64 app packages are not built.
- Final core migration and signing-history/source-publication decisions
  remain separate owner gates. No current six-platform cloud or install result
  follows from historical input-resolution or native artifacts.

## Desktop install layout

`native/mysql/desktop/CMakeLists.txt` installs under `QFLI_MYSQL_INSTALL_DIR`
(default `qfli_mysql`, relative to the install prefix). The Flutter Windows
runner sets its install prefix to a generator expression, so
`native/windows/CMakeLists.txt` passes an absolute destination next to
`qfli_sql.exe`. Oracle directories install with their source permissions, so
`mysqld` keeps its executable bit on Linux. In a standalone
`cmake --install --prefix` tree the bridge import library now installs to
`qfli_mysql/lib/` instead of `lib/`. Every other path is unchanged.

## Workflow validation

Run helper tests, workflow validation and platform packaging on GitHub-hosted
runners only after review and source-publication approval. Keep artifacts on
GitHub and record the immutable source/core revisions, run IDs, job conclusions,
checksums and signing limits. Do not count failed or skipped jobs as passes.
This documentation closeout used read-only text/hash inspection and made no
workflow or code changes. Hosted execution, installer/device acceptance and the
explicit gaps above remain pending.
