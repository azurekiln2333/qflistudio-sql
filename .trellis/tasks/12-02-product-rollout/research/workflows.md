# SQL rollout workflow research

> Initial research recommendations are superseded by the reviewed design where
> they differ: native-build.yml must declare pull_request, both supported
> Android APK artifacts are selected, and log artifacts get a logs- prefix.
> Keep same-run native provenance even when direct PR execution repeats builds.
> The final plan and independent planning-review.md record these dispositions.

## Scope and decision context

This research covers SQL application packaging and its GitHub Actions workflow fan-in. It does not authorize implementation. The task remains in planning until the main owner approves product edits.

The SQL checkout was on `main` at `30ceefa05b9f171f9bfd2391e375cf8b54dee06f`, matching `origin/main` when inspected. The source rollout plan was read at `qflistudio-next` commit `b0cd70cc0a6a08c437032249c9b1980d25a6b089`. Its latest rulings require workflow/code edits to pass PR CI before merge and require preserved worktrees to be recycled, not deleted.

Existing SQL work must remain untouched: `.gitignore` was modified, `.trellis/.version` and the rollout task directory were untracked, and `icon/` was untracked. The icon directory is user data. This report is the only file owned by this research assignment.

## Workflow inventory and PR triggers

| Workflow | Entry points | PR coverage | Role |
|---|---|---|---|
| `.github/workflows/app-build.yml` | `push`, `pull_request`, `workflow_dispatch` | Yes, for PRs targeting `main` | Plans platform builds, calls native producers, resolves current input metadata, builds and uploads application packages. |
| `.github/workflows/cloud-validation.yml` | `push`, `pull_request`, `workflow_dispatch` | Yes, for PRs targeting `main` | Lints workflows and validates Python contracts. Its Flutter analysis/test job runs on push and PR; `full_validation` only gates manual dispatch. |
| `.github/workflows/native-build.yml` | `push` to `ci/native-build-**`, `workflow_call`, `workflow_dispatch` | No direct PR trigger; it is invoked as a reusable workflow by `app-build.yml` on PRs. | Builds Android, OHOS and iOS native inputs. |

The existing design intentionally routes main and PR native builds through `app-build.yml` to avoid duplicate native producers (`native-build.yml:4-8`). Keep that fan-in. Adding an independent `pull_request` trigger to `native-build.yml` would duplicate builds when the caller already runs. Confirm the `Application packages` caller check and `Cloud validation and input resolution` check as required PR checks. A PR targeting `main` that changes native workflow content still executes it through the caller.

`cloud-validation.yml`'s input-resolution job is intentionally skipped for ordinary push and PR events (`cloud-validation.yml:118-148`). The regular PR contract is workflow lint, Python contract tests, and hosted Flutter validation, not input resolution.

## Platform targets and pinned inputs

`tool/ci/app_build.py:34-59` plans these application targets:

- Android: `armeabi-v7a`, `arm64-v8a`, and `x86_64`, on `ubuntu-24.04`.
- OHOS: arm64, on `ubuntu-24.04`.
- iOS: arm64, on `macos-15`.
- Linux: x64, on `ubuntu-24.04`.
- Windows: x64, on `windows-2025`.
- macOS: arm64 and x64, on `macos-15` and `macos-15-intel`.

The `all` matrix is the default for push and PR events. Thus one PR fans out to all application targets and invokes native inputs for Android, OHOS and iOS.

The workflows pin third-party actions by commit SHA. Application inputs are also locked: Flutter framework, engine and OHOS engine revisions; Flutter tooling revisions; shared core commit `8e031313ffc8d531c5a6b4d131f721f35da04c86`; MySQL source and platform archive SHA-256 values; and OHOS command-line tool archive parts, sizes and SHA-256 values (`tool/ci/app_inputs.lock.json:1-68`). The native workflow pins MySQL and OpenSSL source hashes (`native-build.yml:37-42`) and verifies OHOS SDK version/API metadata (`native-build.yml:174-193`). Runner labels such as `ubuntu-24.04` and `macos-15` select maintained hosted images; they are not immutable image revisions.

The checked-in native-artifact records in `tool/ci/app_inputs.lock.json:69-` refer to run `43937691966` and expired artifacts dated 2026-11-30. They are historical receipts, not current build inputs. `app-build.yml` resolves a fresh candidate lock from the native run in the same workflow, uploads it, and requires every package job to verify that candidate's checksum (`app-build.yml:75-124`, `162-180`). Current package evidence must cite the run that produced it, not the stale lock entries.

## ARMv7 failure and package fan-in

The current failure is an unsupported target, not a transient runner error. The native Android matrix includes `armeabi-v7a` (`native-build.yml:98-104`). In run `46063488490`, job `Fresh native inputs / Android native (armeabi-v7a)` failed during MySQL CMake configuration with `MySQL supports only 64-bit platforms.` The same workflow completed Android arm64, Android x86_64, OHOS arm64, iOS native, and native source-input jobs successfully. The failed job did not upload `native-android-armeabi-v7a`.

The native provenance handoff requires all Android matrix targets when target is `all` (`native-build.yml:284-315`). Its failure prevents it from returning the current run ID. `app-build.yml` then skips `resolve-inputs`, and all application matrix jobs are skipped by their `needs.resolve-inputs` condition (`app-build.yml:75-124`). Therefore the successful arm64/x86_64/OHOS native outputs do not result in an APK or OHOS package. This matches run `46063488490`: GitHub lists native artifacts and logs, but no `app-android-*` or `app-ohos-*` application artifact.

