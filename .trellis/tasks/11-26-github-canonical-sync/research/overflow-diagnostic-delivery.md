# SQL overflow diagnostic delivery

## Authorization and frozen boundary

P1 authorized this implementation under the existing user-approved migration
continuation. Active task: `.trellis/tasks/11-26-github-canonical-sync`;
`task.json` remains `in_progress`. No task pointer or other task artifact was
changed.

This delivery owns exactly:

1. `test/sql_shared_core_integration_test.dart`
2. `.trellis/tasks/11-26-github-canonical-sync/research/overflow-diagnostic-delivery.md`

The approved preparation is
`D:/MyNewProjects/_orchestra/status/qflistudio-sql.diagnostic-plan.md`, SHA-256
`4c3ac906325ccb4e0e06ee3649d0fb0083ae3ad2cfd684b9c64753ba82fd969f`.
That external report was read and not edited during implementation.

P1's current instruction supersedes the preparation's optional branch route:
publication is one narrow new current-source **main** commit through the
ordinary gate, owned by P1. This delivery creates no branch, commit, push
request, dispatch, or hosted run. It is not an old-source reproduction.

The source checkout began clean at SQL
`d42e14dfc225c9e4a26d5273782a607bfe73d458`, tree
`f912ccc172fcc04d3eb8b9f88d80f0bc9a762153`. No peer work was reverted, staged,
cleaned, or overwritten. Review the two paths and their frozen hashes below;
a later edit invalidates this freeze and requires handback before proceeding.
The note's own raw hash is supplied separately after read-back to avoid a
self-referential digest. No further edits are planned after that handoff.

## Diagnostic change, not a layout repair

The existing loop at line 41 instantiates the same callback separately for:

- `real SQL tutorials filter and badges at 320px / 2x`
- `real SQL examples filter and badges at 320px / 2x`

Only that callback is wrapped. The one source-level handler installation runs
inside each of the two `testWidgets` callbacks, not in global setup or another
test. No helper, import, production code, dependency, workflow, SDK, or core
file was changed.

Current source locations:

| Lines | Behavior |
| --- | --- |
| 45-48 | Capture the active `FlutterError.onError`; fail if it is unexpectedly null |
| 49-58 | Install a synchronous test-only forwarding handler |
| 51-54 | Emit a case-labelled marker and dump the original details with `forceReport: true` |
| 55-57 | Inner `finally` calls `originalOnError(details)` exactly once |
| 59-180 | Outer `try` contains the original body, indented by exactly two spaces |
| 181-183 | Outer `finally` restores the captured handler on success or failure |

The same `details` parameter goes directly to the dump and to the captured
handler. There is no reconstructed envelope, exception-string filter, new
`takeException()` call, catch-and-ignore path, recursion through
`FlutterError.reportError`, or replacement of the test-exception reporter.
Even if formatting throws, the inner `finally` forwards the details. The outer
`finally` restores the binding's handler before a failed body escapes.

All original statements remain in order. The original null-exception assertions
at old lines 153 and 164 are now lines 168 and 179. The untouched EditorPage
assertion at old line 446 is now line 464. The original unexpected exception
therefore still makes the test fail. The host SQLite fixture, profile restoration,
analysis/Problems/waves/owner-root checks, imports, view resets, and helper
bodies remain unchanged. No skip, mock, tolerance, assertion, deadline, viewport,
text scale, backend choice, or existing cleanup behavior was changed.

This is additive diagnostic logging. `dumpErrorToConsole` can increment the
framework's diagnostic print counter and duplicate a later multiple-error dump.
It does not consume the pending test exception. A nonnull-handler check is an
added fixture invariant, not an assertion relaxation. The full dump can only
show creator/location information actually supplied by the framework. It does
not guarantee an owner file:line.

## Why this captures evidence missing from the existing log

The inspected framework binding's `takeException()` returns only
`_pendingExceptionDetails?.exception`, then clears `_pendingExceptionDetails`.
The RenderFlex overflow's exception contains the one-line message. The original
`FlutterErrorDetails` carries the context and lazy information collector with
debug-creator/render-object diagnostics. Logging those details at the error
callback preserves their diagnostic representation while the failing tree is
still available, before the existing assertion consumes the exception.

The frozen historical SQL log report concerns run `45983224874`, job
`140452249205`, at SQL `d42e14d`. Its two 107px overflow failures reach the
original line-153 assertion; its complete failed log has no relevant widget
file:line. That report is
`D:/MyNewProjects/_orchestra/status/qflistudio-sql.overflow-owner.md`, SHA-256
`f2ce9e5ad6835e793f1390aabd03a6f3d4c1938f15223e07f7cf0ae2fb796a70`.
No historical log was fetched again in this implementation.

