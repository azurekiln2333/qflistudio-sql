# Workflow and native ABI delivery - PARTIAL

Frozen for static review on 2026-11-27 at 13:42 +08:00.
Task: `.trellis/tasks/11-26-github-canonical-sync`.
Owner: Herdr `w62:p3`. Reviewers: `w62:p4`, `w62:p1`.
Source HEAD: `77ccdd1913ea6992b482cb37726e24ad76d6ecec`.

## Status and boundaries

PARTIAL, not an approved or executed cloud delivery. The user explicitly keeps
ARMv7 in scope and keeps the upstream guard. No silent target removal, pointer-size
spoofing or upstream guard bypass was made. No new task was created or activated.

No local product build, test, dependency install, artifact download, workflow
dispatch, commit or push ran. Static reads, Git diffs, Python AST parsing, YAML
parsing and file hashes ran. No actionlint or shell/product execution is claimed.
The new tests are for GitHub-hosted execution and were not run locally.

Peer-owned `tool/ci/app_build.py`, `tool/ci/test_app_build.py`,
`tool/ci/app_inputs.lock.json`, README/policy files, and
`ohos/build-profile.json5` were not edited. No signing values were opened or
printed. Existing shared working-tree changes were retained.

## Exact workflow/native delivery paths

The first group includes p3 ABI work already present at session entry and retained
in this delivery. Source hashes below identify the complete review snapshot, not
a claim that every line was newly changed in this continuation.

- `.github/workflows/app-build.yml`
- `.github/workflows/native-build.yml`
- `android/app/build.gradle.kts`
- `native/mysql/android/android-toolchain.cmake`
- `native/mysql/android/build-openssl.sh`
- `native/mysql/android/configure.sh`
- `native/mysql/android/export-runtime.sh`
- `native/mysql/android/stage.ps1`
- `tool/ci/build_android_native.sh`
- `tool/ci/package_native.py`
- `tool/ci/package_native_sources.py`
- `tool/ci/package_flutter_intermediate.py`
- `tool/ci/test_native_source_policy.py`
- `tool/ci/resolve_app_inputs.py`
- `tool/ci/test_resolve_app_inputs.py`
- `tool/ci/test_flutter_intermediate.py`
- This delivery note only under task research.

## Implemented contracts

### Orchestration and candidate lock

- Main pushes and PRs targeting main enter through `app-build.yml`.
- Native workflow remains reusable, manually dispatchable, and directly runnable
  on `ci/native-build-**`. This avoids duplicate main/PR native producers.
- Empty push/PR native TARGET is handled like all in the provenance handoff.
- The app planner selects only the requested native platform, or none for desktop.
- Successful selected native jobs expose the current run ID. The resolver queries
  metadata, not native ZIP bytes, and emits `app-input-resolution`.
- Every packaging matrix job downloads that same candidate into `runner.temp`,
  compares its SHA-256 with the resolver job output, and exports
  `QFLI_APP_INPUTS_LOCK` through `GITHUB_ENV` before every packaging helper.
- Core checkout is the sibling `qflistudio-core`, pinned to tested baseline
  `476a30acee21dc486ee2849dd8064a7be665e4d5`. Candidate verification requires
  `migrationFinal=false`. This is not final migration acceptance.

### Native source data-handling gate

- Removed full-HEAD source archiving. `package_native_sources.py` uses 57 exact
  source/license/workflow paths, without recursive directory inclusion.
- Retains SQLite sources, bridge sources, Android/OHOS scripts and toolchains,
  patches, native headers, host generator scripts, required OHOS NAPI sources,
  packaging/audit helpers, native workflow and LICENSE.
- Pinned upstream MySQL/OpenSSL complete source archives remain alongside the
  repository allowlist archive.
- Hosted checks bind checkout to event SHA, require every allowlisted path to be
  a tracked regular file, and inspect every final tar member. Missing, extra,
  symlink or duplicate members fail before successful upload. Signing profiles,
  credential/key files, device logs, Trellis state and build outputs are rejected.
- Source upload is six explicit paths. Outer SHA256SUMS covers all three archives,
  `source-members.json` and `PROVENANCE.txt`.
- The new helper must be included in a future user-reviewed source commit before
  cloud execution; this dispatch does not stage or commit it.

### ARMv7 plumbing and OHOS naming

