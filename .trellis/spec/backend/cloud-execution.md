# Cloud-only execution and migration preservation

## 1. Scope / Trigger

Applies to every agent modifying or validating SQL and to migration of its Git and Trellis state. The user requires builds, tests, dependency restoration, and artifact generation on GitHub-hosted runners only.

The 2026-12-02 product rollout authorization governs current publication.
Historical orchestra push receipts remain evidence for their exact revisions;
they do not replace the branch/PR and CI rules below.

## 2. Signatures

- `gh workflow run cloud-validation.yml --repo azurekiln2333/qflistudio-sql --ref <reviewed-ref> -f resolve_inputs=true -f native_run_id=<validated-native-run-id> -f full_validation=false`
- `python tool/ci/resolve_app_inputs.py --output-dir <runner-temp-directory> --native-run-id <run-id> --native-target <available|all|android|ohos|none> [--allow-current-run] [--archives <missing|all|none>]` (GitHub runner only)
- `python tool/ci/app_build.py <setup-flutter|setup-ohos|stage|build|inspect|finalize>` consumes the reviewed lock through `QFLI_APP_INPUTS_LOCK`. Workflow steps persist that variable through `GITHUB_ENV`.
- PR source authentication uses `GET /repos/{repository}/git/commits/{GITHUB_SHA}`
  in both the resolver and native artifact consumer. This reads immutable Git
  metadata, not a moving PR merge ref.
- Publication: `git push -u origin <branch>` for code/workflow changes, followed
  by a PR targeting `main`. Only documentation/Trellis-only commits may use
  `git push origin main` directly.
- Remote inspection: `git remote get-url --all origin` and
  `git remote get-url --push --all origin`; both must name GitHub endpoints.
- CI inspection: `gh pr checks <pr-number>`, `gh run list --branch main`, and
  `gh run view <run-id> --log-failed`, with
  `--repo azurekiln2333/qflistudio-sql` when outside the SQL checkout.
- Local inspection: `git status`, `git ls-remote --heads <explicit-url>`, `git diff`, `gh run view`, and text/hash inventory.

## 3. Contracts

Main serializes Git mutations. Inspect `git status` before each commit and stage
only the finished unit's files. Preserve peer changes. Commit each completed
unit with an English imperative Conventional Commit and no attribution footer,
then push it to GitHub. Code/workflow changes require a branch and PR. Applicable
or selected PR checks and workflow aggregates must report success before merge.
A required selected job that failed, skipped or remains pending blocks merge.
Record intentionally unselected optional jobs as skipped, not passed; for
example, input resolution is optional when `resolve_inputs=false`.
Build/test workflows must declare `pull_request`. Documentation
and Trellis-only commits may publish directly to `main`; a mixed code/docs
commit follows the PR rule. The old orchestra-only push prohibition is
superseded for this approved rollout.

After each push, use gh to track that exact revision's workflows. After merge,
verify all workflows for the latest `main` commit, not a previous green commit.
Record the full source/core SHAs, PR head and built merge SHA where applicable,
run ID/attempt, job conclusions and artifact metadata. Keep failed/skipped jobs
explicit. After merge and preservation checks, detach eligible temporary
worktrees, use `git worktree move` to move them into
`E:/MyNewProjects/Temp/ARecyclerBin/`, then remove the merged branch refs.
Do not delete their files. Report
worktrees outside the authorized Temp root. Final closeout requires only
`main`/`origin/main` (plus symbolic `origin/HEAD`), no open PRs and successful
workflows at the latest `main` SHA.

The resolver requires `GITHUB_ACTIONS=true` and `RUNNER_ENVIRONMENT=github-hosted`. It streams archive bytes on the runner, verifies existing size/digest anchors, and emits a candidate lock under runner temporary storage. It never replaces the tracked input lock or commits changes.

Native artifact records bind artifact ID, SHA-256, source SHA, producer job, run ID and expiry. An overall failed run can contain a successful producer job. Validate that producer and its artifact, not only the aggregate result.

