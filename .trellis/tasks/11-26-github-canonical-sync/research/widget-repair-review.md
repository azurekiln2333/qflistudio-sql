# Independent widget repair review

## Scope and baseline

- Baseline: published source `d6362da46f551ccbda188564d42784f2b9203a51`.
- Review ownership: this report only. P2/P6 own their allocated implementation and repair notes; P1 owns additional path allocation.
- No local product execution, analyzer, import, test, dependency resolution, build or download was performed.
- Platform metadata is recorded separately in `research/migration-platform-status.md`. This review does not reopen that audit.

## Delivery status

**P6 delivery frozen and independently reviewed; P2 delivery remains pending.**

P6's exact three-path manifest and freeze notice have been independently checked below. P1 allocated `lib/sqlite_ffi.dart` to P6 for lazy `execute`/`freeResult` bindings only. P6 used an explicit fixture `PROFILE` with the real `SqlitePrepareSyntaxEngine` and `SqlCodeAnalyzer`; no global testing override was added. Production bundled-library selection remains unchanged.

P2's MySQL sharing repair still requires its exact path/hash manifest and freeze notice. The combined widget repair review remains open until that delivery receives the same bounded static review.


## Preliminary review of P6's reported diagnosis

P6 reports that the SQL chip is inside the pinned core's horizontal `SingleChildScrollView`, and that the fixture's original tap did not reveal it first. Its repair note also proposes an explicit host-library fixture for the EditorPage test. The bounded hosted log records only a `TimeoutException` at the checked wait and no adjacent backend-unavailable diagnostic. The timeout's root cause therefore remains unconfirmed; missing native staging is not established as the cause.


## Fixture PROFILE and FFI boundary

Bounded review confirmed these conditions in the frozen delivery:


- Keep the production default bundled-only. Do not add automatic host fallback or a global testing override.
- Preflight the actual fixture library before the integration assertions. Missing library or required symbols must fail clearly, not skip or produce an unchecked/false-positive result.
- Bind `execute` and `freeResult` lazily from the explicitly selected library. Keep the library alive while bound functions or operations use it. Preserve ABI signatures and error propagation.
- Verify the fixture injects the exact intended `SqlCodeAnalyzer` identity and uses `SqlitePrepareSyntaxEngine`; verify shipped profile registration remains separate and intact.
- Ensure fixture profile/configuration stays scoped to the injected fixture path and cannot leak into later tests or product defaults. If setup mutates any shared state, restore it on every exit path, including failures.
- Preserve all semantic assertions. Use a real SQLite library; do not substitute mocks or skips.
- Keep `lib/sqlite_ffi.dart` limited to P1's explicitly allocated lazy binding scope. Any additional product path requires coordinator allocation.

The following fixture conditions were checked against the frozen P6 delivery and passed bounded static review.

## P6 frozen delivery review

Independently read the complete scoped diff and the frozen delivery note. Recomputed SHA-256 from current working-tree bytes; all three hashes match P6's freeze notice:

| Path | SHA-256 | Review |
| --- | --- | --- |
| `test/sql_shared_core_integration_test.dart` | `a76a4a8ddecf9cc6e6f1e0eef47164a59781ec532dd633b166b45ad8aa4fcf5d` | Matched; static review passed |
| `lib/sqlite_ffi.dart` | `6d73b12734de26014799dd3f1a0e39a4d392fab5fe0c97ac6ece9e9c74dec426` | Matched; static review passed |
| `research/widget-integration-fix.md` | `6ca4ce832b15d5ae53826803ab003dc945158ee5a37d3bb208baf9f1b9f39be5` | Matched; read in full |

Static findings:

- The exact SQL-chip Finder is revealed, settled, and required to be hit-testable before the existing tap and selected-state assertion. The 320px/2x setup, catalog coverage, filtering, badge, detail, reset, and exception checks remain.
- The shipped profile retains a separate assertion for `SqlCodeAnalyzer`, default `SqlitePrepareSyntaxEngine`, and null explicit library path. The fixture creates the real SQLite engine with the explicit Linux host library path, runs clean and malformed inputs before mounting, and requires availability, version, checked statement counts, zero schema gaps, no skips/truncation, and the exact `FROM` offset.
- The fixture profile copies every field from the pinned profile contract and changes only the analyzer. The analyzer is checked against both the active profile and the exact fixture instance. Teardown is registered before preflight and profile mutation, restoring the prior profile after failure as well as success.
- The original editor checked/backend assertions and semantic checks for diagnostics, unsaved content, UTF-16 ranges, highlighting, Problems navigation, and owner-root behavior remain. The analyzer identity assertion now targets the explicitly injected fixture analyzer, and a paired assertion checks the active profile points to that exact instance. A separate shipped-profile test preserves default registration.
- `execute` and `freeResult` are strict lazy lookups. Both resolve before native execution, preventing native allocation when either extension is missing. The new real-host-library negative test requires the missing `qfli_sql_execute` extension to raise an `ArgumentError`; no fallback or mock was added. Production library selection and `executeScript` behavior are unchanged.
- No assertion was weakened or skipped. No deadline was raised. No shared-core, dependency, workflow, or unrelated product path changed in this delivery.