- Android workflow/Gradle/OpenSSL/export/staging and SQLite ELF audit cover
  `armeabi-v7a` in addition to arm64-v8a and x86_64.
- Toolchain separates Clang `armv7a-linux-androideabi`, NDK sysroot
  `arm-linux-androideabi`, and compiler-runtime directory `arm`.
- ELF32 staging uses ARM machine 40, 32-bit program headers and `/system/bin/linker`.
  Existing 16 KiB LOAD checks remain, and empty LOAD/program tables are rejected.
- Read only the central directory of preserved historical
  `build/mysql-port/artifacts/entry-normal-main-20261009.hap`: it contains
  `libs/arm64-v8a/libqfli_mysql_server_proto.so` (59,211,040 bytes) and
  `libqfli_sql.so`. Producer `native/mysql/package-runtime.cmake` and
  `tool/ci/audit_ohos_native.sh` require those names. No `server_private.so`
  producer exists. p2 owns the app validation mapping and was given this evidence.
  This historical listing is not a fresh cloud or device pass.

### PR/retry provenance and intermediate identity

- Current-app resolver accepts only exact `.github/workflows/app-build.yml` with
  current hosted repository/run/event/attempt identity and actual checkout HEAD.
- `headSha` is REST run/artifact head. `sourceSha` is the actual built event
  checkout `GITHUB_SHA`. PR payload head must equal REST head, and payload merge
  SHA must equal checkout SHA. Push/dispatch API head must equal checkout SHA.
- Fresh entries include integer `runAttempt`. API run and completed successful
  producer attempts must match the current runner attempt. Current producer name
  must be exactly `Fresh native inputs / Android native (<abi>)` or
  `Fresh native inputs / OHOS native (arm64)`, with no self-hosted label.
- Artifact created_at must be within the selected producer's started_at and
  completed_at interval, and its run/head identity must match. Duplicate live
  artifact names fail closed; use a fresh run rather than stale rerun bytes.
- p2 implements the matching consumer and native inner-manifest source validation.
  Native inner manifests do not yet contain runAttempt. No producer change was
  made; p2 was told not to require that absent inner field.
- Selected Flutter intermediate is only Android release AOT
  `build/app/intermediates/flutter/release/<abi>/app.so`, capped at 256 MiB.
  It must be a regular non-symlink matching ELF target. Build evidence must match
  platform, source, lock digest, ABI, repository, run ID and run attempt.
- Intermediate upload contains only app.so, manifest.json and SHA256SUMS in a
  fresh runner-temp directory. It never uploads caches, the whole build tree or
  local properties. It is not an installable app.

## Artifact names and retention

Configured names, not outputs produced by this uncommitted dispatch:

| Artifact | Retention | Purpose |
| --- | --- | --- |
| `native-source-inputs` | 14 days | Verified upstream archives, allowlisted repo source, member report/provenance/checksums |
| `native-android-armeabi-v7a` | 14 days | Required but blocked by upstream 64-bit-only Oracle gate |
| `native-android-arm64-v8a` | 14 days | Native Oracle/SQLite runtime |
| `native-android-x86_64` | 14 days | Native Oracle/SQLite runtime |
| `native-ohos-arm64` | 14 days | Native OHOS runtime |
| `native-ios-sqlite` | 14 days | SQLite XCFramework only, not iOS MySQL |
| `native-android-<abi>-logs`, `native-ohos-arm64-logs`, `native-ios-sqlite-logs` | 14 days | Native build/audit diagnostics |
| `app-input-resolution` | 14 days | One shared resolved candidate lock and evidence |
| `app-<platform>-<arch>` | 14 days | Inspected package and provenance |
| `app-<platform>-<arch>-logs` | 14 days | Per-target reports/manifest |
| `flutter-intermediate-android-<abi>` | 7 days | Bounded selected AOT intermediate, separate from final app/logs |

App rows are Android three ABIs, iOS arm64, OHOS arm64, Linux x64,
Windows x64, and macOS arm64/x64. Non-Android intermediate collection is not
implemented. A desktop-only retry produces no Flutter intermediate; use an
Android/full run for the selected intermediate acceptance item.

## Unresolved gates and exact pending work