`NATIVE_TARGET_ARTIFACTS` defines required producers independently of historical
lock entries: `android` requires `native-android-arm64-v8a` and
`native-android-x86_64`, `ohos` requires `native-ohos-arm64`, and `all` requires
their union. Removing a supported lock key must not remove its requirement.
Missing supported artifacts invalidate required-target resolution; `available`
reports missing supported artifacts and clears their candidate entries instead
of reusing old receipts. Preserve unsupported ARMv7 records in the tracked lock
and leave them out of current rollout requirements. Its low-level plumbing and
upstream 64-bit guard remain unchanged.

`native-build.yml` declares a literal `pull_request` trigger for `main`.
`app-build.yml` also calls it as `Fresh native inputs` in the same app run.
The separate native PR run does not supply the app candidate: the app resolver
authenticates only its own completed producers with `--allow-current-run`.
Native handoff fails if any selected producer or source-input job fails.

The current parent run API can report `queued` while its native producers are
complete and an application job is executing. Accept `queued`, `in_progress`
or `completed` only alongside the complete current-run identity checks and
successful completed hosted producer records. The aggregate state cannot
replace producer conclusions or weaken run/attempt/source/time binding.

For the current application run, authenticate repository, workflow path, event, checkout, run ID and run attempt. `headSha` is the GitHub API head; `sourceSha` is the actual built revision, including the authenticated PR merge revision. Do not substitute one for the other. Bind record/API/producer/runner attempt and require the exact successful hosted `Fresh native inputs / <target>` producer. Artifact creation must fall inside the producer interval. The inner native manifest binds the built source revision; it does not currently contain a runAttempt field.

Rerunning only failed application jobs increments `GITHUB_RUN_ATTEMPT` but
can leave a previous attempt's native producer and candidate lock in use.
Start a fresh full application run at the same immutable source revision.
This gives the native producers, handoff, resolver and package jobs one run
and attempt. Rerunning all jobs under an existing run ID can leave duplicate
unexpired artifact names, which the resolver rejects.

For PR builds, require complete lowercase 40-hex event base/head SHAs. The event
head must equal the authenticated workflow API head. Require a positive integer
event `number` (not a boolean), the same `pull_request.number`, and exact
`GITHUB_REF=refs/pull/<number>/merge`. Query the repository's immutable Git commit
by the validated `GITHUB_SHA`. Its response `sha` must equal that source, and
its `parents` must contain exactly two entries in `[event base, event head]`
order. The actual checkout must also equal `GITHUB_SHA`. Apply the same contract
in the resolver and consumer; API errors and malformed metadata fail closed.
`pull_request.merge_commit_sha` is advisory event metadata. A stale, null or
missing value neither authenticates nor rejects a source that passes the
independent immutable-commit checks. Never replace these checks with a fetch of
the current PR ref or relax producer/attempt/artifact binding.

Every app row downloads the same `app-input-resolution` candidate to runner temporary storage and verifies its SHA-256 before helper execution. The core checkout sibling is `qflistudio-core`; the Dart package remains `qfli_studio_core`. The authorized CORE_REF wave pin is `8e031313ffc8d531c5a6b4d131f721f35da04c86`, with `migrationFinal=true` and `migrationStatus=final_core_published_consumer_validation_pending`. These fields record the published core pin, not SQL test acceptance. Keep the lock, workflow assertions and intermediate contract aligned.

All SQL platforms use the locked Flutter-OH SDK. After SDK bootstrap and before package resolution or build, both workflows explicitly invoke `python -B ../qflistudio-core/tool/ci/prepare_flutter_core.py --flavor ohos --sdk-root "$QFLI_FLUTTER_ROOT" --sdk-revision 62357a93d653bf844f730bb1f4b7cc9e2139d14e`. Core preparation verifies the SDK identity and preserves the OHOS view. Do not choose the flavor from the application target platform or pass the optional application scan: SQL intentionally uses `TargetPlatform.ohos`.

