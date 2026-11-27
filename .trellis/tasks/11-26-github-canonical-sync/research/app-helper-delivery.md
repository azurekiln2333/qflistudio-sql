# Application helper delivery

Recorded 2026-11-27 for `.trellis/tasks/11-26-github-canonical-sync`.

## Owned files

- `tool/ci/app_build.py`
- `tool/ci/test_app_build.py`
- `tool/ci/app_inputs.lock.json`
- `.trellis/tasks/11-26-github-canonical-sync/research/app-helper-delivery.md`

Final repair changed only the helper, its hosted-only test definitions, and
this note. The already populated input lock was re-read and left byte-for-byte
unchanged. No workflow, resolver, native producer, core source, or OHOS library
list was edited by this repair.

The repair writes completed and were read back. Review was bounded static
inspection plus scoped Git whitespace checks; no local product build, test,
module execution, dependency install, archive download, commit, or push ran.
GitHub-hosted fixture and platform execution remain pending.

## Input lock handoff

The format-1 lock now records the tested shared-core baseline
`476a30acee21dc486ee2849dd8064a7be665e4d5`. It marks the final core migration
as pending. The three MySQL archive SHA-256 values were copied from the
successful cloud resolution run `45816028439` after that run streamed and
validated the archive bytes on a GitHub-hosted runner.

The Android arm64-v8a, Android x86_64, and OHOS arm64 records point to the
individually successful producer jobs in native run `43937691966`. The lock
keeps each artifact ID, size, SHA-256, expiry, producer job ID, source head,
and run ID. The aggregate native run failed only because its iOS job failed.
The helper must therefore validate the selected producer job, not the
aggregate conclusion. The three per-artifact expiry values remain exactly
`2026-11-30T19:56:24Z`, `2026-11-30T20:04:38Z`, and
`2026-11-30T20:05:24Z`; the aggregate expiry is the earliest value.

## CLI contract

```text
python tool/ci/app_build.py plan --platform <all|android|ios|ohos|linux|windows|macos>
python tool/ci/app_build.py setup-flutter
python tool/ci/app_build.py setup-ohos
python tool/ci/app_build.py stage
python tool/ci/app_build.py build
python tool/ci/app_build.py inspect
python tool/ci/app_build.py finalize --job-status <status>
```

All seven commands have substantive source implementations and CLI dispatch;
this is not evidence that those paths have executed successfully. `plan` is
the only command allowed to run without a GitHub-hosted runner. It
writes compact `matrix` JSON to `GITHUB_OUTPUT`. The matrix includes Android
`armeabi-v7a`, `arm64-v8a`, and `x86_64`, plus iOS arm64, OHOS arm64, Linux x64,
Windows x64, and macOS arm64/x64.

The other commands require both `GITHUB_ACTIONS=true` and
`RUNNER_ENVIRONMENT=github-hosted`. They accept `--platform`, `--arch`,
`--lock`, `--output-dir`, `--work-dir`, and `--flutter-root`. The lock path
also comes from `QFLI_APP_INPUTS_LOCK`, defaulting to the tracked lock. The
workflow must persist a resolver candidate through this variable and
`GITHUB_ENV`; the helper does not commit candidates.

## Output and provenance

Each matrix row uses:

```text
build/app-artifacts/app-<platform>-<arch>/
  packages/<real package or installer>
  reports/
  licenses/LICENSE
  manifest.json
  SHA256SUMS
```

The manifest records source/core/toolchain identity, input receipts, native
producer provenance, runner identity, signing state, inspection checks, and
explicitly unrun device/install/store gates. iOS and OHOS remain unsigned and
non-installable until separately signed and provisioned. macOS is ad-hoc
signed and not notarized. Source implements an Inno Setup EXE on Windows,
`dpkg-deb` construction/extraction comparison on Linux, and `hdiutil` DMG
construction/read-only mount comparison on macOS. These are real installer
creation paths, not renamed ZIPs, but no new installer execution or platform
acceptance is established by this delivery. Windows checks compiler success,
nonempty output and the MZ header; it does not extract or install the EXE.
The implemented promotion path moves a package into `packages/` only after
inspection. Failed jobs remove owned package output and retain reports.

