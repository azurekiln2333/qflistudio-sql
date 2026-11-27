# SQL shared-core widget integration repair

## Delivery boundary

P6 owns this note and `test/sql_shared_core_integration_test.dart`.
P1 explicitly allocated `lib/sqlite_ffi.dart` on 2026-11-27 for lazy
execute/freeResult symbol lookup only. No other source path is part of this
delivery. Peers own the sharing repair, review, hosted evidence, task/spec
records and publication. Their working-tree changes were preserved.

Source baseline: `d6362da46f551ccbda188564d42784f2b9203a51`.
Pinned core read through `git show`:
`476a30acee21dc486ee2849dd8064a7be665e4d5`.
The older local directory is `D:/MyNewProjects/qfli_studio_core`; it contains
other owners' changes. Only the immutable pin was used for core API inspection.
No core file, core pin, SDK pin, workflow or dependency file was changed.

Both orchestra rulings were read in full:
`D:/MyNewProjects/_orchestra/decisions/core-last.md` and
`D:/MyNewProjects/_orchestra/decisions/qflistudio-sql.md`.
The final core bump and Oracle ARMv7 limitation remain follow-ups, not migration
blockers. Complete hosted widget success remains required.

## Actual hosted failures and attribution

The observed source was `d6362da46f551ccbda188564d42784f2b9203a51` in
cloud run `45969357997`, Flutter job `140405767872`.
The job log was read as text through
`gh api repos/azurekiln2333/qflistudio-sql/actions/jobs/140405767872/logs`.
No artifact or SDK was downloaded.

- Both `real SQL tutorials/examples filter and badges at 320px / 2x` cases
  failed the selected-state assertion at original line 83. The preceding tap
  warning located the SQL chip at `Offset(510.4, 191.0)`, outside the
  `Size(320.0, 1000.0)` root.
- `SQL EditorPage connects real unsaved syntax, waves, Problems and owner roots`
  timed out in `_until` at original line 414, called by line 269, which waits
  for `analysis.checked && !analysis.pending`.
- No `startup_test.dart` failure was identified. Its parallel progress labels
  were interleaved with these exceptions. Exception-final test descriptions,
  not the nearest progress label, establish attribution.
- The full historical job ended `+257 ~34 -10`. The other seven failures belong
  to the separately owned MySQL sharing tests. The 34 existing skips are not
  changed or presented as passes by this repair.

The EditorPage log contains no printed backend-unavailable reason. The editor
hypothesis below comes from source inspection, not a nonexistent log message.

## Observed chip cause and source-traced editor hypothesis

### Clipped chip is built but not tappable

At the pinned core, `_SingleLineChipRow` in `lib/pages/local_content_pages.dart`
uses a horizontal `SingleChildScrollView` around the choice-chip row. The
fixture finds a built SQL chip but taps it without scrolling the row. At 320px
and 2x text, the default all-languages chip places SQL outside the viewport.
Finding an element does not prove it receives the tap.

The fixture now calls `ensureVisible` on that exact SQL chip, settles the
scroll, and requires `sqlChip.hitTestable()` before the original tap. The
post-tap selected assertion remains. The viewport, scale, 126-entry counts,
every-title filtering loop, SQL badges, detail-route asset/code checks, reset
checks and exception checks remain unchanged.

### Missing default engine fixture is the source-traced editor hypothesis

`sqlProfile` registers the real `SqlCodeAnalyzer` with the default
`SqlitePrepareSyntaxEngine`. On hosted Linux it dispatches through `SqliteFfi`.
`_openLibrary` requires the packaged QFLI library unless a caller explicitly
supplies `libraryPath` or the existing environment override. The hosted Flutter
job resolves packages, analyzes, then runs the suite; it does not stage/build a
QFLI SQLite library or set `QFLI_SQLITE_LIBRARY`.

The pinned `EditorAnalysisController` sets `checked` only when the analyzer has
no unavailable reason. If the default library is absent, this predicate cannot
succeed regardless of a longer wait. This is the leading source-traced
hypothesis: the fixture assumes a packaged native runtime exists in the
source-only widget job. The observed timeout alone does not prove the library
was absent or exclude another unavailable reason. No default-library probe or
analyzer state dump exists in that historical exception block. The new hosted
preflight will establish the explicit host engine's actual availability,
version and diagnostic behavior; only the subsequent complete hosted suite can
show whether this repair resolves the observed EditorPage failure.

A second coupling prevented using the already-supported explicit library path:
`_Bindings` eagerly resolved `qfli_sql_execute` and `qfli_sql_result_free` even
for prepare-only validation. A real host SQLite library has the SQLite prepare
API but not these QFLI script-output extensions.

## Repair and assertion preservation

1. `_Bindings` keeps the selected `DynamicLibrary` and resolves only the two
   QFLI extension functions lazily. Both remain required, nonnullable lookups.
   The execute branch resolves both before native execution, so a missing free
   function cannot leave a newly allocated native result unfreed. There is no
   catch, dummy extension, optional extension or fallback.
