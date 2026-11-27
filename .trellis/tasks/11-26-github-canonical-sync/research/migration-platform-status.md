# Research: Migration platform evidence at d6362da

- Query: What did the current six-platform application run actually produce?
- Scope: mixed; read-only GitHub Actions API/log metadata and local workflow/spec text.
- Date: 2026-11-27; final job snapshot 09:36:23 UTC (17:36:23 +08:00).
- Repository: `azurekiln2333/qflistudio-sql`.
- Source: `d6362da46f551ccbda188564d42784f2b9203a51`.
- Run: `45969358175`, attempt `1`, event `push`, workflow `.github/workflows/app-build.yml`.
- Aggregate result: `completed / failure`; created `2026-11-27T08:54:44Z`, updated `2026-11-27T09:34:48Z`.

## Findings

The latest application workflow run was confirmed through the workflow-runs
API. Native Android arm64 and x86_64, OHOS arm64, iOS SQLite, and corresponding
source evidence succeeded. ARMv7 was the only failed native producer. The
native handoff then failed and the resolver and entire app matrix were skipped.
No app installer or Flutter intermediate exists among this run's ten artifacts.
Do not treat the aggregate failure as invalidating successful producer jobs,
or treat a successful native runtime as an application installer.

The SQL-specific ruling at
`D:/MyNewProjects/_orchestra/decisions/qflistudio-sql.md` (17:15 +08:00)
makes Oracle ARMv7, final core, signing, installation, device acceptance and
full Linux closure follow-ups rather than migration blockers. Core remains
`476a30acee21dc486ee2849dd8064a7be665e4d5`, with `migrationFinal=false`.
This record does not assess the separately failing widget suite or its repair.

### Actual jobs

All entries below belong to run `45969358175`, attempt `1`, and source above.
Times are UTC on 2026-11-27.

| Job ID | API name | Conclusion | Started | Completed |
| --- | --- | --- | --- | --- |
| 140405696067 | Plan matrix | success | 08:54:48 | 08:55:00 |
| 140405804889 | Fresh native inputs / OHOS native (arm64) | success | 08:55:03 | 09:31:55 |
| 140405804894 | Fresh native inputs / Android native (armeabi-v7a) | failure | 08:55:03 | 09:03:18 |
| 140405804921 | Fresh native inputs / iOS SQLite native package | success | 08:55:04 | 08:56:12 |
| 140405804935 | Fresh native inputs / Corresponding native source inputs | success | 08:55:03 | 08:55:21 |
| 140405804975 | Fresh native inputs / Android native (x86_64) | success | 08:55:03 | 09:34:40 |
| 140405804978 | Fresh native inputs / Android native (arm64-v8a) | success | 08:55:04 | 09:33:32 |
| 140423963556 | Fresh native inputs / Native provenance handoff | failure | 09:34:43 | 09:34:47 |
| 140424018662 | Resolve one shared candidate lock | skipped | 09:34:47 | 09:34:47 |
| 140424019554 | App / ${{ matrix.platform }} / ${{ matrix.arch }} | skipped | 09:34:47 | 09:34:47 |

The API exposes one unexpanded skipped app-matrix job; it does not expose nine
separately executed app jobs. The platform table below therefore uses that
shared dependency result and does not invent platform job IDs.

The handoff job log was read successfully as text. Its environment at
09:34:45Z is `TARGET=all`, `SOURCE_RESULT=success`, `ANDROID_RESULT=failure`,
`OHOS_RESULT=success`, `IOS_RESULT=success`; the step exited 1. This confirms
the dependency cascade. Android ARMv7's `Build Oracle and SQLite` failed;
`Audit and package` and `Upload Android native runtime` were skipped.

### Latest per-platform application status

Every row refers to the latest application run `45969358175` at `d6362da`.
Signing states are the configured helper contract, not a measured signature
on an artifact: no app package was produced in this run.