The application must declare both dependency overrides: `re_editor` at `../qflistudio-core/vendor/re_editor` and `xterm` at `../qflistudio-core/vendor/xterm`. Dependency-package overrides are not inherited by the consuming application. Check all three resolved package roots (core, editor and terminal) against the pinned sibling before packaging. Hosted xterm 4.0.0 lacks the required UnicodeV11 and OHOS behavior; do not patch core casts or platform cases to accommodate that wrong dependency.

Native source evidence uses an exact 57-file allowlist, not a full repository archive. Six explicit source/evidence upload paths include the member report and provenance checksums. Android Flutter intermediate evidence contains only the ABI-specific `app.so`, manifest and checksums, is bounded at 256 MiB, and has seven-day retention. Validate platform, source, lock, repository, run ID and attempt before stamping evidence. Other artifacts retain 14 days. Non-Android Flutter intermediates remain an explicit implementation gap.

Durable Trellis specs, scripts, skills, tasks and journals must survive cloning. Ignore local identity, session pointers, caches, logs containing private data, SDKs and generated binaries. A clean Git status alone does not prove completeness when durable roots are ignored.

`declared_flutter_assets(root)` exposes malformed or unsafe asset declarations as `RuntimeError`. Keep `relative_path(name)` unchanged: archive/checksum callers depend on its `ValueError` rejection. Translate only at the asset-parser boundary, preserving the cause. Mapping-style declarations and parent traversal must remain rejected.

## 4. Validation and Error Matrix

| Condition | Required result |
| --- | --- |
| Code/workflow commit proposed directly to main | Publish a branch and open a PR first |
| Applicable/selected PR check failed, skipped or pending | Keep the PR unmerged; require success at the current revision |
| Optional job intentionally unselected | Record it as skipped, not passed; require applicable checks and workflow aggregate success |
| Earlier main revision is green | Check workflows for the latest main SHA before closeout |
| Fetch or push URL is not GitHub | Correct the endpoint before publication |
| Local or self-hosted resolver execution | Refuse before network or output writes |
| Missing archive trust anchor | Refuse hash generation |
| Wrong archive size/digest | Fail without promoting candidate |
| Failed/missing native producer or expired artifact | Fail required target |
| Supported producer absent from both lock and run | Fail required target; a missing lock key does not narrow the supported set |
| Historical ARMv7 receipt or failed ARMv7 producer | Preserve history; exclude ARMv7 from supported rollout requirements |
| Current PR API head differs from authenticated merge checkout | Keep both identities; validate their event relationship |
| PR event has stale, null or missing merge_commit_sha | Authenticate immutable source SHA and ordered base/head parents instead |
| PR number/ref, full base/head SHA, commit response SHA or ordered parents differ | Reject in both resolver and consumer |
| Immutable source metadata request fails or returns malformed data | Reject; do not fall back to advisory merge metadata |
| Wrong attempt, producer name, event or artifact creation interval | Reject candidate/consumer input |
| Parent API status queued with completed valid producers | Authenticate all other bindings; do not reject only the aggregate state |
| Queued parent with incomplete or failed selected producer | Reject the producer and candidate |
| Unsupported asset mapping or unsafe asset path | Asset parser raises RuntimeError; shared path validator retains ValueError |
| Consumer resolves hosted xterm instead of the core vendor | Reject package binding; repair consumer override and lock, preserve core/SDK pins |
| Oracle MySQL 8.4.6 on Android ARMv7 | Preserve upstream 64-bit guard and failed target evidence; record the port/product decision and downstream package omissions as migration follow-ups |
| Historical signing values or device captures | Preserve privately; sanitize current source without rewriting history |
| Dirty detached worktree whose HEAD is already merged | Preserve uncommitted deltas before cleanup |
| Database backup inside ignored build directory | Exclude from Git and preserve for owner review |

## 5. Good / Base / Bad Cases

