# Packaging research

## Conclusion

The existing SQL application pipeline already builds a release APK per Android ABI and verifies its native contents. It does not currently produce an OHOS `.app`, and the application matrix is blocked by the unsupported ARMv7 producer. No source, workflow, profile, or Git change was made during this research. This file is the only file changed by this worker.

The minimal implementation scope is:

1. Keep Android on `arm64-v8a` and `x86_64` only.
2. Preserve the existing release APK flow and strengthen package identity checks.
3. Build the OHOS HAP, then invoke the selected Hvigor `assembleApp` task with the empty source `signingConfigs`.
4. Package and verify both the unsigned `.hap` and `.app`.
5. Add `.github/release-artifacts.json` after the package names and artifact layout are implemented.

The ARMv7 issue must not be solved by adding `-latomic`, relaxing the pointer-size guard, accepting a stub, or weakening archive/runtime checks.

## Research basis

- SQL checkout: `30ceefa05b9f171f9bfd2391e375cf8b54dee06f`.
- Source rollout plan: `E:/MyNewProjects/QFLIProjects/qflistudio-next/.trellis/tasks/12-02-product-rollout/prd.md` at `b0cd70cc0a6a08c437032249c9b1980d25a6b089`.
- The latest plan ruling changes merged-worktree handling to move worktrees into `E:\MyNewProjects\Temp\ARecyclerBin\` without deleting them. It does not change the SQL packaging scope.
- Existing SQL dirty paths observed before this research were `.gitignore`, `.trellis/.version`, `.trellis/tasks/12-02-product-rollout/`, and untracked `icon/`. They are preserved and were not included in this research change.

## Existing Android APK path

### Build sequence

1. `app-build.yml` creates the matrix from `tool/ci/app_build.py plan`.
2. The workflow resolves one candidate input lock on a GitHub-hosted runner.
3. Android jobs download the locked native artifact and call `native/mysql/android/stage.ps1` through `app_build.py stage`.
4. `app_build.py build` runs Flutter with:

   `flutter build apk --release --target lib/main.dart --pub --target-platform <one ABI>`.

5. `app_build.py inspect` reads `build/app/outputs/flutter-apk/app-release.apk`.
6. The inspected APK is copied to `build/app-artifacts/app-android-<abi>/packages/`.
7. `finalize` verifies the recorded package size and SHA-256, writes `SHA256SUMS`, and the workflow uploads the complete artifact directory.

Relevant paths:

- Matrix and Android target mapping: `tool/ci/app_build.py:35-58`.
- Android build command: `tool/ci/app_build.py:697-726`.
- APK source path: `tool/ci/app_build.py:864-869`.
- APK native-library and resource inspection: `tool/ci/app_build.py:874-900`.
- APK signature inspection: `tool/ci/app_build.py:890-894`.
- Package inventory and checksums: `tool/ci/app_build.py:1106-1162`.
- Workflow upload: `.github/workflows/app-build.yml:272-285`.

### Existing Android verification

The current inspector checks:

- Required MySQL, Flutter, and SQLite shared libraries.
- One selected ABI directory.
- Android ELF class, machine, and 16-KiB `LOAD` compatibility.
- Android Oracle resource JSON and ZIP files.
- `apksigner verify --verbose --print-certs`.
- Declared Flutter assets against the checked-out SQL and core sources.
- Final package bytes against the manifest during finalization.

The current inspector does not explicitly verify the APK manifest `applicationId`. The Gradle source currently declares `com.azurekiln.qfli.sqlab` and adds `.integrationtest` only for integration builds. A release package verifier should bind the release APK to `com.azurekiln.qfli.sqlab` and reject an integration suffix.

The release APK is debug-key signed, not store-signed. This is consistent with the configured `SIGNING["android"]` state in `tool/ci/app_build.py:38-45`, but the artifact must continue to state that limitation. It is not a centrally signed store release.

## Current Android ABI bug and safe solution

The Android matrix currently contains `armeabi-v7a`, `arm64-v8a`, and `x86_64`:

- `.github/workflows/native-build.yml:85-88` includes all three native producer ABIs.
- `tool/ci/app_build.py:35` maps all three ABI names.
- `tool/ci/app_build.py:54` emits all three Android application rows.
- `tool/ci/app_inputs.lock.json:74-81` has no ARMv7 artifact ID, size, digest, producer job, or source revision.
- `native/mysql/android/README.md:3-6` states that the Oracle port requires a 64-bit ABI.
- `.trellis/spec/backend/native-ci.md:5-8` records that the pinned Oracle MySQL 8.4.6 rejects 32-bit pointers and that ARMv7 remains blocked.
- `native/mysql/android/android-toolchain.cmake:22-29` still contains ARMv7 plumbing, while `native/mysql/android/android-toolchain.cmake:42-45` only adds 64-bit atomic linkage for that unsupported target.

The upstream source guard is an intentional compatibility boundary. The prior hosted failure also recorded the upstream message that MySQL supports only 64-bit platforms. The current `all` native handoff requires the ARMv7 job to succeed before the app resolver can run. Therefore one unsupported producer prevents every application row, including valid Android 64-bit and OHOS rows.

### Safe scope-preserving disposition

- Treat ARMv7 as unsupported for this application rollout.
- Restrict the application matrix and native handoff to `arm64-v8a` and `x86_64` in the owner implementation.
- Regenerate a fresh hosted native input lock after the matrix decision. Do not hand-edit expired artifact metadata into the checked-in lock.
- Preserve `inspect_elf` and native package checks for the two supported 64-bit ABIs.
- Leave the upstream 64-bit guard intact.
- Do not claim ARMv7 support or create a placeholder ARMv7 package.

A real ARMv7 product requires a separate reviewed Oracle port or a different 32-bit-compatible engine. That is outside this rollout and outside the minimal packaging change.

## OHOS current state

### Profiles and identity

The tracked OHOS profiles already satisfy the source signing requirement:

- `ohos/build-profile.json5:3-4` has an empty `signingConfigs` array.
- No product signing reference is present in that file.
- `ohos/AppScope/app.json5:3` declares the unchanged bundle name `com.azurekiln.qfli.sql`.
- `ohos/entry/build-profile.json5:9-15` currently lists `arm64-v8a` and `x86_64`.
- `tool/ci/app_build.py:428-449` creates a runner-only sanitized profile, removes product signing and compile-SDK overrides, and narrows the entry ABI to `arm64-v8a`.

No source profile edit is required for the unsigned package. The runner must continue to use the sanitized copy and must not introduce credentials or change the bundle name.

### Existing HAP sequence

`app_build.py build` currently invokes:

`flutter build hap --release --target lib/main.dart --no-pub --no-codesign --target-platform ohos-arm64`

`app_build.py inspect` then reads:

`ohos/entry/build/default/outputs/default/entry-default-unsigned.hap`

The HAP inspection checks native libraries, the arm64 ELF machine, Oracle runtime resources, one SQLite library, and declared Flutter assets. It does not build or inspect an `.app` archive.

Relevant paths:

- OHOS build command: `tool/ci/app_build.py:722-724`.
- OHOS unsigned profile rewrite: `tool/ci/app_build.py:427-449`.
- OHOS HAP output path: `tool/ci/app_build.py:870-872`.
- OHOS HAP contents: `tool/ci/app_build.py:874-900`.
- OHOS application profile: `ohos/build-profile.json5`.
- Native staging into the entry module: `ohos/entry/hvigorfile.ts:7-33`.

### Required OHOS build change

After Flutter produces the HAP, the owner implementation must invoke the selected command-line toolchain's Hvigor executable in the OHOS project and run `assembleApp`. The invocation must use the same runner-selected toolchain as `setup-ohos`, not an ambient developer Hvigor installation. The source profiles remain unsigned.

The implementation should:

1. Resolve the runner's `hvigorw` path from the selected OHOS command-line tools.
2. Run `assembleApp` from the `ohos` project directory after the Flutter HAP build.
3. Discover the resulting `.app` under the selected OHOS build output, requiring exactly one non-empty candidate for the current product.
4. Copy the HAP and APP into the same inspected package directory with stable names.
5. Record both files in `manifest.json` and in the final `SHA256SUMS`.

The helper must not treat the HAP build as proof that `assembleApp` succeeded. A missing, empty, ambiguous, or malformed `.app` must fail the job.

## OHOS verification requirements

### HAP

Retain all existing native and asset checks. Add identity checks for the archive metadata:

- `module.json` must identify `com.azurekiln.qfli.sql`.
- The module must be the expected `entry` module.
- The HAP must not contain an unexpected ABI alongside `libs/arm64-v8a`.
- The required Oracle libraries and `libqfli_sql.so` must remain present exactly as required.
- The permission set must remain unchanged. The current module requests only `INTERNET` and `READ_PASTEBOARD`; this is an offline product policy, not permission to access remote databases.
- The unsigned package must remain explicitly marked unsigned in the manifest. No signature or device-acceptance claim is valid.

### APP

Verify the actual archive produced by `assembleApp`, rather than only checking its filename:

- Require a regular, non-empty archive.
- Reject duplicate or unsafe archive entries.
- Require the expected product identity `com.azurekiln.qfli.sql` in the app metadata or nested module metadata.
- Require at least one nested HAP for the `entry` module.
- Inspect each nested HAP with the same identity, ABI, native-library, asset, and permission checks.
- Reject a nested signed package when the build is required to be unsigned.
- Record the APP byte count and SHA-256 separately from the HAP.

The existing `tool/ohos/inspect_audit_hap.py` is for the separate SQL curriculum audit bundle and x86_64 audit package. It must not be reused as the production SQL package verifier without preserving its separate bundle and target contract.

## Native inputs and staging

### Android

The application job consumes `native-android-<abi>` artifacts from the native workflow. The native package contains the four Oracle runtime images, Android resources, licenses, provenance, and the separate SQLite library source output. `native/mysql/android/stage.ps1` validates Android ELF architecture, PIE interpreter, 16-KiB alignment, and allowed dependencies before staging `native/build/mysql-android`.

The app build then verifies the packaged APK. It does not silently accept a host MySQL installation or an unverified native directory.

### OHOS

The application job consumes `native-ohos-arm64`. `app_build.py stage` copies the Oracle runtime and rawfile tree into `build/mysql-port/package`, intentionally omitting `libqfli_sql.so` because the OHOS Hvigor/CMake path builds that library. `ohos/entry/hvigorfile.ts` copies the Oracle libraries and rawfile resources into the entry module and validates the Oracle ELF machine as 183.

The native and application stages therefore require a fresh arm64 artifact and a matching current application run. Expired or missing native evidence must be resolved on GitHub-hosted Actions. No local download or build is valid evidence.

## Current input blockers

1. **ARMv7 blocks the shared application matrix.** The unsupported ABI is still in the native matrix and app plan. Its checked-in native lock entry is unresolved.
2. **The checked-in native artifact lock is expired.** The arm64 Android, x86_64 Android, and OHOS native entries point to artifacts expiring on 2026-11-30. The approved rollout is dated 2026-12-02. A fresh hosted producer run and resolver output are required.
3. **OHOS has no APP build.** The current helper stops at `flutter build hap`; it has no `assembleApp` invocation, APP discovery, APP inventory, or APP inspection.
4. **OHOS package identity is not checked by `app_build.py`.** Native and asset checks exist, but production HAP bundle identity and release application identity are not bound by the inspector.
5. **Android application identity is not checked by `app_build.py`.** The Gradle declaration is known, but the packaged APK manifest is not compared with it.
6. **No `.github/release-artifacts.json` exists.** The central signer has no checked-in mapping for the APK, HAP, or APP workflow artifacts.
7. **No current application artifact proves this source.** Historical native and application research is not current rollout evidence. The next successful hosted run must bind the source revision, producer attempt, input lock, package hashes, and limitations.

## Minimal owner change set

This is a research recommendation only. No implementation was authorized or performed in this worker turn.

### Packaging helper and tests

- `tool/ci/app_build.py`
  - Remove unsupported ARMv7 from the application plan after the owner resolves the corresponding native workflow handoff.
  - Add the OHOS `assembleApp` call after the HAP build.
  - Add APP discovery and two-file package inventory.
  - Add APK application ID and OHOS bundle identity checks.
  - Preserve all existing native, content, asset, checksum, and provenance checks.
- `tool/ci/test_app_build.py`
  - Test the 64-bit-only matrix decision.
  - Test unsigned OHOS APP/HAP inventory and output selection with fixtures.
  - Test rejection of missing, duplicate, malformed, or identity-mismatched APP/HAP outputs.
  - Test Android package ID rejection for an integration-suffixed or foreign APK.

### Release descriptor

Add `.github/release-artifacts.json` only after the final artifact layout is fixed. The values must preserve:

- Android application ID: `com.azurekiln.qfli.sqlab`.
- OHOS bundle name: `com.azurekiln.qfli.sql`.
- Workflow: `.github/workflows/app-build.yml`.
- Android artifact family: `app-android-*`, restricted to supported 64-bit ABI outputs.
- OHOS artifact: `app-ohos-arm64`.
- APK, HAP, and APP file patterns that match the uploaded artifact directory rather than an assumed local path.

The descriptor must not claim store signing. The APK is debug-key signed by the current Gradle configuration. OHOS HAP and APP outputs are unsigned and require the central signing repository before distribution.

### Workflow boundary

This worker did not edit `.github/workflows/app-build.yml` or `.github/workflows/native-build.yml`, per the research-only instruction. The existing workflow still passes `all` to the reusable native workflow, so the owner must reconcile the ARMv7 exclusion in the reviewed implementation before a release run can reach the app jobs. No gate or CI run was dispatched here.

## Acceptance evidence for the eventual implementation

The owner should require one fresh PR-successful hosted run that records:

- Source revision and PR merge revision.
- Native producer job IDs, attempt numbers, artifact IDs, expiry, and API digests.
- Candidate input-lock SHA-256 and final checked-in lock decision.
- Android APK package ID, supported ABI, native-library inspection, `apksigner` output, package SHA-256, and debug-signing limitation.
- OHOS HAP and APP paths, bundle name, nested package identities, arm64 ELF checks, unsigned state, package SHA-256 values, and `SHA256SUMS` coverage.
- `assembleApp` command result and selected Hvigor toolchain identity.
- Explicit non-claims for installation, device execution, store signing, AppGallery acceptance, and ARMv7 support.

Local builds, tests, analyzers, package managers, dependency restore, SDK installation, artifact downloads, and workflow dispatch remain prohibited by the repository policy.
