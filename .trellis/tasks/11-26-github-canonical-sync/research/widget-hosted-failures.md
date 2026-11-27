# Hosted widget failures — corrected attribution

## Evidence

- Workflow run: `45969357997`
- Job: `140405767872` — Flutter analysis and tests (hosted Linux)
- Job endpoint: `GET /repos/azurekiln2333/qflistudio-sql/actions/jobs/140405767872`
- Log endpoint: `GET /repos/azurekiln2333/qflistudio-sql/actions/jobs/140405767872/logs`
- Run URL: <https://github.com/azurekiln2333/qflistudio-sql/actions/runs/45969357997/job/140405767872>
- Job conclusion: failure. Dependency resolution and analysis passed; the complete widget suite failed.
- Final progress: `+257 ~34 -10` (`257 passed, 34 skipped, 10 failed`). The log then reports `Some tests failed.`
- No artifacts were downloaded or inspected.

## Corrected failure attribution

1. `test/mysql_sharing_card_test.dart`: seven `pumpAndSettle timed out` failures at lines 69, 96, 123, 151, 165, 183 and 230. The final test descriptions in the exception blocks identify the respective cases. This is a repeated settle timeout, not seven unrelated exception types.
2. `test/sql_shared_core_integration_test.dart`: two filter tests fail at line 83 after a tap warning at line 81. The chip center is logged at `Offset(510.4, 191.0)`, outside the `Size(320.0, 1000.0)` root. The affected cases are `real SQL tutorials filter and badges at 320px / 2x` and `real SQL examples filter and badges at 320px / 2x`. Each exception says `Expected: true` / `Actual: <false>` at line 83.
3. `test/sql_shared_core_integration_test.dart`: one `TimeoutException` in `SQL EditorPage connects real unsaved syntax, waves, Problems and owner roots`. The stack points to `_until` at line 414, called at line 269. The exception message is `SQL/core operation did not complete`.

## P6 diagnostic requested

Exception-adjacent excerpt from the EditorPage failure:

```text
00:36 +215 ~34 -8: .../test/sql_shared_core_integration_test.dart: SQL EditorPage connects real unsaved syntax, waves, Problems and owner roots
00:36 +216 ~34 -8: .../test/sql_shared_core_integration_test.dart: SQL EditorPage connects real unsaved syntax, waves, Problems and owner roots
══╡ EXCEPTION CAUGHT BY FLUTTER TEST FRAMEWORK ╞════════════════════════════════════════════════════
The following TimeoutException was thrown running a test:
SQL/core operation did not complete
When the exception was thrown, this was the stack:
#0 _until (.../test/sql_shared_core_integration_test.dart:414:7)
#1 main.<anonymous closure> (.../test/sql_shared_core_integration_test.dart:269:7)
...
The test description was:
SQL EditorPage connects real unsaved syntax, waves, Problems and owner roots
```

No backend-unavailable diagnostic appears adjacent to this exception. A case-insensitive scan of the job log found no backend-unavailable message. The available log evidence identifies only the timed-out checked wait; it does not establish why its predicate stayed false. Do not infer a backend cause from this excerpt.

## Startup attribution correction

`startup_test.dart` OHOS labels and `Startup progress unavailable: STARTUP_UNAVAILABLE` messages are interleaved progress from separate tests. They are not exception descriptions or failed test blocks. None of the ten exception blocks attributes a failure to `startup_test.dart`.

## Copy-ready owner notes

- **P2 — MySQL sharing:** seven failures are `pumpAndSettle` timeouts in `mysql_sharing_card_test.dart` at lines 69, 96, 123, 151, 165, 183 and 230. Inspect the shared settling/animation behavior; do not treat the seven progress labels as independent causes.
- **P6 — SQL/core integration:** two 320px filter cases miss the off-screen language chip (`Offset(510.4, 191.0)` in a 320px-wide root) and fail their line-83 expectation. The EditorPage case separately times out in `_until` at line 414, called from line 269; the hosted excerpt contains no backend-unavailable diagnosis.
- **P4 — attribution review:** the exception blocks identify exactly ten failures: seven MySQL sharing settle timeouts, two filter expectation failures following an off-screen tap, and one EditorPage checked-wait timeout. OHOS startup progress was interleaved, not a startup failure.

## Frozen log digest

SHA-256 of the bounded job-log text returned by the logs endpoint, UTF-8 encoded after joining its 1,414 output lines with LF and without adding a terminal newline:

`fec5162a2d4eb8cef36bed7dd8f93ab780cb8879e92c423a67c71a159a8a0159`

The digest identifies the captured text representation; it is not a digest of a downloaded artifact.