1. ARMv7 real Oracle support is blocked. Existing extracted source evidence is
   `D:/MyNewProjects/qfli_sql/build/mysql-port/mysql-8.4.6/CMakeLists.txt:679-687`.
   Line 680 checks void-pointer size. Lines 685-687 fail unless it equals 8 with
   `MySQL supports only 64-bit platforms.` Existing Android patches do not change
   this. A separately reviewed 32-bit port or explicit product decision is needed.
   Current all/Android runs fail closed; all app packaging waits for every
   selected native producer. Do not report ARMv7 complete from plumbing alone.
2. p2 consumer provenance changes require its own final read-back and p4 cross-file
   review. At final inspection p2 had removed the unsupported inner-manifest
   runAttempt requirement. API/event/source/attempt checks still need hosted proof.
3. No new cloud tests, actionlint, cross-build, source tar inspection, candidate
   handoff or intermediate upload has executed. Run existing cloud-validation
   contract discovery and approved platform workflows only after user review and
   source publication authorization. Do not fetch old artifact bytes locally.
4. Final core migration SHA remains unavailable. Keep the tested baseline and
   migrationFinal=false until separately reviewed final coordination.
5. Existing tracked OHOS signing/history concerns remain a separate publication
   decision. This task did not read/print values, alter the profile or rewrite history.

## Freshness evidence

- Python AST parsed only for the six owned Python helper/test files.
- Both workflow YAML files parsed only; this is not actionlint validation.
- `git diff --check` passed for owned tracked files. New files were inspected for
  trailing whitespace. Git emitted LF-to-CRLF notices, not whitespace errors.
- Input lock unchanged SHA-256:
  `cf9d3908ab7e64b31ed8b0dbc9b9087b7e23a5f3d4c83f8460ea2cf7bd8f8a84`.
- Protected OHOS profile unchanged SHA-256:
  `898090821e7387a494d9fb332ba04405296170fed09086ccfff1d2941f66e598`.

```text
539542401a707ff38c6940c03c405e14460ac9acf113818f2a8a008fdc2d9979  .github/workflows/app-build.yml
1db4d043dc1c2934f224ae88e60451b1fabefd7edba3dd357fca23e5afe33970  .github/workflows/native-build.yml
137a8dffe4c557b683825dc9d42958bf51137267aa0a0989292202f5b9a55d87  android/app/build.gradle.kts
d21b7a92a3232add09158a59c2a7dbf319d66b6aeb7b8e5ab31251c6a37a6a6c  native/mysql/android/android-toolchain.cmake
6f11f8eb02e0c4d8d2904331879b584f664328ebab10fa0c2f49c2e73dedcfc6  native/mysql/android/build-openssl.sh
e0091e4fda3638b242891ec329ccdc65101c45cbfc399312880687a9e9c61478  native/mysql/android/configure.sh
cf93f4e8b0c7ed333ab7b3fe9eeb3a8c6666f5623966e37a690ac13cba86ac75  native/mysql/android/export-runtime.sh
67db2bd8787d8f64247fab9f5cf8c5c478247f79e1fe4a3b2eafe1bec9be9f93  native/mysql/android/stage.ps1
d0cd5baef44d87ad47f7ca343ceb534f3d61a15cd3c4acc9e640a8ba950ae932  tool/ci/build_android_native.sh
c931d9a381ffb449dbc6d697d28583b3c46565d5acd4c349859fff61c40750fc  tool/ci/package_native.py
4ea8432722aeda208f6c1f3b500625f2fe41b0062e74bb816a0a8403a4c833a5  tool/ci/package_native_sources.py
45d4d3e9ed1064b002fb123dc101b59c89cd0f1049625f44967e7f7b832d708b  tool/ci/package_flutter_intermediate.py
6bb3300684e6a6693b923968d8e23435e91cff78be924b92411468dcaf891d11  tool/ci/test_native_source_policy.py
93cd3c8b99af8304062bcb4ba59003839886e7b9cfedcbfbb0472538a5977681  tool/ci/resolve_app_inputs.py
9f30a9ddd0d6a8b209348e86e7be76b818b2a61d28a6be0bddeb9255c6146310  tool/ci/test_resolve_app_inputs.py
b4f24f7434b97e0b7f0e2ed76f6714c8676ecf2e36b93645cd5924d18c58763a  tool/ci/test_flutter_intermediate.py
```
