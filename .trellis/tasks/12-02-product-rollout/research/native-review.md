# UNIT1 native producer review

Date: 2026-12-02. Reviewer: native Trellis check agent.

## Verdict

APPROVE the source changes for a branch commit and hosted validation.
No blocking code finding was identified in the reviewed three-file diff.
This is source review approval, not a successful CI or merge verdict.

The working-tree diff was reviewed against HEAD
`51447dddd10e9b13f994078cf4f1e243be36fc2c`.

## Scope

- `.github/workflows/native-build.yml`
- `tool/ci/resolve_app_inputs.py`
- `tool/ci/test_resolve_app_inputs.py`

Adjacent application packaging and workflow/selector changes are separate units.
The reviewer did not edit implementation files or perform Git mutations.

## Verified behavior

- `native-build.yml:7` declares literal PR-to-main execution. The Android
  matrix at line 90 contains arm64-v8a and x86_64. Existing OHOS and iOS jobs,
  source evidence, failure propagation and native handoff remain in place.
- `resolve_app_inputs.py:28` defines supported required artifacts independently
  of historical lock keys. Lines 191-204 ensure a supported artifact cannot
  disappear from the requirements when its lock entry is removed. Missing
  required artifacts invalidate the candidate; `available` retains its explicit
  partial-result behavior.
- Lines 226-230 insert a validated supported record even if its prior lock key
  is absent. Unsupported ARMv7 entries are untouched. No low-level ARMv7 port,
  historical tracked lock receipt or upstream pointer guard was changed.
- Existing current-run checks at lines 119-156 and 205-225 remain unchanged:
  authenticated API head versus PR merge checkout, run/attempt identity,
  successful exact hosted producer, artifact creation interval, digest, source
  and expiry. Duplicate live artifact names still fail closed.
- `test_resolve_app_inputs.py:84` covers each target with an ignored ARMv7
  artifact and failed ARMv7 job, retaining its historical receipt. Lines
  105-135 cover every required missing artifact and failed supported producer,
  including a removed x86_64 lock key.
- Current-run fixtures at lines 185-214 supply both Android producers and bind
  both records to source/head/run/attempt. Missing x86_64 fails. Existing event,
  checkout, retry, interval, producer and artifact tampering tests remain.
- `.github/workflows/cloud-validation.yml:87` discovers `test_*.py`, so the
  existing hosted contracts job includes the updated resolver tests.

## Findings not fixed

Main owns the required spec synchronization. In
`.trellis/spec/backend/native-ci.md`, section 1 still says default all/Android
is blocked pending a scope decision. Section 2 still describes native builds
without the newly required literal PR trigger. Update these statements to the
approved 64-bit rollout scope and direct PR plus same-run reusable execution.
Retain ARMv7 as an unsupported follow-up and retain its upstream guard.

## Verification

- Source/diff review: complete; no blocking code finding.
- Lint/actionlint: not run locally; new checkpoint hosted result pending.
- Type/syntax checks: not run locally; new checkpoint hosted result pending.
- Tests: not run locally; new checkpoint hosted result pending.
- Only this durable review record was written. Main owns its commit, push,
  spec update, CI tracking and final integration decision.