| Platform | Application conclusion | Observed native artifact | Missing configured app artifact | Configured signing limitation |
| --- | --- | --- | --- | --- |
| Windows x64 | skipped by shared resolver dependency | none required by this app row | `app-windows-x64` | `unsigned_installer_and_executables` |
| Linux x64 | skipped by shared resolver dependency | none required by this app row | `app-linux-x64` | `unsigned_debian_package` |
| macOS arm64/x64 | skipped by shared resolver dependency | none from this app workflow | `app-macos-arm64`, `app-macos-x64` | `ad_hoc_application_not_notarized_unsigned_dmg` |
| iOS arm64 | skipped by shared resolver dependency | `native-ios-sqlite` | `app-ios-arm64` | `unsigned_requires_signing_before_device_installation` |
| Android v7a/arm64/x86_64 | skipped by shared resolver dependency | arm64 and x86_64 runtime artifacts; v7a logs only | `app-android-armeabi-v7a`, `app-android-arm64-v8a`, `app-android-x86_64` | `debug_key_for_testing_not_store_release` |
| OHOS arm64 | skipped by shared resolver dependency | `native-ohos-arm64` | `app-ohos-arm64` | `unsigned_requires_signing_before_device_installation` |

Configured package formats are Windows EXE, Linux DEB, macOS DMG, iOS unsigned
XCArchive ZIP, Android APK, and OHOS unsigned HAP. The iOS artifact actually
present is a SQLite XCFramework/static-library intermediate, with the workflow
manifest classification `static_library_not_application`. It is not an
installer or device-acceptance result.

### Exact artifact metadata

All ten API records have `expired=false`, repository ID/head repository ID
`1393978774`, workflow run `45969358175`, branch `main`, and exact source
`d6362da46f551ccbda188564d42784f2b9203a51`. Sizes are bytes. API SHA-256 values
below describe uploaded artifact archives; no artifact bytes or internal
manifests were downloaded or independently rehashed here.

| Artifact | ID | Producer job | Bytes | API SHA-256 |
| --- | --- | --- | --- | --- |
| native-android-x86_64 | 15186681966 | 140405804975 | 32670129 | `7b4ee66ba9f893bd6b90b23f8846cd29b2c1eb45b45462a61711ff82cc790ff0` |
| native-android-arm64-v8a-logs | 15186133159 | 140405804978 | 69001 | `c5a48f746e49e4ca82a90606f7ef0d412e22befec7f2fc1cf26315a03c6c8fcd` |
| native-android-arm64-v8a | 15185988812 | 140405804978 | 32419623 | `ec4b791dd6ee3f0207b4b11096f19531b3abbbec76af94a18c2a74930c7e09d9` |
| native-android-x86_64-logs | 15185909008 | 140405804975 | 70467 | `ce170fd0dafb6beaea15ead981bd94d6a81a58ee1d4980d5e7916c4cb2235d91` |
| native-ohos-arm64 | 15185484535 | 140405804889 | 48674477 | `798636672793a29cbb8915f79ba16829a364523e102bead26b86e4246f4bd268` |
| native-ohos-arm64-logs | 15185289911 | 140405804889 | 73337 | `7e4ff3b32383698343c9dd0be7a49e694380c55efc49bf6f68e0edfa65b51498` |
| native-android-armeabi-v7a-logs | 15184641829 | 140405804894 | 43476 | `7babc32e8598ffeacc58338df713b531993551d407502fbe751c87f0d9526580` |
| native-ios-sqlite | 15184540959 | 140405804921 | 4702282 | `a978c187ecf2f746aae3e0bc9f316bfb12749a6ee11e1485fca6110846996b62` |
| native-source-inputs | 15184391238 | 140405804935 | 535070901 | `eff37a488b7e6fe95c9315e4fa04f9964e56b0d6d905491758d3d87f4e74265b` |
| native-ios-sqlite-logs | 15184208318 | 140405804921 | 526 | `f0d41aac4944b8ba9a88b6bb3b9008aefdeb111a378b4e8d7e7565f832c228d1` |

