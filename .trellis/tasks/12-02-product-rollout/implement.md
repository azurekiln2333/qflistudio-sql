# SQL rollout execution plan

## Ordered deliverables

1. Complete planning research and this task's final review.
   Read global/project/workflow in order; verify model and Pi footers.
2. Persist collaboration rules as a standalone documentation commit on main.
3. After planning review, run task.py start and create the implementation branch.
   Publish the verified .version metadata and required ignore rules. Keep the
   generated template-hashes index ignored because it records local .claude/
   and .pi/ runtime state that is absent from clean clones.
4. Align Android native/app/resolver target contracts to the supported 64-bit
   ABIs. Add native workflow pull_request and preserve current-run provenance.
5. Add OHOS assembleApp, output discovery, identity/archive inspection and
   two-package manifest/checksum coverage. Extend meaningful hosted fixtures.
6. Rename log artifacts to logs-<artifact> and prove package-only selection.
   Record the central owner's distinct-platform-identity dependency.
   Add the release descriptor against actual output paths and update bounded
   status-failure wording. Commit each finished unit and push its branch.
7. Open the PR. Read all PR run results with gh. Fix concrete failed checks,
   obtain independent full-scope review, then merge only after all CI succeeds.
8. Write developer-notes preservation and three user READMEs, using section 5
   of the master plan and the readme research inventory. Each file gets its own
   conventional commit and push. Workflow link/lint changes use another PR.
9. Update cloud/native specs for the approved publication policy and packaging
   contracts. Record exact source/core, run/job IDs and artifact metadata.
10. Fetch --prune and inventory branches/worktrees/PRs. Prove merge or push
    archive tags before removing obsolete refs. Detach/recycle Temp worktrees.
11. Complete Trellis records and verify latest main workflows through gh.
    Report three README paths/commits, main SHA, runs and actual conclusions.

## Context and ownership

implement.jsonl and check.jsonl supply real spec/research context.
p2: helper/packaging tests. p3: workflows and coordinated resolver contracts.
p4: metadata and independent review. p5: release descriptor and UI wording.
Main integrates, updates specs and owns all Git mutations.
README depends on the completed source-fact inventory and output decisions.
Branch closeout depends on merged work, green main CI and preservation evidence.

## Hosted checks

- Actionlint, shell syntax and Python helper/resolver/provenance contracts.
- Flutter analysis and full test suite against the immutable shared core.
- Real native producers and all existing platform package jobs.
- Android release ID/ABI/native/assets/signature and OHOS HAP/APP validation.
- Artifact API metadata, manifest/checksum coverage and descriptor selectors.
- README link/section/length/fact review. Existing Chinese lint, if present,
  targets both docs/ translations and runs only on GitHub Actions.

Local commands are limited to text/Git/gh/Trellis metadata.
Use bounded noninteractive Git network processes. Never execute product tools.

## Progress and evidence

- [x] Required instruction order and main gpt-6-astra / ultra verified.
- [x] Four Pi footers confirmed newapi/gpt-6.1-sol / max.
- [x] Four initial independent Pi research reports completed.
- [x] Collaboration rules published at ccc462c57a8cc2ea8382e8faf1e3848ddcd211da.
- [x] Fetch/branch/worktree/PR inventory: main only, one owner worktree, no PR.
- [x] Independent final planning review approves the corrected design.
- [x] Trellis context metadata validation: exit 0, implement 9/check 12 entries.
- [x] User said continue after final planning review; task is in_progress.
- [x] Main resolved workflow/metadata follow-ups from source and reviewed plans.
  The coordinator attributed EADDRINUSE/ENOBUFS/ECONNREFUSED to local port
  exhaustion, not model concurrency. The network recovered. All four Pi now
  use newapi/gpt-6.1-sol / max and have independent implementation assignments.
- [x] Portable Trellis metadata committed; implementation is published in PR #1.
- [x] Full-scope source and documentation review approves the combined change.
- [x] APK/HAP/APP and descriptor verified on hosted runners.
- [x] Three user READMEs and development notes committed separately.
- [x] Accepted-source workflow gate at 58a2251 and final branch/PR cleanup.
- [ ] Final documentation/archive/journal publication and exact-final-HEAD GitHub seal.

### Accepted implementation and remaining closeout

