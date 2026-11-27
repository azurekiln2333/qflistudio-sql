# Current-source overflow diagnostic integration review

## Bounded static result

P4 independently reviewed P6's two frozen paths and reported **PASS**, with
no blocking finding. P1 read the complete external report and independently
matched the three SHA-256 values below before integration on 2026-11-27.
This is static evidence; no new hosted compilation or test result is claimed.

| Frozen input | Raw SHA-256 |
| --- | --- |
| `test/sql_shared_core_integration_test.dart` | `f3448897ebef0c13cd78a994600be7a4cac63fc67b6d368dedeca9ac372bd77f` |
| `research/overflow-diagnostic-delivery.md` | `85fbca8910e4f2e39fd37e61877c2975813ca15b7ef3465effdb34749e87f498` |
| External P4 review | `fcb4a55f03c01f02af963cfc7ece4e90b76a19cbc83f2cb498b9d85f3cb5036f` |

Research paths in this table are relative to this task. The external report is
`D:/MyNewProjects/_orchestra/status/qflistudio-sql.diagnostic-review.md`
(12,290 bytes). This portable summary preserves its result and limitations;
the original external report remains unchanged.

## Independently reviewed preservation

P4 reconstructed the complete original test from the frozen file by removing
only the diagnostic wrapper and exactly two indentation spaces from all 121
original callback-body lines. The reconstructed source, prefix and suffix
equal the immutable source at
`d42e14dfc225c9e4a26d5273782a607bfe73d458`.

The callback captures the active nonnull framework handler, dumps the original
`FlutterErrorDetails`, forwards that identical object exactly once in an inner
`finally`, and restores the captured handler in an outer `finally`. Every
original assertion, interaction, viewport, text scale, timeout and cleanup
statement remains. Production source, core/SDK pins, dependencies, input lock
and workflows are unchanged. The test's whitespace-insensitive change is
18 added lines with no removed original line.

P4's scoped Git whitespace check exited 0. P1's final staged whitespace and
clean-commit checks are recorded in the external migration progress log.
Neither check runs product code.

A separate read-only review of P1's `quality-guidelines.md`, `prd.md` and
`implement.md` diffs also reported bounded PASS. It confirmed the separation
of diagnostics from baseline reproduction, assertion preservation, unresolved
ownership and truthful acceptance gates. Its scoped whitespace check exited 0.

## Acceptance and next evidence

The prior SQL full suite at `d42e14d` reported 266 passed, 34 skipped and two
107px overflow failures. SQL and Web failed logs contain no relevant owner
widget file:line. Equal overflow widths and assertion locations do not prove
layout ownership. This change provides diagnostics and does not repair layout.
The emitted details may still lack creator information.

The approved core pin remains
`476a30acee21dc486ee2849dd8064a7be665e4d5`, with `migrationFinal=false`.
The declared Flutter input is `3.41.9+ohos-1.0.2`, framework
`62357a93d653bf844f730bb1f4b7cc9e2139d14e`; no new executed revision is claimed.
Previously inspected local SDK files do not establish hosted-SDK equivalence.

Publish the reviewed current-source commit through the ordinary exact-SHA
gate. After matching PASS, one Pi records the automatic hosted run, original
diagnostic details, suite result and actual source identity. Keep artifacts on
GitHub. A continuing failure is not a successful repair. Route a proven owner
to SQL or core without guessing, and preserve all assertions in any later fix.

The accepted source migration remains valid for core release under
`ci-decoupled.md` and `core-320px-overflow.md`. Baseline reproduction is stopped.
Target parity and acknowledgement must be renewed after a new publication.
Final `done.json` requires the applicable full-suite acceptance; a core-owned
repair additionally follows the coordinated final-core publication and pin bump.
ARMv7, signing, install/device acceptance and other recorded platform gaps
remain follow-ups under the SQL ruling.