2. `_openLibrary`, default selection, native SQLite validation, authorizer,
   prepare/finalize behavior, diagnostics decoding and engine version/range
   conversion are unchanged. The app still selects its bundled engine.
3. Only the EditorPage widget fixture creates a `SqlitePrepareSyntaxEngine`
   with an explicit real host path and injects a real `SqlCodeAnalyzer` through
   a fixture `StudioProfile`. Every field from the pinned profile contract is
   copied from `sqlProfile`; only `codeAnalyzer` differs. The explicit library
   names are `libsqlite3.so.0` on Linux, `/usr/lib/libsqlite3.dylib` on macOS and
   `sqlite3.dll` on Windows. The hosted target for this change is Linux.
4. Before mounting, the fixture runs the actual engine on the exact clean saved
   SQL. It requires availability (`ran`), a nonempty runtime version, two
   discovered and checked statements, zero schema gaps, no issues, no skips
   and no truncation. It also preflights the dirty CRLF/emoji SQL with the same
   actual engine, requiring success of the backend, two checks, the same
   version and the exact UTF-16 `FROM` error offset. Missing libraries or
   symbols fail these assertions; there is no mock, skip or parser substitute.
5. The editor must hold the exact fixture analyzer instance and the exact
   active profile analyzer. The separate shipped-profile test retains
   `sqlProfile.codeAnalyzer is SqlCodeAnalyzer` and additionally requires the
   default `SqlitePrepareSyntaxEngine` with a null explicit library path.
   This distinguishes production registration from fixture injection.
6. The original checked/backend-success predicates, empty-clean diagnostics,
   unsaved dirty state, saved bytes, SQL highlighting, exact error source,
   severity, UTF-16 offset/file path, wavy decorations, inherited colors,
   Problems navigation/selection/location, repair clearing, MySQL owner-root
   limitation, other-root diagnostics and return-to-first-root assertions all
   remain. No semantic assertion was removed or relaxed. Analyzer identity is
   now compared with the explicitly installed fixture instance, not the
   intentionally different shipped analyzer, and shipped registration has a
   separate assertion.
7. An added real-library regression requests `execute` on host-only SQLite and
   requires an `ArgumentError` naming `qfli_sql_execute`. Validation can use a
   real prepare engine, but an absent execution extension is still an error.
8. The prior profile is captured and an `addTearDown` restoration is registered
   before host-path selection, preflight or profile mutation. It therefore runs
   on setup, preflight, mount or assertion failure. The outer existing teardown
   still restores the pre-test profile. No static library override was added.
9. The existing ten-second `_until` deadline and pump cadence are unchanged.

## Static validation and limits

- `git diff --check -- test/sql_shared_core_integration_test.dart lib/sqlite_ffi.dart`
  exited **0**. Git reported the existing LF-to-CRLF checkout warning for the
  integration test; this is not product validation.
- Read back both edited source files and reviewed their complete scoped diff.
- No local Flutter/Dart/product command, test, analyzer, import, dependency
  resolution, native compilation, build, SDK/artifact download, commit or push
  was run. The preflight and new regressions are authored code, not a claim
  that a local or hosted execution has already passed.
- Required next evidence: independent P4 review of the frozen paths, then P1
  publication through the existing gate and complete hosted suite at the new
  immutable SQL SHA. A green historical run or a static diff does not validate
  the repair. Host SQLite behavior does not establish packaged SQLite 3.50,
  installed-device, signing or platform acceptance.

## Frozen source manifest

Hashes below are SHA-256 of actual working-tree bytes after the source edit.

| Path | Before | Frozen after |
| --- | --- | --- |
| `test/sql_shared_core_integration_test.dart` | `995f0deb751ee5c136f4174e133a7f9315f40957c7de222c55cefa314cee792b` | `a76a4a8ddecf9cc6e6f1e0eef47164a59781ec532dd633b166b45ad8aa4fcf5d` |
| `lib/sqlite_ffi.dart` | `bf0cfc8270a1964065df95688ce4e92530de2cd13a23f9e490a83940e14f5c8b` | `6d73b12734de26014799dd3f1a0e39a4d392fab5fe0c97ac6ece9e9c74dec426` |

The exact three-path delivery is this note plus the two source files above.
The note's own SHA-256 is supplied in the external P1/P4 freeze notice, avoiding
a self-referential content hash. Any later change invalidates that freeze and
requires a new manifest and review.

## Prevention handoff for P1

The source trace exposes an implicit fixture assumption across the UI/runtime
boundary; its role in the observed editor failure remains to be verified on
GitHub. Keep explicit real-runtime prerequisites in widget fixture setup.
Require controls to be visible and hit-testable before interaction without deleting state
assertions. Keep unavailable distinct from clean, and attribute concurrent test
failures from their exception blocks. P1 owns any spec/task updates; no extra
spec path is claimed by this delivery.