PR #1 merged on 2026-12-04 at 07:52:15 UTC after Application 47267275176,
Cloud 47267275070 and Native 47267275037 all succeeded at PR head
96b296d8203ae3283c65607efe7bbec3322f8f53. The tested PR merge source was
fc5726d7e0c4ae251479d5dd408a15630e05c67d. Actual main merge
fdca11a9a15b6ce2320cb863722be6fcccca4e53 passed Application 47292709192
and Cloud 47292709222. All eight main application jobs uploaded nine inspected
packages with source/core/attempt and receipt/upload/API checksum bindings.
The core is 8e031313ffc8d531c5a6b4d131f721f35da04c86. Detailed package
records are in research/green-pr-packages.md and research/green-main-packages.md.

Standalone Native 47352273237 validates the merge checkpoint separately.
The later accepted main source is
58a2251ea253c16e93dd006b07cb8badf5a10ad8, with shared core
8e031313ffc8d531c5a6b4d131f721f35da04c86. App 47373126481 attempt 1
(push/main) completed with 16/16 successful jobs. Its normalized final-source
collection binds all eight application jobs, nine package files and eight
artifact archives, with no global or per-job gaps. Observation ran from
2026-12-04T19:50:42.239200+00:00 to 2026-12-04T19:50:57.378434+00:00.
Cloud 47394156598 attempt 1 (workflow_dispatch/main) succeeded with all four
required jobs successful and its optional resolver intentionally skipped.
Standalone Native 47373240944 attempt 1 (workflow_dispatch/main) succeeded
with all six jobs successful. Exact jobs, checkouts, receipts, package hashes,
artifact metadata and upload timestamps are in research/green-main-packages.md.

The accepted-source workflow gate and branch/PR inventory gate are complete.
The 2026-12-04 15:57 UTC inventory recorded only main, origin/main and symbolic
origin/HEAD, no open PRs, and completed local/remote feat/product-rollout cleanup.
Feature tip 96b296d8203ae3283c65607efe7bbec3322f8f53 was proved merged before
ref removal. Detached Temp worktrees remain preserved in ARecyclerBin and the
primary workspace and user icon/ remain in place. Feature-ref cleanup is not
pending. Dated checkpoints below retain their historical failures, pending
runs and open-PR statements without changing the accepted-source result.

Final documentation, task archive and journal publication is a separate root
coordinator gate. Root owns those edits and all commits/pushes. After publishing
them, root will validate the resulting exact final HEAD through GitHub and save
a read-only GitHub seal outside the repository, including source/run/attempt
and actual job conclusions plus final ref/PR verification. Do not claim CI has
already passed for an unwritten or future commit. Do not create another
repository evidence commit merely to record that final seal. Production
signing, installation/device acceptance and ARMv7 support remain outside this
rollout's hosted packaging evidence.

Rules commit cloud run 46727245552 completed with success.
Planning commit 1a11dea88914fb48ea173d407a719b20e3865c9c passed cloud run
46736043157. App run 46736043133 failed the ARMv7 producer and native handoff;
other native producers passed and app jobs were skipped. Packaging acceptance
is outstanding. Branch feat/product-rollout owns the reviewed implementation.

Published implementation checkpoints:

- 0b654d4 adds the release descriptor; 51447dd preserves Trellis version metadata.
- bc517ff publishes reviewed supported native producers and resolver fixtures.
- e726129 reports status-read failures directly and preserves privacy coverage.
- e250f42 separates application logs and adds hosted workflow/selector contracts.
- PR #1 tracks the implementation. Cloud run 46792805940 succeeded at 51447dd;
  newer combined helper/workflow changes still require their own hosted result.
- The central release owner reported distinct-platform-ID support merged at
  90cc3fd6f40fe256c9bab926520148d30d086633 after successful run 46787186705.
  SQL package production and descriptor acceptance remain owned by this task.

Integrated checkpoint 4ecf63b408c1676996636957a558f1ebed02af5c:

- e62e6b254f63fd867e93dce3624dfd4caa7a7afd adds reviewed APK identity and
  unsigned HAP/APP validation, pinned wrapper selection, archive/native/assets
  checks, nested HAP equality, inventories and final hashes. Hosted mocked
  fixtures cover aapt discovery/dump, ID rejection and apksigner invocation.
- Cloud run 46806148043 succeeded: 86 Python contracts, actionlint, no Flutter
  analysis issues, 268 Flutter passes and 34 skips. Its optional resolution
  job was skipped; application resolution has its own required job.
