# GitHub canonical sync and CI artifact cleanup

## Goal

Make GitHub the canonical source for the SQL product repository, preserve all intentional source and Trellis progress, and hand off a clean clone under the shared product-line workspace.

## Initial Audit Facts (historical, 2026-11-26)

- Source workspace: `D:\MyNewProjects\qfli_sql`.
- Product-line handoff root: `E:\MyNewProjects\QFLIProjects`.
- `E:\MyNewProjects\QFLIProject` does not exist. It is not the handoff path.
- `QFLIProjects` contains 13 independent repositories. `qflistudio-sql` is already a GitHub-only clone at `main` commit `7d80a06` and is clean.
- The source repository has one fetched branch, `origin/main`. Local `main` is 14 commits ahead and is not behind.
- The source remote has one fetch URL and five push URLs. GitHub is `https://github.com/azurekiln2333/qflistudio-sql.git`; other push URLs are not canonical.
- Current local build output is under `build/` and is approximately 10.5 GiB. The repository ignore rules exclude the known Flutter, native, OHOS, CMake, and test output paths.
- WSL has five stopped distributions: `Ubuntu`, `qfli-terminal-test`, `qfli-terminal-al3-clean`, `qfli-terminal-al3-test`, and `qfli-java-build`.
- The core owner reports that `qflistudio-core` final migration SHA is not ready. GitHub `main` commit `ee83f1c0d72708547d0692e6cd05498d3539ce02` is only a baseline.

## Requirements

1. Audit every local branch, fetched remote branch, remote URL, tracked file, untracked file, ignore rule, and Trellis task before mutating Git state.
2. Preserve intentional SQL source, platform files, CI files, documentation, tests, research, active Trellis tasks, archived Trellis tasks, and agent configuration required for future handoff.
3. Exclude confirmed local outputs, caches, generated build directories, WSL build images, temporary diagnostic markers, and other non-source artifacts. The 2026-11-27 unified directive requires inventory and private preservation only; no deletion or WSL unregistration.
4. Make GitHub the only configured remote for this clone. Keep one GitHub fetch URL and one GitHub push URL.
5. Reconcile all local and remote branches. Merge every confirmed remote branch into `main`; record that only `main` currently exists on GitHub if no other remote branch is found.
6. Commit all intentional changes, including the complete `.trellis` progress needed for another PC to resume work.
7. Update CI so GitHub Actions can build native inputs and application packages on Windows, Linux, macOS, iOS, Android, and OHOS. CI must create outputs in runner temporary storage or ignored build paths and upload packages and reports as artifacts.
8. Resolve the application CI helper contract. `app-build.yml` currently references `tool/ci/app_build.py` and `test_app_build.py`, which must be present and committed or the workflow must be corrected.
9. Do not run local product builds or tests during this task. Use static inspection, Git checks, and GitHub CI evidence only.
10. Write target-workspace rules under `E:\MyNewProjects\QFLIProjects` that forbid local builds and tests and direct agents to GitHub Actions artifacts.
11. Clone or refresh `qflistudio-sql` in the target root from GitHub only, then compare commit, tracked tree, file hashes, branch, remote, and clean status with the source handoff commit.

## Out of Scope

- Publishing or deleting other product repositories owned by other coordinators.
- Treating the core baseline `ee83f1c...` as the final core migration.
- Local Flutter, native, OHOS, mobile, desktop, or installer builds and tests.
- Deleting WSL distributions before cross-product preservation sign-off.
- Committing build outputs, private credentials, downloaded SDKs, dependency caches, or local diagnostic exports.

## Acceptance Criteria

The 2026-11-28 `core-ref-wave-2.md` ruling authorizes published core pin
`8e031313ffc8d531c5a6b4d131f721f35da04c86` and supersedes the baseline pin
below. Align the lock, checkout, guards and current pin documentation in one
commit. Apply the core consumer preparation contract, then require the ordinary
exact-SHA gate, target parity/ACK and hosted SQL suite before `done.json`.

The later `ci-decoupled.md` and `core-320px-overflow.md` decisions separate
source migration from CI completion. SQL source and target are accepted at
`d42e14dfc225c9e4a26d5273782a607bfe73d458`, tree
`f912ccc172fcc04d3eb8b9f88d80f0bc9a762153`, with clean GitHub-only clones and
the target acknowledgement. This counts as migrated for core release.
Baseline reproduction is stopped. The two remaining 107px layout failures
must retain every assertion. Their hosted logs do not name a widget owner.
Current-source diagnostic output may expose the original error details;
it does not itself repair layout or prove ownership. A core-owned repair
belongs to the core owner, followed by the coordinated final-core pin update
and complete hosted suite before `done.json`. An app-owned repair belongs
to SQL and must pass the ordinary publication and validation gates.

The 2026-11-27 SQL-specific and core-last orchestra decisions govern migration
acceptance. Core `476a30acee21dc486ee2849dd8064a7be665e4d5` is the approved
migration pin. A final core update, upstream Oracle ARMv7 support, signing,
installation/device acceptance and full Linux dependency closure are explicit
follow-ups. Complete hosted contracts, analysis and widget tests still must
pass; migration completion must not be described as six-platform release
acceptance. Preserve every platform's actual outcome and missing evidence.

- [ ] Source `main` contains every intentional local commit and approved working-tree change.
- [ ] GitHub `main` resolves to the source handoff commit, and `git fetch --prune` shows no unreviewed branch divergence.
- [ ] The clone has only the GitHub remote and a clean working tree.
- [ ] Every local and fetched remote branch has an explicit merge or exclusion record. No unreviewed unique work remains.
- [ ] `.trellis` active and archived task artifacts needed for SQL handoff are committed and visible after a fresh clone.
- [ ] No tracked path is a build output or intermediate artifact. Ignored output directories are absent from the fresh clone.
- [ ] CI workflow inspection proves platform matrix coverage for Windows, Linux, macOS, iOS, Android, and OHOS, including native inputs, application packages, reports, and artifact upload.
- [ ] CI helper files, pinned dependency inputs, and core checkout layout are complete and consistent with `../qflistudio-core` and the target root naming.
- [ ] Target root contains a no-local-build/no-local-test rule file and its SQL clone uses GitHub only.
- [ ] WSL and local build cleanup has a documented inventory and a separately approved deletion step.