**Exact Row/Flex ownership is still undetermined.** Neither equal overflow
widths across apps nor a test assertion stack proves a shared-core owner.
No layout repair or owner assignment is part of this delivery.

## Static source and assertion/body equivalence evidence

All checks below inspect Git/text/hash data only. They execute no Dart/Flutter
code, imports, analyzer, formatter, dependency operation, or product test.

### Immutable comparison input and raw bytes

A PowerShell/.NET inspection captured stdout bytes from:

```text
git show d42e14dfc225c9e4a26d5273782a607bfe73d458:test/sql_shared_core_integration_test.dart
```

`git show` exited **0**, with empty stderr. Those bytes matched the pre-edit
working file's raw SHA-256 exactly. The post-edit bytes came from
`System.IO.File.ReadAllBytes`; SHA-256 values below are hashes of actual bytes,
not Git-normalized content or displayed terminal text.

| Measurement | Before | Frozen after |
| --- | --- | --- |
| Raw byte length | 21548 | 22410 |
| LF count | 559 | 577 |
| CR count | 0 | 0 |
| Terminal LF | present | present |
| Raw SHA-256 | `a76a4a8ddecf9cc6e6f1e0eef47164a59781ec532dd633b166b45ad8aa4fcf5d` | `f3448897ebef0c13cd78a994600be7a4cac63fc67b6d368dedeca9ac372bd77f` |
| Git blob identity | `1061da5a981c652be9f5fb89acae492d9c2fd9d9` | `9f11425db46ead77f6fe049aa2eca0a25041df47` |

The after blob was obtained with `git hash-object --no-filters` without `-w`;
no Git object or index entry was written.

### Exact reconstruction, stronger than assertion counts

The text inspection selected the unique callback between
`      (tester) async {\n` and its closing `      },\n    );\n  }\n\n  test(`.
Both before and after had exactly one matching source callback. This callback
is instantiated twice by the existing loop.

The original body is old lines 45-165, comprising **121 LF-terminated lines**.
The wrapped body's corresponding current lines are 60-180, also **121 lines**.
The inspection removed exactly two leading spaces from each current body line;
it did not strip arbitrary whitespace, reflow text, parse Dart, or reorder
statements. It then compared the original/new prefix and suffix separately
and reconstructed the entire original source using the dedented body.

| Static comparison | Result |
| --- | --- |
| Original body equals current body after exactly two-space dedent | **True** |
| Whole prefix outside the callback body is byte/text-equivalent | **True** |
| Whole suffix outside the callback body is byte/text-equivalent | **True** |
| Reconstructed complete source equals immutable original source | **True** |

All equality checks used PowerShell case-sensitive string equality. The checked
sources are UTF-8 with LF and no CR; the reconstructed whole-source UTF-8 hash
also equals the immutable original raw-byte hash. This demonstrates preservation
of every assertion, string, comment, statement, order, helper, import, profile,
backend, and timing expression outside the new wrapper, not just matching
assertion totals.

| Compared text | SHA-256 of UTF-8 text with existing LF preserved |
| --- | --- |
| Original body | `f1ce6f43282335b75351b0d253cbbc56bb32657e24b5fea3a36a6bb9a07dc35f` |
| Current body after two-space dedent | `f1ce6f43282335b75351b0d253cbbc56bb32657e24b5fea3a36a6bb9a07dc35f` |
| Current indented body | `ab3e9ed6d8ff5d4d4a0538e7df6a260715c4d52bf5827a1fc83d2d017e135141` |
| Unchanged prefix | `e783858e06da48d802763cad9081acfab5aed1121a2af941ae199c2a02e8050e` |
| Unchanged suffix | `4b18fcabe169772b0bd2ebeae59579070af2c0470451b3bdaf5b1a688f872b80` |
| Reconstructed complete source | `a76a4a8ddecf9cc6e6f1e0eef47164a59781ec532dd633b166b45ad8aa4fcf5d` |

### Supplemental counts and Git checks

| Literal/regex occurrence | Before | After |
| --- | --- | --- |
| `expect(` | 78 | 78 |
| `expectLater(` | 1 | 1 |
| `tester.takeException()` | 3 | 3 |
| `testWidgets(` | 2 | 2 |
| `test(` | 2 | 2 |

Capture, installation, full dump, original-handler invocation, and restoration
each occur exactly **once** in the source wrapper. There is exactly one
`originalOnError(details);` call, in the inner `finally`.

- `git diff --check -- test/sql_shared_core_integration_test.dart` exited **0**.
  Git printed the existing LF-to-CRLF checkout warning. The current raw file
  remains LF-only; no format command was used.
- `git diff --ignore-space-change` shows **18 additions, 0 deletions**, solely
  the approved handler and outer restoration wrapper.
- The ordinary diff is 125 additions / 107 deletions because the original body
  is indented; the reconstruction check above excludes hidden semantic changes.
