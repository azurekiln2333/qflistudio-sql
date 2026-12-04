# Hosted package repair review

Date: 2026-12-02

Result: static review approved for PR publication. Hosted validation of the new
commit is required before merge. This record does not establish package or
rollout acceptance.

## Scope and review basis

Reviewed the frozen working diff against
`b0abbc27963b8f56787e892cf6e67d0503db863c` on `feat/product-rollout`:

- `tool/ci/app_build.py` and `tool/ci/test_app_build.py`.
- `tool/ci/resolve_app_inputs.py` and `tool/ci/test_resolve_app_inputs.py`.
- `.github/workflows/cloud-validation.yml`.
- Backend `cloud-execution.md` and `native-ci.md` specs, and task
  `implement.md` progress.

The task PRD, design, check context, cloud execution policy and native CI
contracts govern this review. Source, core and Flutter-OH pins are unchanged.
The reviewer changed only this record. Implementation and test owners applied
the corrections below. The main agent owns commits, publication and CI.

## Findings corrected before publication

1. A draft finalization edit omitted `write_checksums(context.output)` before
   verification. The helper owner restored generation before verification.
2. The draft normalized ZIP name diagnostic did not retain the established
   `Unsafe archive entry` prefix. The helper owner restored that diagnostic
   contract while preserving rejection of changed raw names.
3. The TAR diagnostic started storing full members by name but retained a set
   initializer. The helper owner changed it to a dictionary. Ordinary members
   can be recorded, and duplicate diagnostics retain the previous/current
   type, link target and size without accepting the duplicate.
4. Inserting `record_protected_source_diff` removed the separate `stage`
   declaration and nested its body inside the diagnostic. The helper owner
   restored the standalone function. Diagnostic calls cannot stage inputs.
5. The resolver test owner replaced an all-zero, syntactically valid digest
   rejection fixture with malformed digest metadata. Resolver tests validate
   metadata; actual artifact byte hashing belongs to the consumer.

All five corrections were read back in the final frozen diff. Regression
fixtures now cover real TAR extraction, duplicate files/directories and an
isolated diagnostic context without staging methods.

## Reviewed behavior

- Both resolver and consumer accept a current parent API status of `queued`,
  `in_progress` or `completed`. Every selected producer must still be a
  completed successful hosted job with the exact reusable producer name,
  run ID and attempt. Repository, event, source/API head, checkout, immutable
  PR commit parents/ref and artifact creation interval checks remain.
- Named consumer diagnostics identify failed current-run checks. New queued
  fixtures retain rejection of source, attempt, producer, artifact metadata
  and timestamp mismatches. PR, push and dispatch remain covered.
- ZIP inspection reads `ZipInfo.orig_filename`, rejects normalization before
  use, and preserves duplicate, path, symlink and integrity checks. Fixtures
  patch actual ZIP local and central filename bytes with equal-length unsafe
  names and assert the raw name survives reading. Windows separator and NUL
  normalization cannot erase the test input before inspection.
- Successful finalization verifies inspected package bytes, writes and
  verifies checksums, and requires every package inventory path in the
  verified file set. It then emits exactly one `QFLI_PACKAGE_RECEIPT` JSON
  line with schema, artifact, platform, source/core commit, string run ID and
  attempt, and package path/size/hash records from the manifest. It does not
  emit the full manifest, environment or lock. Tests compare receipt hashes
  and sizes with actual fixture packages and require no receipt on changed,
  missing or checksum-failed packages.
- TAR duplicate and protected Xcode source checks still reject their inputs.
  TAR errors now name both conflicting member records. Xcode failures record
  a scoped Git diff before raising the original rejection; a diagnostic
  command failure does not replace that rejection.
- The cloud workflow adds independent hosted Windows/macOS helper tests with
  Python 3.13, inherited Bash and preserved pipeline failure handling. The
  existing Linux contracts and Flutter jobs remain. Logs use separate
  platform helper artifact names and do not match application selectors.
- Specs describe the changed archive, provenance and receipt contracts.
  Progress distinguishes prior green checks from unresolved app failures and
  keeps the separate frozen cross-app contract out of rollout acceptance.

## Findings not fixed and remaining gates

No unresolved static defect was found in the final reviewed repair diff.

The desktop TAR failure and iOS protected project mutation remain open
packaging failures. This change adds precise hosted diagnostics; it does not
authorize a permissive extraction policy or discard the source guard. The
main agent must inspect the next exact-head desktop/iOS logs, identify the
member records and project diff, and select a separate evidence-backed fix.

Baseline cloud run `46826925995` and native run `46826926001` passed at
`b0abbc27963b8f56787e892cf6e67d0503db863c`. They do not validate this new diff.
Application run `46826925964` established successful same-run native handoff
and resolver evidence, but its package jobs failed. No application package
acceptance or device/install/signing acceptance follows from those runs.

## Verification

- Static source, workflow, fixture and spec review: complete.
- Lint: not run locally; exact-head hosted result pending.
- Type/analysis checks: not run locally; exact-head hosted result pending.
- Tests: not run locally; exact-head Linux, Windows and macOS helper contracts
  and application packaging results pending.
- No local build, dependency installation, artifact download or product
  execution occurred. No Git mutation was performed by this reviewer.
- Existing peer work and untracked `icon/` remain preserved.