Good: source and durable Trellis records are committed; a clean target clone has the same commit and tree; GitHub jobs provide explicit results.
Good: publish a code change through a green PR, then verify all latest-main
workflows and record their exact source/core/run evidence.
Good: a PR event has a stale merge_commit_sha, but its full base/head, PR ref,
immutable commit parents, workflow API head and actual checkout all bind.
Base: helper contracts pass in GitHub but platform builds or signing remain pending. Record that limited scope.
Bad: accept a PR source with a different parent order or base revision merely
because its merge_commit_sha matches GITHUB_SHA.
Bad: describe missing tests, unsigned iOS archives, or a pending core update as complete product acceptance. Migration acceptance requires the complete hosted SQL suite and clean GitHub/source/target parity, with platform and release limitations listed as follow-ups under the 2026-11-27 SQL ruling.

## 6. Tests Required

Run resolver fixtures, Python syntax, shell syntax, workflow lint, Flutter analysis/tests and platform package checks only in GitHub Actions. Resolver fixtures assert local/self-hosted refusal, missing anchors, size mismatch, expired artifacts, source mismatch and successful jobs inside failed runs. Helper/resolver fixtures must exercise PR API-head versus built-merge identity, wrong attempts/producer/time bounds, and historical successful producers inside failed runs. Source-policy fixtures assert exact archive membership; intermediate fixtures reject foreign run/platform/lock evidence. These definitions are not an execution result.

Resolver fixtures must reject every missing or failed supported producer,
including one whose lock key is absent. Cover `available` partial results,
preserved ARMv7 receipts and both current-run Android provenance records.
Workflow contracts must retain literal PR triggers, same-run reusable native
producers and failure propagation. Package/log selectors and platform-specific
identities follow [Mobile Native CI](./native-ci.md).

Both resolver and consumer fixtures must accept stale/null/missing advisory
merge metadata only with valid independent bindings. Reject malformed base/head
SHAs, boolean or mismatched PR numbers, wrong refs, wrong commit response SHAs,
missing/reordered/extra parents and checkout mismatch. Consumer integration
fixtures must exercise the added immutable commit request in the real
`fetch_native` call path, including its exact repository/source endpoint.

Cover queued aggregate status in the resolver and consumer. The same fixtures
must still reject incomplete/failed producers, stale attempts, changed source
and artifact times outside the successful producer interval. Run app helper
contracts on hosted Windows and macOS as well as Linux; archive-name behavior
differs by operating system even when the input ZIP bytes are identical.

Asset fixtures must reject both `- path: assets/product_icons/` and `- ../outside/` through the parser's RuntimeError contract. Cloud run `45955013018` exposed the former escaping as ValueError; do not weaken path safety to make the fixture pass.

## 7. Wrong vs Correct

Wrong: use an old push-gate receipt to authorize a code commit directly to main.
Correct: push the reviewed branch, obtain successful PR checks, merge and verify
the latest main workflows. Documentation/Trellis-only changes may push main.

Wrong: require event.pull_request.merge_commit_sha == GITHUB_SHA as the PR
source proof. Run 46806148058 rejected a valid merge with ordered parents
matching the run's recorded base/head before any application package built.
Correct: bind event base/head and PR number/ref to the immutable source commit
API, workflow head and actual checkout in both resolver and consumer.

Wrong: delete all of `build/mysql-port` because Git ignores it.
Correct: preserve production databases, verified runtime capsules and unique
scripts. Move only approved temporary worktrees/files to the user's recycler;
the user owns deletion.

Wrong: claim that local `main` is ahead of GitHub using a stale CNB tracking ref.
Correct: query each configured endpoint and compare actual object IDs.

Wrong: report all discovered Linux ELF files as dependency-inspected when only three `ldd` targets ran.
Correct: record the three actual paths and count; keep full closure inspection explicitly unrun.

Wrong: relabel an earlier native candidate with the new attempt number.
Correct: resolve a new candidate from the fresh run's successful producers
and verify each artifact's creation time against its producer's interval.
