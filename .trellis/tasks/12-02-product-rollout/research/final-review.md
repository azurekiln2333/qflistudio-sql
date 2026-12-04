# Full-scope rollout review

Date: 2026-12-02. Reviewer: dispatched Trellis check agent.

## Verdict

APPROVE the integrated source and documentation at
`4ecf63b408c1676996636957a558f1ebed02af5c` for continued hosted validation.
No unresolved blocking source finding was identified in the full diff against
`origin/main` at `1a11dea88914fb48ea173d407a719b20e3865c9c`.
This is not a merge or rollout-completion verdict. Required native and
application-package workflows still need successful exact-head results.

## Scope and integration checks

Reviewed the 29 changed paths against master sections 0, 1, 2 and 5, the SQL
PRD/design/execution plan, curated check context, and the separate native,
workflow, package, metadata, README and developer-document reviews.

- The portable metadata change tracks `.trellis/.version` through both ignore
  layers. The metadata review explicitly retains `.template-hashes.json` as
  local state because its 61 entries describe ignored local platform files.
  User-owned `icon/` remains untracked and untouched.
- `AGENTS.md` contains the approved PR, CI, branch, recycler, safe Herdr slash
  command, Pi fallback and README rules. Current task/spec records supersede
  historical push-gate-only publication and retain serialized Git ownership.
- Android native, app and resolver requirements agree on arm64-v8a and x86_64.
  Removing a supported historical lock key does not narrow the required set.
  Historical ARMv7 receipts and low-level support code remain preserved.
- All three build/validation workflows declare literal main-target PR triggers.
  Application packaging retains same-run reusable native producers, strict
  source/head/attempt/job/time/digest checks and a shared candidate checksum.
  Native fan-in still fails for failed or skipped selected producers.
- The release descriptor selects package artifacts and `packages/` files.
  The `logs-` prefix excludes application logs from `app-android-*`.
  Android and OHOS retain their distinct package IDs. Hosted contract cases
  exercise these selectors and the actual native handoff shell.
- APK inspection binds the packaged ID before signature verification and
  retains native, ABI, runtime-resource and source-bound asset checks.
  Mocked `inspect_mobile` fixtures cover both supported ABIs, aapt discovery
  and dump, ID recording/rejection, apksigner invocation and failure paths.
- OHOS invokes Flutter APP assembly after HAP assembly, guards the pinned
  wrapper against project-local precedence (including dangling symlinks),
  and accepts one current unsigned APP at the documented path. HAP/APP
  identity, archive safety, native/assets/permissions, exact nested HAP bytes,
  two-package inventory and final digests are checked through the real
  inspect-to-finalize fixture path. The standalone lock test is preserved.
- The status-read message changes only the caught error text. The test retains
  unknown status, private-exception redaction and retry behavior.
- The three user guides use QFLISQLab, matching user facts/sections, working
  relative navigation and the requested line bounds. The four documentation
  units have separate commits: `6cbbc69`, `9178d58`, `15f0a81`, `85ae8d6`.
  Developer-note preservation has independent approval. Remaining old README
  filenames in developer notes identify dated historical evidence.
- Cloud/native specs now describe the supported ABI set, direct/reusable PR
  workflows, package/log naming, distinct identities, pinned-wrapper guard,
  nested HAP equality and two-package checksums. Cross-app work remains
  research-only until the next owner's explicit contract freeze.

## Findings fixed

None in this full-scope pass. Earlier owner fixes documented in the package
and README reviews are present in the integrated revision. The reviewer
changed no implementation, user documentation or Git state.

## Findings not fixed and remaining gates

No new source defect remains from this review. Main owns these unfinished
acceptance and closeout steps:

1. Obtain successful native and application-package workflows for the current
   PR head before merge. At inspection, native run `46806148044` was
   `in_progress`; application run `46806148058` was `queued`.
2. Establish real APK/HAP/APP production with exact source/core/toolchain,
   producer attempt, artifact metadata, manifests and checksums. Installed
   Flutter source and mocked tests do not establish pinned APP assembly.
3. Update durable execution progress and evidence after those results. The
   current task correctly remains `in_progress`; earlier success is not final
   head/main acceptance. Obtain latest-main workflow success after merge.
4. Complete branch/PR inventory and authorized Temp worktree recycling only
   after merge and preservation checks. Retain all user and peer work.

Formal signing, installation/device acceptance and an ARMv7 port stay outside
this rollout. Central identity support remains attributed owner evidence;
SQL artifact production and any acquisition claim require actual SQL runs.

## Verification

- Local lint, type checks and tests: not run under the cloud-only policy.
- Read-only `gh run view` verified cloud run `46806148043`, attempt 1,
  head `4ecf63b408c1676996636957a558f1ebed02af5c`, conclusion `success`.
- Job `143204547414`: Python syntax, shell syntax, Python contracts,
  actionlint and whitespace steps all `success`.
- Job `143204908055`: Flutter analysis reports `No issues found`; the
  complete suite reports `+268 ~34: All tests passed!`.
- Hosted logs record core `8e031313ffc8d531c5a6b4d131f721f35da04c86`
  and Flutter `62357a93d653bf844f730bb1f4b7cc9e2139d14e`.
- Optional input-resolution job `143204549230` is `skipped`, not passed.
  This PR does not request that optional cloud-validation action; the app
  workflow owns its required current-run resolution separately.
- Only this review record was written. Main owns its commit and push.
