# Research: Independent final planning review

- Query: Check the SQL rollout plan against master sections 0, 1, 2 and 5, current user rules, source contracts and the central artifact consumer.
- Scope: Internal read-only planning/source review, including the sibling central release consumer.
- Date: 2026-12-02.
- Verdict after re-review: **APPROVE the planning content for final user review**. The two release-contract findings have explicit dispositions. This is not implementation approval or product acceptance. Main retains the context-manifest gate.

## Re-review result

The revised PRD, design and execution plan resolve the earlier findings:

1. `prd.md:47` requires log exclusion. `design.md:34-35` renames logs to `logs-${{ matrix.artifact }}` and requires a hosted fixture covering package and log names. `implement.md:14` assigns the rename and package-only selector proof. This resolves the planned selector defect while keeping both supported Android ABI artifacts.
2. `prd.md:48` assigns the distinct-identity consumer repair to the central release owner. `design.md:38-42` preserves SQL's existing IDs, prohibits central-repository edits here and requires the central owner's fix plus hosted proof before claiming acquisition acceptance. The dependency is correctly recorded and does not require changing SQL identity or expanding SQL ownership.
3. `prd.md:59-60` and `design.md:55-57` explicitly move `README.en.md` into developer notes, preserve unique technical material from all three old files, use `git mv` for Traditional Chinese and retain literal historical command paths. No stale fourth user README is planned.
4. `implement.md:70-76` records cross-app toolchain work as a later task, dependent on the explicit contract-freeze notice from `w6D:p1`. It is excluded from this rollout's acceptance and does not authorize guessed protocol or metadata implementation.

No new user-owned product question was found. The final planning summary still needs the required user review, including the 64-bit Android scope and the central-consumer dependency. Main must separately verify the two JSONL manifests before starting implementation. The original review evidence below is retained as historical context; its original line anchors refer to the first reviewed plan version.

## Initial findings and dispositions

### P1, resolved in plan: The proposed Android artifact glob also selects log archives

`prd.md:45` and `design.md:31` select `app-android-*` to retain both supported APK ABIs. The current workflow uploads packages as `${{ matrix.artifact }}` at `.github/workflows/app-build.yml:276` and logs as `${{ matrix.artifact }}-logs` at line 285. Therefore the proposed glob selects these four artifacts:

- `app-android-arm64-v8a`
- `app-android-arm64-v8a-logs`
- `app-android-x86_64`
- `app-android-x86_64-logs`

The central consumer does not ignore empty matches. In `../qflistudio-release/scripts/release.py:356`, `_matching_artifacts` selects every `fnmatch` match. At lines 478-485, `_collect_artifact` requires each selected artifact to contain a file matching `packages/*.apk`. SQL log artifacts contain only `reports/` and `manifest.json` (`app-build.yml:286-288`), so the descriptor fails acquisition even when both APK jobs pass.

Recommended SQL-local disposition: preserve current package artifact names and change log artifact names to a nonmatching prefix, such as `logs-${{ matrix.artifact }}`. Include any affected log-name references/contracts in the workflow owner's scope. Keep the descriptor `app-android-*` after proving that it selects exactly the two package artifacts. A hosted contract fixture should include both APK and log names and assert the selector result. Do not weaken the consumer's per-artifact file check.

### P1 external dependency, recorded in plan: Central consumer conflates Android and OHOS identities

SQL's approved identifiers are deliberately different (`prd.md:24`):

- Android: `com.azurekiln.qfli.sqlab` (`android/app/build.gradle.kts:94`).
- OHOS: `com.azurekiln.qfli.sql` (`ohos/AppScope/app.json5:3`).

The current central repository maps SQL to OHOS `bundleName` `com.azurekiln.qfli.sql` at `../qflistudio-release/apps.json:67`. Its `scripts/release.py:192-195` rejects an Android application ID unless it equals that same field. The required truthful SQL descriptor will therefore be rejected before artifact acquisition.

Record this as a central-owner dependency and send the exact source anchors to that owner. The central schema/validator needs distinct Android and OHOS identities or another explicit identity mapping. Do not change either SQL application identifier and do not edit the central repository from SQL. SQL's own package/descriptor validation can proceed independently, but a claim that the central consumer accepts SQL needs the central-owner fix and hosted acquisition evidence.

### Initial planning requirements review