- Read back the edited callback and reviewed the whitespace-insensitive diff.
- Before creating this note, the only changed tracked path was the owned test.
  Final scope/hash confirmation is supplied with the freeze handoff. Peers may
  add disjoint work; this delivery does not claim ownership of their paths.

These checks are static source evidence only. No compile, lint, type-check,
execution, or hosted success is claimed.

## SQL/core/SDK provenance and limitations

The lock remains unchanged, SHA-256
`cf9d3908ab7e64b31ed8b0dbc9b9087b7e23a5f3d4c83f8460ea2cf7bd8f8a84`:

- Core: `476a30acee21dc486ee2849dd8064a7be665e4d5`, `migrationFinal=false`.
- Flutter tag: `3.41.9+ohos-1.0.2`.
- Flutter framework commit: `62357a93d653bf844f730bb1f4b7cc9e2139d14e`.

The unchanged `cloud-validation.yml` raw SHA-256 is
`943dd73b313d00922101b4dcaf575a8f2e29e230ed27b9157e5c2549d48ed4ee`.
No core checkout or SDK was edited. Shared core must resolve through sibling
`../qflistudio-core` in the hosted checkout; the old local core directory is
not a substitute and was not modified.

The preparation inspected existing framework bytes under
`D:/ProgramFiles/flutter_ohos`. Its Git HEAD is
`12587c79e88aacf3172a84e536f226457d037594`, tag `3.27.5-ohos-1.0.1`, with
pre-existing dirty framework files. The locked framework commit is absent from
that checkout's Git objects. Its cached version metadata is mixed and does
not prove a hosted revision match. No fetch, SDK/dependency installation,
reset, or download was attempted. Therefore local framework line references
support the planned API/control-flow trace, not immutable hosted-SDK equivalence.

The four mechanism-source hashes were rechecked during implementation and
still match the preparation:

| Existing local framework path relative to `D:/ProgramFiles/flutter_ohos` | Raw SHA-256 |
| --- | --- |
| `packages/flutter_test/lib/src/binding.dart` | `193c9eff7b4d5a0715c48c130863b7308ec7bae464c859422577c348d985b612` |
| `packages/flutter_test/lib/src/widget_tester.dart` | `c3c042bae5b1b46693698f61f876c85de841d991258cea919e1c1cff8bd50cd4` |
| `packages/flutter/lib/src/foundation/assertions.dart` | `67ab1a25a35f766842e310a673125e5f54bbf619763f4b523c1db0d7f7aa9f42` |
| `packages/flutter/lib/src/rendering/debug_overflow_indicator.dart` | `b412b60b8d1ec9e5dbc3b49636c9270209a73fdefc6264f6c5452626b128104a` |

Compatibility and the actual emitted diagnostic still require hosted analysis
and full-suite evidence at P1's new immutable SQL revision. No guarantee is
made that widget-creation tracking will supply a precise Row/Flex location.

## P1 review and hosted handoff

1. Independently review the frozen test hash, wrapper, and reconstruction
   evidence. Keep this delivery unmodified unless explicitly handed back.
2. P1 owns the narrow current-source main commit and ordinary publication gate.
   No branch or workflow change is proposed. No old-source reproduction,
   historical-run rerun, or duplicate diagnostic dispatch is needed.
3. Use the unchanged automatic cloud validation at that new SQL SHA. Keep
   complete analysis and `flutter test --no-pub --reporter expanded`. Record
   actual SQL/core/SDK revisions, run ID/attempt, job ID/conclusion, suite
   counts, and log text digest. Read logs as text; download no artifacts.
4. Expected evidence is a case-labelled original-details dump plus the retained
   assertion result. A continuing overflow failure is diagnostic evidence,
   not a pass. If a relevant-widget line is absent, preserve that limitation
   and leave ownership undetermined. Only exact hosted evidence can allocate
   a later app/core layout repair.
5. A later owner fix must retain every assertion. Core changes and a final
   coordinated core pin bump remain separate owner work. Packaging, signing,
   installation, and device acceptance are not established by this diagnostic.

P1 also owns any later spec/task/status updates outside this exact delivery.
The prevention contract worth preserving is to observe original details before
`takeException()` consumes the envelope, always forward to the binding, restore
in `finally`, and never confuse an assertion location with a layout owner.

## Execution restrictions respected

No Flutter/Dart/product tool or import, local test/analyzer/build, formatter,
dependency operation, download, new branch, staging, commit, push/gate request,
workflow dispatch, hosted rerun, sub-agent dispatch, baseline reproduction,
core change, or SDK change occurred. Only the two owned delivery paths were
written. Local PowerShell text/hash inspection and read-only Git metadata/diffs
provide the reported static evidence, not product validation.