Native downloads use GitHub's artifact API and verify the outer artifact
metadata, producer job identity/conclusion, source head, expiry, outer
`SHA256SUMS`, inner package `SHA256SUMS`, and package manifest. A failed
aggregate native run does not invalidate successful platform producer jobs.
Desktop and OHOS archive consumption is implemented with streaming and
SHA-256 verification on GitHub-hosted runners only. The native manifest check
binds target, build commit and run ID; complete file coverage is checked by
SHA256SUMS rather than by independently interpreting manifest.files.

## Frozen repair contract

- R1/R7: the only reusable exception is exact `.github/workflows/app-build.yml`
  in the authenticated current hosted repository/run/event/attempt. API artifact
  and run head remain `headSha`. Fresh records require `sourceSha=GITHUB_SHA`.
  Push payload `after` and API head equal the build source; dispatch API head
  equals it. PR payload repository/head/merge bind API head separately from the
  merge build source. Existing Context also verifies actual checkout HEAD
  against GITHUB_SHA. Foreign parent paths and runs are not allowed.
- The exact current producer name is `Fresh native inputs / Android native
  (<abi>)` or `Fresh native inputs / OHOS native (arm64)`, confirmed with p3.
  API job ID/run/attempt, completed success, hosted identity, no self-hosted
  label, and artifact creation within producer start/end are required.
  Historical completed native-build runs remain supported even when their
  aggregate failed, provided the selected target producer succeeded.
- Fetch validates inner native manifest commit against authenticated sourceSha
  for current app inputs, or historical headSha for standalone inputs. The
  producer manifest has no runAttempt; the helper does not require one. Retry
  binding uses API run/job/record attempt plus artifact timestamps. p3's
  resolver also rejects duplicate live artifact names; stale artifacts are not
  an authorized fallback, so some reruns require a fresh workflow run.
- Declared asset verification reads the pinned pubspec scalar asset lists and
  explicit font assets. Directory entries are nonrecursive except immediate
  resolution variants. Declared product_icons are byte-bound; undeclared
  nested SKILL.md/font sources are not required. Unsupported declaration forms
  fail closed. No core pubspec or asset declaration was changed.
- R8: Linux evidence now names and counts exactly three ldd targets: the Oracle
  bridge, mysqld and launcher. Full-bundle/plugin/Flutter dependency closure is
  explicitly recorded as not run; the former discovered-ELF count is removed.
- R2: NativeProvenanceTests define accepted historical failed-aggregate and
  current push/dispatch/PR/Android/OHOS fixtures. Rejection fixtures cover
  artifact ID/name/size/digest, run/repository/API head, job ID/run/target/status,
  failure/self-hosting, event head/merge/source, foreign parent, expiry,
  stale attempt/timestamps and manifest source. A mocked fetch fixture binds PR
  merge source without requiring inner runAttempt. Asset and Linux evidence
  fixtures cover nonrecursive declarations, product icon bytes and exact
  checked dependency paths/count. All are hosted-only definitions, not passes.

## Remaining gates

- No current six-platform application run or installer acceptance establishes
  this working tree. Bootstrap run 45816028439 resolved inputs and older Python
  contracts; it did not execute these newly added fixtures or build installers.
- ARMv7 is ABI/matrix plumbing only. Pinned Oracle MySQL 8.4.6 rejects 32-bit
  pointer size; the unresolved lock entry stays empty. A separately reviewed
  port or explicit scope deferral needs an owner decision. Required ARMv7
  failure currently blocks the default all-platform orchestration.
- Core 476a30acee21dc486ee2849dd8064a7be665e4d5 is a tested baseline, not final
  migration acceptance. No final core SHA is inferred or awaited for this
  truthful partial freeze.
- Signing/raw tracked-source publication decisions, device/install/store gates,
  Windows installer acceptance, macOS notarization/Gatekeeper acceptance and
  full Linux dependency closure remain open. iOS remains SQLite-only; unsigned
  iOS/OHOS outputs are not device-installable release acceptance.
- OHOS remains on libqfli_mysql_server_proto.so and libqfli_sql.so. Coordinator
  reports preserved HAP central-directory evidence; no archive was extracted,
  downloaded or executed here. No server_private.so substitution was made.
