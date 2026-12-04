# UNIT2 workflow and selector review

## Decision

APPROVE the two-file UNIT2 change for branch publication and hosted validation.
The reviewed files are `.github/workflows/app-build.yml` and
`tool/ci/test_native_source_policy.py`. No blocking source finding was identified.
The app helper's two-ABI change is a required companion dependency: the new
matrix/selector assertions intentionally reject the old ARMv7 app plan.

## Findings fixed

None. The reviewer did not change implementation files or Git state.

## Review evidence

- `app-build.yml:282-290` uploads logs as `logs-${{ matrix.artifact }}` while
  the successful package step retains `${{ matrix.artifact }}` and its complete
  artifact root. The descriptor's `app-android-*` glob therefore excludes both
  Android log artifacts without changing either APK artifact name.
- `test_native_source_policy.py:78-93` checks literal main-target PR triggers
  and compares the actual native ABI matrix with `app_build.plan("android")`
  and the resolver's required Android producer set.
- `test_native_source_policy.py:95-99` checks the current-run reusable native
  workflow, run-ID equality and candidate checksum output. Source read-back
  confirms the caller also downloads that candidate and validates its checksum
  before exposing it to helpers (`app-build.yml:162-185`).
- `test_native_source_policy.py:101-132` extracts the actual native handoff
  shell body. Its hosted fixture supplies only the required status/output
  environment, uses a fresh temporary output per case, captures output and
  applies a ten-second subprocess timeout. The body contains status tests and
  output writes, without a build, download or external dispatch. Cases cover
  all/empty target success, every producer's failure/cancelled/skipped result,
  selected-platform success and selected-platform skip. Failure must emit no
  `run_id`, while success must emit exactly `run_id=123`.
- `test_native_source_policy.py:134-165` reads actual upload names and the
  committed release descriptor, expands the real helper matrix, and requires
  exactly the two supported APK artifacts. Log and intermediate fixtures are
  rejected by the artifact selector; each selected APK fixture matches the
  package-file glob.
- `test_native_source_policy.py:167-182` preserves the distinct Android/OHOS
  identities and checks HAP/APP file patterns plus OHOS log exclusion. These
  selector fixtures do not establish successful real package production.
- The new class retains the GitHub-hosted environment gate. Existing
  `cloud-validation.yml:82-87` unittest discovery includes this file.

## Findings not fixed

No blocking UNIT2 finding. Full acceptance still requires p2's actual APK/HAP/APP
helper changes and their hosted package validation. The independent central
consumer identity dependency remains recorded in the approved design; this
unit preserves SQL's identifiers and does not alter the central repository.

The main-owned spec synchronization is in progress separately. It must retain
the new log prefix, literal PR trigger and supported native ABI contracts.

## Verification

- Static source/diff and cross-file contract review: complete.
- Lint, TypeCheck and Tests: not run locally under the cloud-only policy.
- Hosted result for this UNIT2 revision: pending branch publication and CI.
- No local product execution, dependency operation, artifact download or Git
  mutation occurred during this review.
