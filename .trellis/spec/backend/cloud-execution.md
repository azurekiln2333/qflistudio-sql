# Cloud-only execution and migration preservation

## 1. Scope / Trigger

Applies to every agent modifying or validating SQL and to migration of its Git and Trellis state. The user requires builds, tests, dependency restoration, and artifact generation on GitHub-hosted runners only.

## 2. Signatures

- `gh workflow run cloud-validation.yml --repo azurekiln2333/qflistudio-sql --ref main -f resolve_inputs=true -f native_run_id=43937691966 -f full_validation=false`
- `python tool/ci/resolve_app_inputs.py --output-dir <runner-temp-directory> --native-run-id <run-id> --native-target <available|all|android|ohos|none> [--allow-current-run] [--archives <missing|all|none>]` (GitHub runner only)
- `python tool/ci/app_build.py <setup-flutter|setup-ohos|stage|build|inspect|finalize>` consumes the reviewed lock through `QFLI_APP_INPUTS_LOCK`. Workflow steps persist that variable through `GITHUB_ENV`.
- Publication: write `D:/MyNewProjects/_orchestra/push/qflistudio-sql.json` with `{ "repo": "qflistudio-sql", "commit": "<full SHA>", "allow": [] }`. The coordinator reads the matching result file. Do not invoke `git push` directly.
- Local inspection: `git status`, `git ls-remote --heads <explicit-url>`, `git diff`, `gh run view`, and text/hash inventory.

## 3. Contracts

The resolver requires `GITHUB_ACTIONS=true` and `RUNNER_ENVIRONMENT=github-hosted`. It streams archive bytes on the runner, verifies existing size/digest anchors, and emits a candidate lock under runner temporary storage. It never replaces the tracked input lock or commits changes.

Native artifact records bind artifact ID, SHA-256, source SHA, producer job, run ID and expiry. An overall failed run can contain a successful producer job. Validate that producer and its artifact, not only the aggregate result.

For the current application run, authenticate repository, workflow path, event, checkout, run ID and run attempt. `headSha` is the GitHub API head; `sourceSha` is the actual built revision, including the authenticated PR merge revision. Do not substitute one for the other. Bind record/API/producer/runner attempt and require the exact successful hosted `Fresh native inputs / <target>` producer. Artifact creation must fall inside the producer interval. The inner native manifest binds the built source revision; it does not currently contain a runAttempt field.

Every app row downloads the same `app-input-resolution` candidate to runner temporary storage and verifies its SHA-256 before helper execution. The core checkout sibling is `qflistudio-core`; the Dart package remains `qfli_studio_core`. The authorized CORE_REF wave pin is `1ae4674a4b153701b0c3b3ff04b1a1b77a318611`, with `migrationFinal=true` and `migrationStatus=final_core_published_consumer_validation_pending`. These fields record the published core pin, not SQL test acceptance. Keep the lock, workflow assertions and intermediate contract aligned.

All SQL platforms use the locked Flutter-OH SDK. After SDK bootstrap and before package resolution or build, both workflows explicitly invoke `python -B ../qflistudio-core/tool/ci/prepare_flutter_core.py --flavor ohos --sdk-root "$QFLI_FLUTTER_ROOT" --sdk-revision 62357a93d653bf844f730bb1f4b7cc9e2139d14e`. Core preparation verifies the SDK identity and preserves the OHOS view. Do not choose the flavor from the application target platform or pass the optional application scan: SQL intentionally uses `TargetPlatform.ohos`.

The application must declare both dependency overrides: `re_editor` at `../qflistudio-core/vendor/re_editor` and `xterm` at `../qflistudio-core/vendor/xterm`. Dependency-package overrides are not inherited by the consuming application. Check all three resolved package roots (core, editor and terminal) against the pinned sibling before packaging. Hosted xterm 4.0.0 lacks the required UnicodeV11 and OHOS behavior; do not patch core casts or platform cases to accommodate that wrong dependency.

