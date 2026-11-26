# Cloud-only execution and migration preservation

## 1. Scope / Trigger

Applies to every agent modifying or validating SQL and to migration of its Git and Trellis state. The user requires builds, tests, dependency restoration, and artifact generation on GitHub-hosted runners only.

## 2. Signatures

- `gh workflow run cloud-validation.yml --repo azurekiln2333/qflistudio-sql --ref main -f resolve_inputs=true -f native_run_id=43937691966 -f full_validation=false`
- `python tool/ci/resolve_app_inputs.py --output-dir <runner-temp-directory> --native-run-id <run-id> --native-target available` (GitHub runner only)
- Local inspection: `git status`, `git ls-remote --heads <explicit-url>`, `git diff`, `gh run view`, and text/hash inventory.

## 3. Contracts

The resolver requires `GITHUB_ACTIONS=true` and `RUNNER_ENVIRONMENT=github-hosted`. It streams archive bytes on the runner, verifies existing size/digest anchors, and emits a candidate lock under runner temporary storage. It never replaces the tracked input lock or commits changes.

Native artifact records bind artifact ID, SHA-256, source SHA, producer job, run ID and expiry. An overall failed run can contain a successful producer job. Validate that producer and its artifact, not only the aggregate result.

Durable Trellis specs, scripts, skills, tasks and journals must survive cloning. Ignore local identity, session pointers, caches, logs containing private data, SDKs and generated binaries. A clean Git status alone does not prove completeness when durable roots are ignored.

## 4. Validation and Error Matrix

| Condition | Required result |
| --- | --- |
| Local or self-hosted resolver execution | Refuse before network or output writes |
| Missing archive trust anchor | Refuse hash generation |
| Wrong archive size/digest | Fail without promoting candidate |
| Failed/missing native producer or expired artifact | Fail required target |
| Dirty detached worktree whose HEAD is already merged | Preserve uncommitted deltas before cleanup |
| Database backup inside ignored build directory | Exclude from Git and preserve for owner review |

## 5. Good / Base / Bad Cases

Good: source and durable Trellis records are committed; a clean target clone has the same commit and tree; GitHub jobs provide explicit results.
Base: helper contracts pass in GitHub but platform builds or signing remain pending. Record that limited scope.
Bad: describe missing tests, unsigned iOS archives, or a pending core migration as complete acceptance.

## 6. Tests Required

Run resolver fixtures, Python syntax, shell syntax, workflow lint, Flutter analysis/tests and platform package checks only in GitHub Actions. Resolver fixtures assert local/self-hosted refusal, missing anchors, size mismatch, expired artifacts, source mismatch and successful jobs inside failed runs.

## 7. Wrong vs Correct

Wrong: delete all of `build/mysql-port` because Git ignores it.
Correct: preserve production databases, verified runtime capsules and unique scripts; remove only an inventoried disposable subset.

Wrong: claim that local `main` is ahead of GitHub using a stale CNB tracking ref.
Correct: query each configured endpoint and compare actual object IDs.
