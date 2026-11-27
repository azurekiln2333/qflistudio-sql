# MySQL sharing widget fixture repair

## Scope and ownership

- P2 owns `test/mysql_sharing_card_test.dart` and this note.
- Read only: `lib/mysql_sharing_card.dart` and `lib/mysql_sharing_controller.dart`.
- No local product execution, analyzer, import, test, dependency resolution,
  download or build was performed. Evidence is source text plus bounded hosted
  log text.
- Baseline published source: `d6362da46f551ccbda188564d42784f2b9203a51`.

## Symptom

Hosted run `45969357997`, job `140405767872` (Flutter analysis and tests,
hosted Linux) reported seven `pumpAndSettle timed out` assertion failures in
`test/mysql_sharing_card_test.dart` at test-file lines 69, 96, 123, 151, 165,
183 and 230. Dependency resolution and analysis passed.

Captured log digest, unchanged from the frozen P3 report:

`fec5162a2d4eb8cef36bed7dd8f93ab780cb8879e92c423a67c71a159a8a0159`

Exception blocks in that log name these test descriptions:

| File line | Test description |
| --- | --- |
| 69 | masks password and copies only after an explicit tap |
| 96 | stop removes credentials and start uses the native reply |
| 123 | pending status disables actions without inventing credentials |
| 151 | narrow layout supports double text scale |
| 165 | uncertain stop retains retry without exposing native errors |
| 183 | known port failure names the target without claiming it is live |
| 230 | unmount preserves the injected controller ownership |

Each block is the first `pumpAndSettle` call in its test. The failure therefore
precedes any tap, clipboard call or snackbar, so copy feedback cannot be the
cause.

The passing test `injected unsupported controller never calls native` differs in
one way: its controller never invokes the native channel.

## Root cause

`lib/mysql_sharing_controller.dart` stores the request queue head in a field
initializer:

```dart
Future<void> _tail = Future<void>.value();

Future<void> _request(String method) {
  ...
  return _tail = _tail.then((_) async { ... });
}
```

The field initializer runs in the constructor, which the fixture executed
inside `setUp`. `setUp` for `testWidgets` runs in the outer test zone, while the
test body runs inside `AutomatedTestWidgetsFlutterBinding.runTest`, which uses a
`FakeAsync` zone. Dart records the creating zone on every future:

- `D:\ProgramFiles\flutter_ohos\bin\cache\dart-sdk\lib\async\future_impl.dart:358`
  `_Future.immediate(FutureOr<T> result) : _zone = Zone._current {`
- same file `:803` `_zone.scheduleMicrotask(() { _completeWithValue(value); });`
  (value completion of `Future<void>.value()`)
- same file `:542` `_zone.scheduleMicrotask(() { _propagateToListeners(this, listener); });`
  (late listener on an already completed future)
- same file `:649` `_chainCoreFuture` → `target._zone.scheduleMicrotask(...)`
  (chaining a pending target onto a completed source)

Consequence in the fixture:

1. `setUp` creates the controller, so `_tail` and its completion microtask are
   owned by the outer test zone.
2. `initState` calls `refresh()`, which replaces `_tail` with
   `_tail.then(...)`. The `then` listener is enqueued through the outer zone,
   not the `FakeAsync` zone.
3. `pumpAndSettle` only advances the `FakeAsync` microtask queue. The outer
   completion is not observable, so the queued request body never runs.
4. `_busy` stays `true`, `MySqlSharingCard` keeps
   `if (busy) const LinearProgressIndicator()` mounted, and the indeterminate
   progress animation never settles.

The unsupported path returns before any future work
(`if (!supportedPlatform) { ... return Future<void>.value(); }`), which is why
the injected-unsupported test passed. The default-host test passed for the same
reason: `Platform.operatingSystem != 'ohos'` makes the platform unsupported, so
the request never queues.

Supporting framework documentation:

- `TestDefaultBinaryMessenger.setMockMethodCallHandler` runs mock handlers in
  `FakeAsync` microtasks.
- flutter/flutter issue 57600 records the outer-zone `setUp` versus
  `runTest`/`FakeAsync` split for `testWidgets`.

## Repair

`test/mysql_sharing_card_test.dart` only. The controller is now constructed
inside the running `testWidgets` zone through `startController()`, called as the
first statement of every test that needs a controller. `setUp` keeps the mock
channel handler and the `methods` list. `tearDown` disposes the controller only
when a test created one, so the unsupported/default-host tests cannot touch an
uninitialized late field.

Each `pumpAndSettle` timeout had the same cause, so every affected test creates
its controller inside its own zone. Pulling the construction into only the first
test would leave six identical failures.

## What did not change

- No assertion, matcher, `expect` count or expectation order changed.
- No `skip`, `markTestSkipped`, `timeout`, `pumpAndSettle` duration argument or
  `pump` replacement was added.
- No product path changed. `lib/mysql_sharing_card.dart`,
  `lib/mysql_sharing_controller.dart` and `lib/sql_native_channel.dart` keep
  their published bytes.
- No mock, middleware or global zone override was introduced.
- The shared core, dependency pins and workflows are untouched.

## Verification state

- Static: the fixture still fails closed. A controller that never completes its
  request leaves `LinearProgressIndicator` visible and `FilledButton.onPressed`
  null, so the `pending status` test keeps its busy assertions.
- Hosted: not yet run for this repair. The seven failures remain unverified
  until a GitHub Actions job executes the complete widget suite at the repair
  SHA. Do not record this repair as passing before that job.

## Follow-up observation, not changed here

The zone capture is a property of the controller's eager tail initializer.
Production uses one root zone, so behaviour there is unchanged. A later,
separately reviewed change could create the tail lazily inside `_request` to
remove the construction-site dependency. This repair does not include it,
because the fixture is the smallest change and D4 review owns product edits.

## Frozen delivery

Changed path: `test/mysql_sharing_card_test.dart` (fixture only).

New path: `.trellis/tasks/11-26-github-canonical-sync/research/widget-sharing-fix.md`
(this note).

The freeze notice carries one SHA-256 per path, measured after this note reached
its final bytes. This file stays unmodified after that measurement. Nothing is
committed or pushed.