Native source evidence uses an exact 57-file allowlist, not a full repository archive. Six explicit source/evidence upload paths include the member report and provenance checksums. Android Flutter intermediate evidence contains only the ABI-specific `app.so`, manifest and checksums, is bounded at 256 MiB, and has seven-day retention. Validate platform, source, lock, repository, run ID and attempt before stamping evidence. Other artifacts retain 14 days. Non-Android Flutter intermediates remain an explicit implementation gap.

Durable Trellis specs, scripts, skills, tasks and journals must survive cloning. Ignore local identity, session pointers, caches, logs containing private data, SDKs and generated binaries. A clean Git status alone does not prove completeness when durable roots are ignored.

`declared_flutter_assets(root)` exposes malformed or unsafe asset declarations as `RuntimeError`. Keep `relative_path(name)` unchanged: archive/checksum callers depend on its `ValueError` rejection. Translate only at the asset-parser boundary, preserving the cause. Mapping-style declarations and parent traversal must remain rejected.

## 4. Validation and Error Matrix

| Condition | Required result |
| --- | --- |
| Local or self-hosted resolver execution | Refuse before network or output writes |
| Missing archive trust anchor | Refuse hash generation |
| Wrong archive size/digest | Fail without promoting candidate |
| Failed/missing native producer or expired artifact | Fail required target |
| Current PR API head differs from authenticated merge checkout | Keep both identities; validate their event relationship |
| Wrong attempt, producer name, event or artifact creation interval | Reject candidate/consumer input |
| Unsupported asset mapping or unsafe asset path | Asset parser raises RuntimeError; shared path validator retains ValueError |
| Consumer resolves hosted xterm instead of the core vendor | Reject package binding; repair consumer override and lock, preserve core/SDK pins |
| Oracle MySQL 8.4.6 on Android ARMv7 | Preserve upstream 64-bit guard and failed target evidence; record the port/product decision and downstream package omissions as migration follow-ups |
| Historical signing values or device captures | Preserve privately; sanitize current source without rewriting history |
| Dirty detached worktree whose HEAD is already merged | Preserve uncommitted deltas before cleanup |
| Database backup inside ignored build directory | Exclude from Git and preserve for owner review |

## 5. Good / Base / Bad Cases

Good: source and durable Trellis records are committed; a clean target clone has the same commit and tree; GitHub jobs provide explicit results.
Base: helper contracts pass in GitHub but platform builds or signing remain pending. Record that limited scope.
Bad: describe missing tests, unsigned iOS archives, or a pending core update as complete product acceptance. Migration acceptance requires the complete hosted SQL suite and clean GitHub/source/target parity, with platform and release limitations listed as follow-ups under the 2026-11-27 SQL ruling.

## 6. Tests Required

Run resolver fixtures, Python syntax, shell syntax, workflow lint, Flutter analysis/tests and platform package checks only in GitHub Actions. Resolver fixtures assert local/self-hosted refusal, missing anchors, size mismatch, expired artifacts, source mismatch and successful jobs inside failed runs. Helper/resolver fixtures must exercise PR API-head versus built-merge identity, wrong attempts/producer/time bounds, and historical successful producers inside failed runs. Source-policy fixtures assert exact archive membership; intermediate fixtures reject foreign run/platform/lock evidence. These definitions are not an execution result.

Asset fixtures must reject both `- path: assets/product_icons/` and `- ../outside/` through the parser's RuntimeError contract. Cloud run `45955013018` exposed the former escaping as ValueError; do not weaken path safety to make the fixture pass.

## 7. Wrong vs Correct

Wrong: delete all of `build/mysql-port` because Git ignores it.
Correct: preserve production databases, verified runtime capsules and unique scripts; remove only an inventoried disposable subset.

Wrong: claim that local `main` is ahead of GitHub using a stale CNB tracking ref.
Correct: query each configured endpoint and compare actual object IDs.

Wrong: report all discovered Linux ELF files as dependency-inspected when only three `ldd` targets ran.
Correct: record the three actual paths and count; keep full closure inspection explicitly unrun.