Minimal correction: remove ARMv7 from both native and application target matrices, update `ANDROID_TARGETS` and the hosted matrix contract expectations, and keep arm64 and x86_64 as supported targets. Do not make ARMv7 failure non-blocking or weaken provenance. Native fan-in must require every supported producer and only those producers. This is consistent with MySQL's explicit 64-bit limitation and the Android NDK targets that the SQL product can package.

A historical independent native run, `43937691966`, also failed an iOS `lipo -verify_arch` invocation because the input path occupied the architecture-flag position. The current application run's iOS native producer succeeded, so that historical failure is not the current packaging blocker.

## Packaging output audit

### Android

`tool/ci/app_build.py:697-` builds a release APK for each selected Android target. `inspect_mobile()` validates the APK and signature, and `inspect()` copies it into the app package (`tool/ci/app_build.py:864-902`, `1130-1155`). The artifact name is `app-android-<abi>`; the package file is `QFLISQLab-<version>-android-<abi>.apk`. The workflow uses Flutter's test/debug signing configuration, not a store release key (`tool/ci/app_build.py:37-45`). This already meets the rollout requirement for an unsigned or debug-signed release APK when the job succeeds. Use arm64 as the release-manifest target; keep x86_64 as an additional CI package if desired.

### OHOS

The current build command is `flutter build hap --release --no-pub --no-codesign` (`tool/ci/app_build.py:697-`). `inspect_mobile()` only looks for `ohos/entry/build/default/outputs/default/entry-default-unsigned.hap` and `inspect()` only copies a `.hap` (`tool/ci/app_build.py:864-902`, `1130-1155`). There is no `assembleApp` invocation in the reviewed workflows or helper, and no `.app` output is added to the package manifest. Thus the current OHOS workflow does not meet the required `.hap` plus `.app` artifact contract.

This gap cannot be closed by changing an artifact name alone. The implementation must invoke the OHOS Hvigor `assembleApp` task after assembling the unsigned HAP, verify the resulting `.app` and its contained modules, include both files in the manifest/checksums, and keep signing configuration empty. It must not add signing secrets. The existing `app_build.py` helper edits only the hosted checkout's build profiles to strip signing references before building (`tool/ci/app_build.py:437-450`); confirm the resulting profile state during implementation.

### Release artifact metadata

The rollout plan requires `.github/release-artifacts.json`. The current packaging workflow's stable artifact candidates are `app-android-arm64-v8a` and `app-ohos-arm64`. Their uploaded roots contain `packages/`, `manifest.json`, `SHA256SUMS`, and license files (`app-build.yml:272-289`). The manifest should point at `app-build.yml`, use those artifact names, select the APK under `packages/`, and select one `.hap` and one `.app` under `packages/`. Set `bundleName` to the approved SQL value `com.azurekiln.qfli.sql`. Confirm the Android `applicationId` from the Android project configuration before writing the manifest; this value was outside the workflow-only audit.

## Caches and hosted validation

None of the three workflows uses `actions/cache`. Artifact upload/download is run-scoped data exchange, not a cache. The OHOS native SDK action explicitly sets `cache: 'false'` (`native-build.yml:180-193`). The workflows download or provision inputs and build products anew. This contributes to long runs: the latest failed application run lasted about 41 minutes, including roughly 39 minutes for the successful Android native arm64/x86_64 and OHOS native producer jobs. Caching is not the cause of the failure.

Do not cache package outputs or bypass their run-bound provenance. After the fan-in and package outputs work, consider only immutable, checksum-verified downloads or SDK/dependency caches keyed by the input-lock digest and relevant platform. Treat cache hits as untrusted until the existing checksum and version checks pass. Cache work is optional and should not delay release artifacts.

Latest GitHub evidence for SQL main SHA `30ceefa05b9f171f9bfd2391e375cf8b54dee06f`:

| Run | Workflow | Conclusion | Evidence |
|---|---|---|---|
| [46063488490](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/46063488490) | Application packages | **failure** | ARMv7 native producer failed; provenance handoff failed; resolver and all app package jobs skipped. No Android APK or OHOS application artifact exists in this run. |
| [46063488350](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/46063488350) | Cloud validation and input resolution | **success** | Workflow lint, Python contracts, hosted Flutter analysis and full unit/widget suite succeeded. Input resolution skipped because the event was a push, as configured. |

The successful cloud validation proves hosted code/test checks for that source revision. It does not prove Android APK, OHOS HAP/APP packaging, installation, device acceptance, store signing, or release distribution.

## Minimal implementation recommendation and gates

1. Remove the unsupported ARMv7 producer and app target. Update the helper target map and hosted contract tests. Keep arm64 and x86_64 provenance strict.
2. Add the unsigned OHOS `assembleApp` output to the existing OHOS packaging helper. Validate and upload both the HAP and APP with checksums and manifest entries. Preserve empty signing configuration.
3. Add `.github/release-artifacts.json` using the successful arm64 APK artifact and the OHOS artifact containing both required formats. Confirm Android `applicationId` from project config.
4. Keep `app-build.yml` and `cloud-validation.yml` PR triggers. Let `app-build.yml` invoke reusable native producers once. Require both top-level checks to pass before merge, in line with the latest source-plan ruling.
5. Validate on GitHub-hosted PR runs. Report source SHA, run IDs, per-job conclusions, artifact names/digests, and checks not run. Do not claim installation or device acceptance from artifact packaging.

No workflow was dispatched for this research. No build, test, analyzer, dependency restore, package-manager command, artifact download, or Git mutation was performed locally.