- Hosted logs record core 8e031313ffc8d531c5a6b4d131f721f35da04c86 and Flutter
  62357a93d653bf844f730bb1f4b7cc9e2139d14e. This does not establish actual
  pinned-toolchain application assembly.
- Native run 46806148044 succeeded with all six jobs successful.
- Application run 46806148058 failed at resolver job 143236558742. All native
  producers and their handoff succeeded, but application jobs were skipped.
  The first error is `Pull request API head and built merge revision mismatch`.
  Its built source is 35304cfc521c65cc0e2f7b0ff4291a283ee1fd03. p3 owns a
  provenance-preserving resolver repair and hosted regression coverage.
- Independent source/package/document reviews are recorded in research/.
  PR #1 must remain unmerged until its current head passes required workflows.

Separately committed user documentation:

| Path | Commit |
| --- | --- |
| docs/development.md | 6cbbc69053eb91809bdc691abe405aa85f6f6472 |
| README.md | 9178d5871c8e863b3380ff21998096d227ccd81a |
| docs/README.zh-CN.md | 15f0a813200a7b293de357baa1c05b85ecfe7182 |
| docs/README.zh-TW.md | 85ae8d6306f3b531fc891389a385b90f16942af3 |

The user separately requested an exact CLAUDE.md-only main commit. Published
88fc4623530d8966422212b32b985927c61a35e2 contains only that file. Its temporary
main worktree was detached and moved intact into
E:/MyNewProjects/Temp/ARecyclerBin/qflistudio-sql-claude-rules-20261202.
The primary feature worktree, README worktree and user icon/ remain preserved.

Hosted checkpoint b0abbc27963b8f56787e892cf6e67d0503db863c:

- Cloud run 46826925995 succeeded: 94 Python contracts, workflow lint, zero
  Flutter analysis issues, 268 Flutter passes and 34 skips.
- Native run 46826926001 succeeded with all six jobs successful.
- App run 46826925964 built PR merge source
  017fd82faaa93df8f213252fa6057a26584d962e, with ordered parents main
  88fc4623530d8966422212b32b985927c61a35e2 and this feature head.
  Its same-run producers and handoff 143309172601 succeeded. Resolver
  143309254795 succeeded and every app row verified candidate checksum
  e739d8713f3c7c02e4280894c24199ff21b4b203ffbd7f813ed9e402f457f214.
- Windows job 143309344820 failed its raw backslash ZIP fixture. Python's
  Windows ZIP reader normalizes filename while preserving orig_filename.
  The repair must validate original spelling and exercise actual raw bytes.
- Mobile stage rejected a valid current run while its API aggregate was
  queued. Selected producers remained completed/success with attempt 1.
  Keep all immutable source and producer bindings while admitting this state.
- Linux 143309344972 and both macOS jobs rejected a duplicate tar member.
  Existing logs omit member identity/type; preserve the rejection and add
  precise hosted diagnostics before changing extraction policy.
- iOS 143309344819 produced an unsigned archive, then failed because the
  build changed ios/Runner.xcodeproj/project.pbxproj. Preserve the source
  guard and emit the exact hosted diff before selecting a repair.
- Package hash evidence must be emitted after successful final verification
  into gh-readable logs. Artifact API digests are archive hashes; they cannot
  substitute for APK/HAP/APP byte hashes. No package acceptance is recorded.

Hosted diagnostics checkpoint d0ad1c0da2c292b8d4d52956aa654845b7bc5158:

- Cloud run 46853793343 succeeded: 108 Python contracts, Windows/macOS helper
  suites with 56 tests each, zero Flutter analysis issues, 268 Flutter passes
  and 34 skips. The optional dispatch-only resolver was skipped.
- Targeted Linux run 46854226922, job 143366697279, rejected a repeated
  `mysql-8.4.6-linux-glibc2.28-x86_64-minimal/bin` member in Oracle's matching
  minimal binary archive. At 09:48:52 UTC both records were directory type
  `b'5'`, size zero and empty linkname. Source archive extraction had passed.
- The evidence-backed repair permits only idempotent genuine empty directory
  repeats at real confined directory targets. It preserves first extraction
  metadata and rejects duplicate files, links, type changes and malformed
  directory records. Hosted regressions cover acceptance and refusal cases.