**P6 static verdict: PASS for the frozen three-path scope; no concrete defect found.** The observed editor timeout's cause remains unconfirmed. The default-library explanation is a source-traced hypothesis, not a hosted-log fact. `git diff --check` for the two source files exited 0; Git emitted an LF-to-CRLF checkout warning. No local product command or test was run. No hosted run for this repair SHA has been supplied, so execution validation remains unverified.

## P2 frozen delivery review

Independently read the complete fixture diff and repair note. Recomputed SHA-256 from current working-tree bytes:

| Path | SHA-256 | Review |
| --- | --- | --- |
| `test/mysql_sharing_card_test.dart` | `c8d1639765a7a8ef45131691a0a5a6bf44e7f2daf9447225430f4f521ef6c49a` | Matched; static review passed |
| `research/widget-sharing-fix.md` | `1b4709a7b11bc256b22932d739928b4b69cb153b49535678fafd1aea9c87862c` | Matched; read in full |

Static findings:

- All nine widget cases that use an injected controller call `startController()` as the first test-body statement, including the unsupported-platform case. The separate default-unsupported card case does not construct an injected controller.
- Construction moved from outer `setUp` into each relevant `testWidgets` zone. Disposal runs only when construction occurred. Mock channel setup and teardown remain.
- The complete diff changes fixture setup/teardown only. Existing expectations, matchers, expectation order, pump calls, and durations are unchanged. No `skip`, `markTestSkipped`, mock behavior change, product UI/controller change, or animation change was introduced.
- `lib/mysql_sharing_card.dart` and `lib/mysql_sharing_controller.dart` have no diff from the baseline. Scoped `git diff --check -- test/mysql_sharing_card_test.dart` exited 0; Git emitted an LF-to-CRLF checkout warning.

**Evidence correction:** the frozen P2 note describes eight controller-using widget cases, while the actual fixture has nine `startController()` call sites across nine cases. The note also says the vendor Flutter SDK source was not inspected, but the recorded P2 session output includes inspection of Dart `future_impl.dart` lines 358, 542, 649 and 803. This review records the observed nine cases and the SDK-source inspection as the evidence boundary. These documentation inconsistencies do not change the fixture diff or its assertion-preservation verdict.

**P2 static verdict: PASS for the frozen two-path scope; no concrete fixture defect found.** The reported async-zone explanation is supported by the controller's eager `Future.value()` tail initializer, the fixture construction boundary, and the documented/source excerpts. It remains a source-based diagnosis pending a complete hosted rerun; no local product execution was performed.

## Coordinator document review

Read the scoped P1 updates to:

- `.trellis/spec/frontend/quality-guidelines.md`: visible/hit-testable interaction prerequisites, real scoped fixture engine, profile restoration and failure attribution.
- `.trellis/spec/backend/sql-diagnostics.md`: explicit library path, lazy strict execute/freeResult symbols, unchanged production selection and fixture limits.
- `.trellis/spec/backend/cloud-execution.md`, plus this task's `prd.md`, `design.md` and `implement.md`: migration pin and core-last/SQL follow-up boundaries.

The language and acceptance statements match the frozen P6 implementation and do not claim hosted execution. Scoped `git diff --check` across these documents exited 0; Git printed only LF-to-CRLF checkout warnings. The related `.trellis/tasks/11-27-post-migration-platform-followups/` remains `planning` with planning-only scope; it does not expand this repair review or change SQL product scope. No new concrete defect found in these coordinator updates.

## P2 delivery status

P2's MySQL-sharing changes are still active and have no frozen repair note/hash manifest. The combined widget repair static verdict remains pending until P2 freezes and receives the same independent scoped-diff review.

The scoped frontend quality update also documents constructing the MySQL sharing controller inside each `testWidgets` callback, guarding disposal, preserving existing async-state assertions, and rejecting longer settle timeouts or unrelated UI changes. This matches the frozen P2 fixture repair. The core-last migration pin and planning-only follow-up boundaries remain separate from widget validation.

## Combined static verdict

**P2 static review: PASS. P6 static review: PASS. No concrete defect found in either frozen fixture repair.** All five implementation/note hashes match their owner freezes, and semantic assertions remain intact. The only bounded evidence corrections are recorded in the P2 section above. Coordinator documents and the planning-only follow-up task were reviewed without reopening the platform audit.

## Hosted validation

No hosted run for the combined frozen repair SHA has been supplied in this review. The complete hosted widget suite and required assertions therefore remain unverified. Record the exact repair source SHA and hosted run/job outcome after publication; do not report an unexecuted gate as passing.

## Current verdict

**Combined static review: PASS. Hosted validation: unexecuted at the frozen repair SHA.** P2 and P6 each pass bounded independent review. This does not establish a passing test suite, migration publication, or hosted gate result.