| Requirement | Plan evidence and review result |
| --- | --- |
| Instruction/model/Pi setup | `implement.md:5`, `:52-54` records required instruction order, main model and all four Pi footers. Current AGENTS additions include the three-retry fallback and safe slash commands at `AGENTS.md:71`, `:73`. |
| Task remains planning until review | `prd.md:13-14` and `implement.md:8` retain the required transition gate. |
| Trellis metadata preservation | `prd.md:34-35` limits new metadata to verified portable version/hash data. Initial dirty paths and user `icon/` are recorded at `prd.md:26`, `:65`. `.template-hashes.json` still requires the planned durability decision before staging; research reports 61 matching entries. |
| UI wording | `design.md:38-40` changes only the caught status-read failure to a direct factual failure/retry message. It preserves parser, lifecycle and confidence qualifiers. This resolves the earlier research recommendation without changing unknown runtime state. |
| Android ABI decision | `prd.md:39-41` and `design.md:10-13` explicitly select arm64-v8a and x86_64. The upstream 64-bit guard remains intact and unsupported ARMv7 is documented. All other platform targets stay enabled. |
| Real OHOS APP | `design.md:25-29` requires the pinned Hvigor toolchain, `assembleApp`, one current non-empty APP, nested HAP inspection, identity/structure rejection, manifests and checksums. `prd.md:43` preserves empty signingConfigs and IDs. |
| Release schema and package paths | `prd.md:44-46`, `design.md:31-33` specify schema 1, main, workflow filename, actual APK/HAP/APP package paths. The original log-glob finding is resolved by the re-review dispositions above. |
| Literal PR triggers | `design.md:15-18` explicitly adds `pull_request` to native-build.yml while retaining app-run native invocation and provenance. This supersedes earlier workflow research that recommended only indirect PR coverage. Duplicate native PR builds are an acknowledged trade-off, not a hidden skipped validation path. |
| Green PR before code/workflow merge | `prd.md:47-48`, `design.md:65-68`, `implement.md:16-17` require green checks before merge. Documentation-only publication is separately authorized. |
| Final main CI | `prd.md:69-70`, `implement.md:25-26` require final exact main source/core/run evidence. Existing queued runs are correctly not described as success (`implement.md:63-64`). “Applicable workflows” should mean every workflow triggered for that final main SHA, without counting skipped jobs as successful jobs. |
| README paths/title/facts | `prd.md:49-56` and `design.md:42-48` cover the three paths, common QFLISQLab title, matching facts/sections, 40–100 lines, Chinese-smooth mode and developer-note preservation. `research/readme.md` records the verified current names/features and stale README claims. |
| Separate documentation commits | `prd.md:56`, `implement.md:18-20` require each README and development.md to have a separate commit/push. Workflow edits remain on a PR. |
| Preservation and recycle sequence | `design.md:70-73` gives detach -> worktree move -> branch removal. `prd.md:57-60` preserves outside-Temp worktrees. `prd.md:85-87` confines temporary files and prohibits file deletion. |
| Branch/PR closeout | `prd.md:74-75` permits only main/origin/main plus symbolic origin/HEAD and no open PR. Merge/archive evidence is required before deleting refs. |
| Cloud-only validation | `prd.md:76-77`, `design.md:65-66`, `implement.md:47-48` prohibit local product tools and downloads. Read-only gh/text/Git/task metadata remain allowed. |

### Initial clarifications, retained for implementation review

1. Explicitly disposition `README.en.md`. There must not be a stale fourth user README after the rewrite. The preservation approach in `research/readme.md` can move its unique developer content into `docs/development.md`, then replace the root README and move the Traditional Chinese file with `git mv`.
2. Keep dated Trellis command evidence literal. Fix working navigation links that reference old README paths, but do not rewrite historical commands as though the new paths existed when they ran.
3. Record the literal expected filenames/patterns and log exclusion in a hosted descriptor test. A passing workflow alone does not establish that central selection finds the intended package files.
4. HAP/APP checks should implement the already curated packaging research: reject unsafe/duplicate archive paths, mismatched bundle/module identity and unexpected signed output. The plan's general “archive structure” wording covers this research contract but must not become a filename-only check.
5. No additional user-owned product decision is introduced by the two release-contract bugs. The final planning summary must explicitly show the 64-bit-only Android rollout and excluded store-signing/device/ARMv7 work for the user's required implementation review.

## Context-manifest review boundary

The Trellis researcher role explicitly prohibits loading `implement.jsonl` and `check.jsonl`, so those two files were not read. The main/check role must verify that each contains real existing spec/research entries, with the corrected release-contract findings available to both implement and check agents. This report does not claim that the manifest gate passed.

After re-review, main reported `task.py validate` exit 0 with 8 real implement entries and 11 real check entries. Main plans to add this review to both, producing 9 and 12 entries. These are attributed main-session results, not checks executed by this researcher. Any final manifest update and remaining Trellis metadata durability check stay with main before dispatch/staging; they do not create a user-owned product decision.

## Related files and references

- Current SQL `prd.md`, `design.md`, `implement.md`: reviewed in full.
- Current master `../qflistudio-next/.trellis/tasks/12-02-product-rollout/prd.md`: sections 0, 1, 2 and 5 reviewed.
- Current global/project AGENTS instructions: reviewed.
- Existing `research/packaging.md`, `workflows.md`, `trellis-and-branches.md`, `ui-and-manifest.md`, `readme.md`: consulted; earlier recommendations are evidence, not authority over later explicit plan decisions.
- `.github/workflows/app-build.yml`: actual package/log names and artifact content.
- `.github/workflows/native-build.yml`: direct/reusable triggers and selected-producer handoff.
- `../qflistudio-release/scripts/release.py`, `../qflistudio-release/apps.json`: read-only central consumer compatibility checks.

## Caveats / Not Found

- No plan, source, workflow, sibling repository or Git state was edited. Only this report was written.
- No build, test, analyzer, dependency command, artifact download or CI dispatch ran.
- The central consumer was inspected from the current sibling source. Its owner must verify the exact published revision and eventual hosted fix.
- Re-review completed for the corrected selector design, recorded central identity dependency, README migration and deferred toolchain boundary. The main/check role's context-manifest gate remains outside this research role.