- Targeted iOS run 46856437645 follows the completed Linux dispatch so their
  shared branch concurrency does not cancel either diagnostic. Its exact
  protected-source diff and package result remain pending.
- The complete PR application/native runs remain necessary. Targeted
  diagnostics and helper success do not establish full rollout acceptance.
- Independent static review approved the frozen repeated-directory fix and
  hosted regressions. The review caught and corrected macOS parent-directory
  alias handling and a test that mocked is_symlink instead of lstat.
- Native run 46853793349 completed successfully with all six jobs. App run
  46853793351 completed with successful same-run producers, handoff and resolver.
  Android x86_64 job 143404781207 published app-android-x86_64 artifact
  15597220133. Its receipt binds source 644ede502c1a79c7c432cb01caa54150a04a1f12,
  core 8e031313ffc8d531c5a6b4d131f721f35da04c86 and run attempt 1. Package
  packages/QFLISQLab-1.0.0-android-x86_64.apk has size 46663373 and SHA-256
  1c5664338d32c469c917923b3941131402b13f29dbecd0822909ce57d8b2f979.
- Android arm64 job 143404781102 failed while Maven Central returned HTTP 429
  for Kotlin dependencies. Windows job 143404781111 failed during pub get
  because Git could not check out preserved dependency paths exceeding the
  Windows path limit. OHOS job 143404781046 failed ELF inspection; exact member
  identity/type needs investigation. These are separate from producer proof.
- iOS diagnostic 46856437645 built an unsigned archive before the source guard
  rejected CocoaPods-generated project wiring. The visible scoped diff contains
  framework/group/configuration/script additions and unchanged-ID indentation.
  Preparation must be explicit and validated before any protected baseline is
  advanced. Do not suppress or restore away a post-build source change.

## Hosted desktop and Apple repair progress

- `50ecbfaeb991e52e4526a98f1a6fb82ef17db52d` adds source-mapped Oracle macOS
  dependency relocation with input digest equality and unchanged final closure.
  Cloud `47034042396` identified one ambiguity fixture that resolved in the
  primary bundle context before exercising the fallback. `706538a` corrects
  that fixture; all 22 bundle contracts then passed.
- `7758c9744f95f1909ac489cb3be7b6d1a3a8691e` exposes complete bounded redacted
  protected-source diffs and fixed public Apple integration text. It preserves
  the protected project byte guard. Cloud `47039251872` found one Windows
  fixture translating LF to CRLF; `d17324c` uses explicit fixture bytes.
- Exact `d17324caae69b4011dfc8bfb888b2a7609cfdaf0` cloud `47041586894` passed:
  123 helper contracts, 22 macOS bundle contracts, 69 helper tests on each of
  Windows/macOS, actionlint and Flutter analysis/full tests (268 passes,
  34 skips). Native `47041586923` and app `47041587012` remain pending.
- Targeted iOS `47039285859` is bound to `7758c97`. Its native input, handoff
  and resolver succeeded. App job `144032894437` built a 191.2 MB unsigned
  archive, then rejected CocoaPods changes to the protected iOS project.
  The full 14,244-byte diagnostic block and public integration files are now
  readable in job logs; CocoaPods version is 1.17.0. Review the portable PBX
  diff and lockfile before committing. The failed package is not accepted.
- Exact Flutter `62357a93d653bf844f730bb1f4b7cc9e2139d14e` source was served by
  GitHub's flutter/flutter commit/file APIs, with tree
  `1c4e3831755502ca55316cad61fadbd0bbbd5b1c` and CPF-Flutter merge metadata.
  Independent review confirms build app routes to assembleApp and prefers a
  project-local hvigorw; the committed helper rejects that override. This
  resolves the earlier source-proof gap, not hosted OHOS package acceptance.
- Commit portable Podfiles, xcconfig includes and workspace references from
  that pinned source. PBX and lockfile changes still require the hosted diff.
  Keep the source guard and original package identities intact.

## Deferred approved work

The OHOS final-pack repair is source-reviewed with its hosted regression
fixtures. See research/ohos-final-pack.md and the native-ci spec for the exact
preservation command, metadata authority and immutable old-head evidence.
The original HAP remains authoritative. New hosted cloud contracts and actual
HAP/APP receipts must pass before this repair is accepted or PR #1 is merged.

