# Technical Design

## Boundaries

This task owns the `qfli_sql` repository and its handoff clone. Other product repositories remain under their owners. The shared target root is `E:\MyNewProjects\QFLIProjects`; the SQL clone is `E:\MyNewProjects\QFLIProjects\qflistudio-sql`.

## Canonical Git State

Use GitHub repository `azurekiln2333/qflistudio-sql` as the only remote. Keep `origin` with one fetch URL and one push URL. Fetch with pruning before branch review. Compare commit IDs and tree IDs rather than relying on directory timestamps.

The source `main` is the integration branch. For each discovered branch, record its tip, ancestry, and merge result. Keep reviewed refs during this migration; no branch deletion is required. A branch with unique commits must be merged or explicitly deferred with an owner decision. Publish only through the orchestra push gate after a clean-state and content review.

## File Classification

Use four classes before staging:

1. Product source and configuration: commit when intentional and reproducible.
2. Trellis progress: commit active task files, research, specs, journals, and archived task records that are not excluded by project policy.
3. CI inputs: commit workflows, scripts, lock files, manifests, and provenance data required by GitHub runners.
4. Local output: ignore build directories, caches, downloaded SDKs, generated binaries, logs, temporary marker files, and private data. Preserve reviewed items outside the source tree without deleting them.

Unknown files stay unstaged until their owner and purpose are established.

## CI Layout

The application workflow checks out SQL as `qfli_sql` and shared core as `qflistudio-core`. The dependency path is `../qflistudio-core`; the Dart package name remains `qfli_studio_core`. CI and the target workspace use the same sibling contract. The authorized CORE_REF wave pins published core `1ae4674a4b153701b0c3b3ff04b1a1b77a318611`. The lock records `migrationFinal=true`; SQL validation at this pin remains required. Both workflows explicitly prepare the core in OHOS mode after the unchanged Flutter-OH SDK bootstrap.

The native workflow produces Android, OHOS, and iOS native packages. The application workflow produces Android, iOS, OHOS, Linux, Windows, and macOS packages. Both workflows must upload packages and logs with retention settings and keep generated files outside the Git tree or under ignored paths.

Main pushes and pull requests run cloud validation. Manual dispatch retains targeted retries. A small input-resolution workflow runs first so missing archive hashes can be measured on a GitHub-hosted runner before application packaging. The application helper and its tests must exist at the paths the application workflow invokes.

## Target Handoff

The 2026-11-28 CORE_REF wave supersedes the earlier `476a30a` baseline pin.
The published pin requires a new gate, target parity/ACK and hosted suite.
The upstream Oracle ARMv7 guard remains intact, with dependent
packaging gaps recorded truthfully. Signing/install/device and full Linux
closure acceptance are follow-ups. These decisions supersede earlier waiting
conditions without changing product scope or inventing platform success.

The target root receives a rule file that prohibits local builds and tests, directs agents to GitHub Actions, and identifies `qflistudio-sql` and `qflistudio-core` as sibling checkout names. The SQL clone is refreshed from GitHub after the source handoff commit is pushed. Verification compares `HEAD`, `git ls-tree -r`, tracked file hashes, branch, remotes, and status.

## Cleanup Safety

Inventory WSL distributions and local output sizes first. Preserve reports and source-bound Trellis evidence in Git. `build/mysql-port` contains production database backups, runtime capsules and unique scripts, so it is not a disposable directory. Dirty detached worktrees need content review even when their commits are ancestors of main. Delete only confirmed output paths after all product owners release them. WSL deletion waits for cross-owner preservation.

The current unified directive limits cleanup to inventory and reversible private preservation. Do not delete output trees or unregister WSL during this migration. Preserve the original signing profile before sanitizing current source; credential rotation and history rewriting are separate owner decisions.
