# Mobile Native CI

## 1. Scope / Trigger
Applies to .github/workflows/native-build.yml and tool/ci orchestration.
Build OHOS arm64, Android arm64-v8a/x86_64 and iOS SQLite on hosted runners.
ARMv7 plumbing exists but pinned Oracle MySQL 8.4.6 rejects 32-bit pointers.
Default all/Android remains blocked until an explicitly reviewed port or scope
decision. Do not remove the upstream guard or call this target supported.
Do not build desktop engines when official upstream binaries are available.

## 2. Signatures
- bash tool/ci/build_android_native.sh
- bash tool/ci/build-ios-sqlite.sh <fresh-output-directory>
- bash tool/ci/audit_android_native.sh <package> <abi>
- bash tool/ci/audit_ohos_native.sh <package>
- python3 tool/ci/package_native.py package <root> <destination> <target>
- QFLI_BUILD_JOBS defaults to 1 in native scripts; CI sets 2.
- workflow_dispatch input target is all (default), android, ohos or ios.
  The main/PR app workflow calls selected reusable native producers. Dedicated
  native-branch and manual runs retain targeted native retries. See the workflow
  for the exact trigger filters; do not duplicate main builds in both workflows.

## 3. Contracts
Reuse pinned MySQL8.4.6/OpenSSL3.5.3 archives and existing target patches.
Verify hashes before extraction. OHOS SDK API23/6.1.0.31 for Linux (the local Windows SDK is 6.1.0.32) is checked separately
from mirror archive provenance. Preserve SDK/compiler overrides in CMake
try-compile contexts. Android uses NDK27/API28 and validates 16 KiB ELF loads.
Android package/mysql is the exact Oracle stager input; SQLite stays separate.
OHOS exports libs/arm64-v8a plus rawfile/mysql. iOS exports a static XCFramework
with one device and one universal simulator library. It is SQLite only.
Runtime artifacts contain manifests/checksums and use tar for Unix modes.
New packages include the repository LICENSE unchanged alongside upstream notices.
The manifest and SHA256SUMS cover that license, as they cover other packaged files.
Logs upload on failures; incomplete runtimes never upload as successful packages.

## 4. Validation / Errors
Bad source hash, SDK metadata, ABI, dependency or missing required file fails.
Existing iOS output directory fails without deleting it. Failed tee pipelines
must fail the workflow (explicit bash pipefail). Artifacts expire after 14 days.
Audit every packaged OHOS shared library after adding SQLite NAPI. Each dependency
must be packaged or be an allowed platform library. The private Oracle image must
depend only on libc.so. An earlier Oracle-only export check does not cover SQLite.

## 5. Good / Base / Bad
Good: download verified Oracle native output and stage through production scripts.
Base: compilation and ABI checks pass, device execution remains unverified.
Bad: claim iOS MySQL support from a SQLite XCFramework or delete all build/ data.

## 6. Tests Required
Actionlint, shell syntax, Python compilation, package hash/archive inspection,
real GitHub cross-build results, and production ELF/staging audits. Check iOS
platform triples and XCFramework slices, not architecture alone.
Record each Mach-O slice's actual minimum OS. Xcode 16.4 emits an iOS 14.0
minimum for the arm64 simulator slice even when the requested target is 13.0;
the device arm64 and simulator x86_64 slices retain 13.0. The requested compiler
target alone does not establish the minimum encoded in every object.
Pass the input file before lipo -verify_arch. That option consumes following
arguments as architecture names, so a trailing filename is rejected by Apple lipo.

## 7. Wrong vs Correct
Wrong: invoke git push directly or publish to mirror push URLs.
Correct: configure GitHub only and submit the reviewed full SHA to the orchestra gate.
Wrong: delete build/mysql-port wholesale as a cache.
Correct: preserve runtime packages and production database backups there.
Wrong: lipo -verify_arch arm64 path/to/lib.a.
Correct: lipo path/to/lib.a -verify_arch arm64.

