# Vendored xterm consumer repair — independent static review

## Verdict and boundary

**PASS — bounded static review only. No blocking finding in the supplied repair.**

Reviewer: Herdr `w62:p4`, 2026-11-27. Review began after P2's frozen delivery.
SQL baseline: `2bec36ea0c577ca02c6ce24acb99cd24b4815935`.
Only this review file is reviewer-owned. No peer file was edited.

Reviewed P2's four frozen paths: `pubspec.yaml`, `pubspec.lock`, the existing
`build()` package-root tuple in `tool/ci/app_build.py`, and
`research/vendor-xterm-fix.md` under this task. Also reviewed P1's narrow
`AGENTS.md` and `.trellis/spec/backend/cloud-execution.md` deltas and the
supplemental `research/cloud-followup.md` evidence. No broader audit was repeated.

This PASS permits integration of these exact bytes for a hosted retry. It does
not establish successful dependency resolution, compilation, SQL test execution,
packaging, installation, signing, final core migration, or device acceptance.

## Frozen byte identities

All four independently measured raw SHA-256 values match P2's handoff:

| Path | Raw SHA-256 |
| --- | --- |
| `pubspec.yaml` | `7cb269c7c98045723afc7d793ca12add69d7945c84605d5603a37903b4109ae6` |
| `pubspec.lock` | `55403a603e415f40e7d073f1766008260bf28e157097e9ab5c9e475f408af655` |
| `tool/ci/app_build.py` | `5ca8566b6b0e70c3aeaa4bfe010fb233fd011b607c6eef3ffe24628adda0ec29` |
| `research/vendor-xterm-fix.md` | `e3aaef69e63943c4fd69b8b37a67197419bdbb958cdc136d329920c1546ad902` |

P1 supplementary files at review:

| Path | Raw SHA-256 |
| --- | --- |
| `AGENTS.md` | `edea227077a17a461cce45b7e8fc1c3011a161b037b04ba802f87a1a8c293e0d` |
| `.trellis/spec/backend/cloud-execution.md` | `4221b7ca8003662192a92f1e7d0f0c9ed5475eb1382005f0598e98fcdc63e0d0` |
| `research/cloud-followup.md` | `be47bd5b357bd73cc7eb1bd63a8600c51378db71557ee3591e043545f2814316` |

## Static findings

1. **Consumer override and baseline version match.** SQL retains its editor
   override and adds `xterm` at `../qflistudio-core/vendor/xterm`. Immutable core
   `476a30acee21dc486ee2849dd8064a7be665e4d5` declares xterm `^4.0.0` and overrides
   it to `vendor/xterm`. That vendored manifest declares version `4.0.0`, Dart
   `>=3.0.0 <4.0.0`, and Flutter `>=3.19.0`. SQL's path lock records version
   `4.0.0`, `relative: true`, and `direct overridden`, matching its root override
   and the existing editor convention. Core's own lock uses `direct main` in its
   different consumer context; it is not copied blindly to SQL.
2. **The supplied lock additions have immutable evidence.** Independently read
   the three core metadata files through GitHub Contents API at that exact SHA.
   All blob IDs and raw hashes match P2's note. The complete `convert 3.1.2`,
   `equatable 2.1.0`, `quiver 3.2.2`, and `zmodem 0.0.6` records match the existing
   core lock after LF normalization, including dependency class, hosted URL and
   package checksums. These packages satisfy the vendored manifest's declared
   ranges. They are copied resolved-lock evidence, not a new solver result.
3. **Existing SQL lock content is preserved.** Read-only text comparison with
   the baseline found all 70 existing package records unchanged. Exactly five
   records were added: `convert`, `equatable`, `quiver`, `xterm`, and `zmodem`.
   The resulting lock has 75 package keys and no duplicate key. Its SDK section
   remains unchanged. The supplied source diff is exactly 43 insertions and
   1 deletion across the three source files.