| Artifact ID | Created UTC | Expires UTC |
| --- | --- | --- |
| 15186681966 | 2026-11-27T09:34:33Z | 2026-12-11T09:34:31Z |
| 15186133159 | 2026-11-27T09:33:28Z | 2026-12-11T09:33:27Z |
| 15185988812 | 2026-11-27T09:33:26Z | 2026-12-11T09:33:24Z |
| 15185909008 | 2026-11-27T09:34:36Z | 2026-12-11T09:34:34Z |
| 15185484535 | 2026-11-27T09:31:52Z | 2026-12-11T09:31:51Z |
| 15185289911 | 2026-11-27T09:31:53Z | 2026-12-11T09:31:53Z |
| 15184641829 | 2026-11-27T09:03:14Z | 2026-12-11T09:03:13Z |
| 15184540959 | 2026-11-27T08:56:06Z | 2026-12-11T08:56:03Z |
| 15184391238 | 2026-11-27T08:55:19Z | 2026-12-11T08:55:15Z |
| 15184208318 | 2026-11-27T08:56:08Z | 2026-12-11T08:56:06Z |

Producer mapping uses exact artifact names, workflow upload steps and creation
times within the named job intervals. The artifacts endpoint itself does not
provide a producer job ID field. All producer jobs are GitHub-hosted Ubuntu
24.04 except the iOS job on macOS 15.

## Files and code patterns

- `.github/workflows/app-build.yml:53` selects `all` on pushes and derives the
  native target; `:77` requires successful or skipped native workflow before
  resolution; `:126` requires successful resolution before the app matrix.
- `.github/workflows/native-build.yml:287` joins all selected producers;
  `:301` requires Android success for `all` before exposing a run ID.
- `.github/workflows/native-build.yml:343` identifies iOS SQLite as a static
  library rather than an application. Source/native/log retention is 14 days.
- `tool/ci/app_build.py:38` defines signing states per platform.
- `native/CI.md:194` lists configured installer names and signing limits;
  `:215` restricts selected Flutter intermediate collection to Android.
- Existing extracted upstream `build/mysql-port/mysql-8.4.6/CMakeLists.txt:679`
  checks pointer size; `:686` emits the 64-bit-only fatal error. This local text
  read did not execute CMake or create any output.
- `.trellis/spec/backend/native-ci.md` and
  `.trellis/spec/backend/cloud-execution.md` define provenance and truthfulness.

## External references and versions

- GitHub REST metadata endpoints read: `repos/azurekiln2333/qflistudio-sql/actions/runs/45969358175`,
  its `/jobs?per_page=100` and `/artifacts?per_page=100` endpoints, plus
  `actions/workflows/app-build.yml/runs?per_page=5`.
- Successfully read text log: `actions/jobs/140423963556/logs`.
- Run page: `https://github.com/azurekiln2333/qflistudio-sql/actions/runs/45969358175`.
- Current source pins Oracle MySQL 8.4.6 and SQLite 3.50.0. The observed Android
  setup step installed NDK 27.0.12077973. This is not an SDK-revision audit.

## Caveats / Not Found

- Two bounded attempts to read the current ARMv7 job log hit 25-second
  timeouts. The known guard/root-cause evidence is the existing independently
  checked upstream source and earlier coordinator-verified hosted failure.
  This report independently verifies the current failed build step and the
  ensuing dependency cascade, but does not claim to have read the current
  ARMv7 failure message.
- No independent producer failure beyond ARMv7 appears in this run's job
  metadata. The skipped application jobs provide no installer validation.
- No `app-input-resolution`, `app-*`, or `flutter-intermediate-*` artifact
  exists in this run. Non-Android intermediate collection is unimplemented.
- Signing, installation, device runtime, notarization and full Linux ELF
  closure were not executed by this research. These remain named follow-ups.
- The latest run listing contained three application runs: this failed
  `d6362da` run; failed `45958672629` at `2bec36e`; and cancelled `45955013234`
  at `e848a5d`. Historical artifacts do not validate a future widget-repair SHA.
- No local product command, test, analyzer, import, dependency installation,
  artifact/SDK/source download, Git operation or workflow action was run.