## 8. Application packages
Applies to .github/workflows/app-build.yml, tool/ci/app_build.py,
tool/ci/test_app_build.py and tool/ci/app_inputs.lock.json.

### Signatures
- python tool/ci/app_build.py plan --platform <all|android|ios|ohos|linux|windows|macos>
- python tool/ci/app_build.py <setup-flutter|setup-ohos|stage|build|inspect>
- python tool/ci/app_build.py finalize --job-status <status>
- Options: --platform, --arch (defaults QFLI_PLATFORM, QFLI_ARCH), --output-dir,
  --work-dir, --flutter-root.
- workflow_dispatch input platform is all (default) or one platform. An empty
  value (push event) means all.

### Contracts
- The plan job prints the matrix. A job-level if cannot read matrix, so the plan
  job is what lets one selected platform skip every other runner.
- Matrix entries carry platform, arch, runner and artifact (app-<platform>-<arch>).
- The Flutter-OH tag in the lock builds every platform. Non-OHOS jobs run
  flutter config --no-enable-ohos; otherwise pub get demands an OHOS SDK.
- The app and qflistudio-core check out side by side (qfli_sql/, qflistudio-core/).
  The workflow ref of the core must equal core.commit in the lock.
- The lock is the only place for URLs, sizes, digests and revisions. The helper
  refuses an input with a missing or null sha256 or artifact id.
- Android and OHOS download native runtime artifacts by locked artifact id with
  GITHUB_TOKEN (permissions: actions: read). Check the ZIP digest, the outer
  SHA256SUMS, then the inner SHA256SUMS. The token never reaches a command line,
  a log or the manifest.
- stage, build and the OHOS profile edits write into the checkout. They require
  GITHUB_ACTIONS=true and RUNNER_ENVIRONMENT=github-hosted. They never delete
  build/mysql-port content.
- OHOS: the CI checkout removes signing configuration and narrows abiFilters to
  arm64-v8a. The staged package omits libs/arm64-v8a/libqfli_sql.so because
  Hvigor builds that library. Current source must contain no signing credentials;
  runner profile generation is separate from historical signing remediation.
- Android: one ABI per job, flutter build apk --pub, the Gradle gate stays active.
- macOS: the tracked project keeps 10.15. CI passes max(Oracle minimum OS, 10.15)
  as FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET and records both values. Never --ci.
- Linux: the Oracle generic tarball is QFLI_ORACLE_HOME. The runner's MySQL is
  not an input.
- Desktop install: native/mysql/desktop installs under QFLI_MYSQL_INSTALL_DIR.
  The Flutter Windows runner's install prefix is a generator expression, so
  native/windows passes an absolute destination, including for ARCHIVE.
  install(DIRECTORY) uses USE_SOURCE_PERMISSIONS to keep executable bits.
- Artifact layout: packages/, reports/, licenses/, manifest.json, SHA256SUMS.
  The package moves into packages/ only after inspection passes.
- Desktop installers are Inno Setup EXE, Linux DEB and macOS DMG. Source
  implementation does not prove successful generation, installation or signing.
- Current-run native identity, candidate-lock handoff, source allowlists and
  bounded intermediate evidence follow [Cloud execution](./cloud-execution.md).
- The manifest records the signing state, checksRun and checksNotRun. Device
  runtime and installation are always listed as not run.

### Validation / Errors
- Unknown platform selection, lock mismatch, missing required file, wrong
  architecture or a changed Xcode project fails the job.
- A failed job removes packages/ and SHA256SUMS and keeps reports/. The package
  upload runs only on success. The logs upload runs always.
- Expired native artifacts fail with a message that names the fix.

### Wrong vs Correct
Wrong: hardcode a URL or digest in the helper or the workflow.
Correct: add it to app_inputs.lock.json and read it from there.
Wrong: use relative install destinations under the Flutter Windows runner.
Correct: pass QFLI_MYSQL_INSTALL_DIR as an absolute generator expression.
Wrong: report a debug-signed APK or an unsigned HAP as a release package.
Correct: state the signing state in the manifest and the job summary.