The next checkpoint is `fc7d3b72ecb0b76542be6c729e55a4a844036e93`, with
cloud `47052739572` and native `47052739587` successful. App `47052739569`
produced verified Linux, Windows and both Android packages. OHOS and Apple
failures remain explicit in `research/hosted-platform-checkpoint.md`, with
immutable source/job identities and package hashes. Main `51669f2` now includes
the three user READMEs and developer notes; the docs branch and temporary
worktrees were closed out under the preservation policy. PR #1 remains open.

Hosted checkpoint f345e3d2969819e6f9acbae788be5b3a14e98844:

- Cloud 46873763111 and Native 46873763081 succeeded. Application 46873763126
  failed; both Android application jobs succeeded. Apple/OHOS/desktop repairs
  remain required before merge.
- Targeted Linux 46873822288 passed native staging, proving the repeated empty
  TAR directory repair reached application compilation. CMake then rejected
  missing `libsecret-1>=0.18.4` in flutter_secure_storage_linux. Add its hosted
  development package, preserving all selected platform gates.
- Windows needs Git long-path support before pinned dependency checkout. The
  observed failure was `Filename too long`, not a reason to remove source.

The separate cross-app toolchain request follows this rollout. Its source is
../qflistudio-next/.trellis/tasks/12-02-cross-app-toolchains/prd.md, section 4.
SQL owns an Android toolchain module/artifact, OHOS receiver integration and
truthful SQL-query capability declarations. Next froze the contract at
8be1e97651bd7a3ebd64e1ef2018bd5328b8ee5c; SQL acknowledged it to w6D:p1.
Read design.md, implement.md and research/capability-matrix.md at that revision
before the separate implementation task. Rollout remains first.

The producer is app-build.yml, artifact qfli-toolchain-sql-android, selecting
packages/qfli-toolchain-sql-*-android-arm64-x64.apk. The new universal APK uses
com.azurekiln.qfli.sql.toolchain and a real PIE driver, preserving both app IDs.
Next confirmed one query descriptor and one engine token per platform:
engine=sqlite requires options.engine=sqlite; reject mysql, and select
statement/script only from queryModes. This needs no schema change.
The amendment 2 contract review covered
9e74ae678acf87573700161c38bc83e4aa09334f, design blob
e791debc8f9518009ba3b412461cce8ca1244cae. Exact Git-object review covers its
design/implementation delta and amendment2-review-receipt. Amendment 1 at
a22773e89f6a04bfcb3006342c10da84fd1217cb remains authoritative for unchanged
OHOS/capability/release boundaries. Android lease versions are canonical positive
int64 decimal strings. Entry paths use the specified UTF-8/character limits.
Separate pre-accept syntax/envelope rejection from accepted semantic errors;
preserve fractional/exponent numeric tokens without integer coercion. Next owns
the complete private snapshot lease (32 MiB, 4096 files, 64 components), separate
from SDK assets. SQL traverses search-only ancestors with confined no-follow
checks. No new release schema alternative or implementation acceptance follows
from the contract receipt. Exact ACK was sent to Next w6D:p1.
The current frozen contract is revision 1 amendment 3 at
`2ceb001003b4185b01544242116bb7fb0d07e1e4`, design blob
`8117175f49c174d190b340e29d4851a4bc8dba34`. Independent exact-object review
read the full amendment delta, review receipt and canonical vectors (blob
`e08296014837f5095f462db3e62af126d8a6bb85`) and found no SQL-owned blocker.
Query descriptors require a nonempty unique statement/script queryModes array;
other actions omit it. Preserve array order and require options.mode membership.
Recursive canonical string escaping and Unicode scalar key order follow the
four exact byte/digest vectors. Compiled-driver ABI mismatch is pre-accept;
escaped semantic NUL is accepted then rejected as bad_request. Snapshot, lease,
OHOS and release rules are unchanged. The HTTP draft remains unfrozen.
SQL sent the exact contract ACK to Next. Core and Next confirmed their green
implementation/UID harness/uploader/verifier pins remain undelivered.
Core's green codec/catalog/shared receiver SHA is pending. Next owns the hosted
caller-UID execution gate; central release owns signing and final immutable
receipt validation. Wrappers and packaging can proceed after rollout, while
Core integration waits for its published green commit. Do not conflate this
separate delivery with rollout acceptance.