4. **The guard remains narrow and fails closed.** The only helper delta adds
   xterm as the third member of the existing resolved-root tuple at `build()`.
   After hosted `pub get`, the unchanged loop rejects an absent package, a
   non-file URI, or a resolved path outside the expected canonical sibling.
   There is no new helper, refactor, suppression, cast, platform workaround or
   change to the existing core/editor checks. The build guard was not executed
   locally, and its behavior is not claimed as hosted test evidence.
5. **Pins and portable layout remain intact.** `tool/ci/app_inputs.lock.json`
   and both application/cloud workflows are unchanged from the SQL baseline
   (`git diff --exit-code`: exit 0). Core remains
   `476a30acee21dc486ee2849dd8064a7be665e4d5`, with `migrationFinal=false`.
   Flutter remains tag `3.41.9+ohos-1.0.2`, commit
   `62357a93d653bf844f730bb1f4b7cc9e2139d14e`, Dart prefix `3.11.5`.
   SQL's manifest SDK is still `^3.11.5`. Workflow checkout names and all three
   package paths agree on sibling `qflistudio-core`. The local sibling is absent;
   immutable API text supplied metadata, not a runnable local layout check.
   No core source or SDK input was modified by this repair or reviewer.
6. **The policy delta matches the fix.** AGENTS adds the terminal path and both
   consumer overrides. The cloud spec requires all three resolved roots and
   rejects substituting core casts or platform cases for correct dependency
   binding. All twelve portable parent-policy bullets are textually unchanged.
   AGENTS also gains a final newline; its Chinese instruction text is unchanged.
7. **Cloud evidence remains correctly bounded.** GitHub API independently
   confirms run `45958672684`, attempt 1, push head equal to the baseline, overall
   failure. Contracts job `140371038882` succeeded. Flutter job `140371148749`
   completed setup, resolution and analysis, then failed its complete suite.
   P3's compilation-log details and the target checkpoint comparison remain
   attributed evidence in `cloud-followup.md`; this reviewer did not retrieve
   their raw logs or re-audit the target. Historical success does not validate
   the current uncommitted repair.

## Immutable metadata anchors

| Core path at the pinned revision | Git blob SHA-1 | Raw SHA-256 |
| --- | --- | --- |
| `vendor/xterm/pubspec.yaml` | `945265efdf167753bac5e0d84c89e59211fb39e0` | `bfbff9492cd6c1d9ff42ab80020005d892f0b85342d79b718b09fbf87fc95ece` |
| `pubspec.yaml` | `66fbd3089c1c915659782d84cb5f3eb979b25cba` | `ae1436bf879c551c50b06f2770f815f3b8a3fd6ec780db5b214ff1063206ae3f` |
| `pubspec.lock` | `54d498ab61eeb9e801e3f6c4ec9142d44007467e` | `344c297c144d70dc649a6be589eb0a5e57fb040bbf79df7053f1e5796deb96df` |

## Checks and required handoff

- Scoped `git diff --check` over the three source files and two policy files:
  **exit 0**. LF-to-CRLF warnings are normalization notices, not product results.
- Read-only hash/record/policy comparisons: **exit 0**. No local product code,
  imports, tests, analysis, dependency resolution, installation, builds, SDKs or
  artifact downloads ran. API reads were metadata text only. No commit or push.
- P1 must commit and publish through the authorized gate, then obtain new hosted
  contracts and complete Flutter-suite evidence at the actual repair SHA.
  Packaging runs must exercise the resolved three-root guard. Record actual SDK
  and core execution identity where available; declared pins are not observation.
- P1 owns target refresh and checkpoint equality after publication. Final core
  migration, required Oracle ARMv7, non-Android intermediates, six-platform
  packaging, signing/installability and device acceptance remain open.
- Any subsequent source-byte change requires a bounded review handback. This
  report does not authorize edits outside the reviewed scope.
