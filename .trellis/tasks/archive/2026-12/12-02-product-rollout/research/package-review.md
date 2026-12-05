# APK and OHOS package source review

Date: 2026-12-02.

Scope: `tool/ci/app_build.py` and `tool/ci/test_app_build.py` on the
`feat/product-rollout` working tree. The reviewer owns this record only. The
helper owner and test owner apply implementation fixes. This review does not
establish a published revision or a successful hosted run.

Verdict: **APPROVE for commit and hosted validation.** Final bounded read-back
of the complete helper/test diff confirms both reported source defects are
fixed. No unresolved mechanical finding remains in this review scope. This
verdict does not authorize merging before the required PR checks succeed.

## Findings resolved by the owners

1. `finalize(context, job_status)` used `self.platform` and `self.manifest` in a
   free function. Every successful platform finalization would raise
   `NameError`, then remove its successful package inventory. The reviewer
   reported this to the main agent. The helper owner changed both accesses to
   `context` at `app_build.py:1419-1420`. The real OHOS `inspect` to `finalize`
   fixture at `test_app_build.py:225` exercises this path. Source read-back
   confirms the fix.
2. The pinned-wrapper check selected `hvigorw` through `PATH` but did not reject
   a project-local `ohos/hvigorw`. The external source reviewer reported that
   Flutter gives the local wrapper precedence. The helper owner added an
   `exists() or is_symlink()` guard at `app_build.py:1046-1048`, before Flutter
   invocation. The test owner added
   `test_app_build_rejects_project_local_wrapper_before_flutter_invocation`
   at `test_app_build.py:447`. Source read-back confirms the failure message
   matches the test and the guard also rejects a dangling symlink.

## Verified source contracts

- `android_application_id` parses the `package: name='...'` aapt line and
  requires `com.azurekiln.qfli.sqlab`. Integration and foreign IDs fail.
  Parser fixtures use single Python `\n` escapes, which produce real newline
  separators. The original standalone lock test and its `load_lock` call are
  restored.
- The APK inspection fixture supplies an actual ZIP, both supported Android
  ABIs, synthetic ELF LOAD headers with 16 KiB alignment, source/core assets,
  and SDK tool paths. It mocks command execution. Assertions cover aapt before
  signature verification, recorded ID/native/assets, missing tools, wrong IDs,
  missing native/runtime resources, changed asset bytes and signature failure.
- OHOS HAP inspection rejects unsafe or duplicate ZIP paths, symlinks, CRC
  errors, signing metadata, wrong bundle/module/release mode, a different
  permission set, wrong ABI or missing native libraries, missing runtime
  manifest, and source-mismatched Flutter assets. It records native sizes and
  SHA-256 values. OHOS keeps its own ID, `com.azurekiln.qfli.sql`.
- OHOS APP inspection requires one `pack.info` and one nested HAP. It checks
  the bundle ID, exact nested-HAP byte digest against the standalone HAP, and
  the same HAP inspection result. The standalone HAP inspection is recorded
  before the nested comparison.
- `inspect` calls `copy_ohos_packages` for both unsigned outputs. Copies must
  retain the inspected hashes. The final inventory requires both HAP and APP,
  checks each size and digest again, and includes packages, reports, manifest
  and license in `SHA256SUMS`. Hosted fixtures cover the complete path and
  reject each changed or missing package during finalization.
- The APP wrapper requires an unsigned profile, pinned-tools receipt,
  matching SDK/PATH, no existing APP candidates, and exactly the current
  non-empty regular ZIP output at
  `build/ohos/app/ohos-default-unsigned.app`. Tests mock the Flutter invocation
  and cover missing, ambiguous, wrong-path, empty, malformed and symlink
  output, plus stale/foreign toolchain rejection.

## Verification and remaining evidence

Static source review only. Local lint, type checks and tests were not run under
the cloud-only workspace policy. `cloud-validation.yml` discovers the Python
contract tests with `python -m unittest discover -s tool/ci -p 'test_*.py'` on
the hosted runner and runs Python syntax and workflow checks there.

The external source reviewer owns the Flutter/Hvigor command and output-path
proof. An installed local Flutter fork is not evidence for the pinned GitCode
CPF-Flutter revision `62357a9`. Mocked wrapper tests do not prove that revision
produces the expected APP. The exact PR source still needs successful hosted
contract checks and real APK/HAP/APP package jobs. Packaging success does not
establish signing, installation or device acceptance.

The main agent will sync the accepted APP command,
identity, nested-HAP equality, two-package inventory and failure contracts into
`.trellis/spec/backend/native-ci.md` as a separate documentation unit. Hosted
results must remain distinct from this static source contract.
