# Quality Guidelines

> Code quality standards for frontend development.

---

## Overview

<!--
Document your project's quality standards here.

Questions to answer:
- What patterns are forbidden?
- What linting rules do you enforce?
- What are your testing requirements?
- What code review standards apply?
-->

(To be filled by the team)

---

## Forbidden Patterns

<!-- Patterns that should never be used and why -->

(To be filled by the team)

---

## Required Patterns

<!-- Patterns that must always be used -->

(To be filled by the team)

---

## Testing Requirements

Run product validation only in GitHub Actions. The complete suite must retain
all semantic assertions; skips and longer deadlines are not repairs for a
broken fixture. Record the exact SQL/core SHA and hosted run/job outcome.

### Visible interaction prerequisites

A built element may lie outside a scroll viewport. In the 320px / 2x SQL
catalog tests, reveal the exact `content-language-sql` finder with
`tester.ensureVisible`, pump the scroll, assert `finder.hitTestable()`, then
tap and retain the selected-state assertion. Keep the narrow viewport, every
catalog-title check, badges, detail-route and reset assertions. Do not invoke
the widget callback directly to avoid an actual hit test.

### Real diagnostic fixture boundary

`sql_shared_core_integration_test.dart` uses a real
`SqlitePrepareSyntaxEngine(libraryPath: explicitHostPath)` in a scoped
`SqlCodeAnalyzer` profile. Preflight valid and invalid SQL before mounting:
require a real version, checked statements and the exact UTF-16 error offset.
An unavailable backend must fail fixture setup; it is not a clean result.

Capture and restore `StudioProfile.current` before any setup step that can
fail. Assert the editor uses the exact injected analyzer, and separately
assert the shipped profile retains its default analyzer with a null explicit
library path. Do not add a global library override, mock syntax result, or
automatic production fallback. Keep unsaved/saved bytes, diagnostic ranges,
wavy styles, Problems navigation and owner-root behavior covered.

### Async controller construction

Construct `MySqlSharingController` inside the `testWidgets` callback before
mounting its card. Its initial `_tail = Future<void>.value()` captures the
creation zone. Creating it in outer `setUp` can leave requests waiting outside
the fake async queue that `pumpAndSettle` advances, while the busy indicator
keeps scheduling frames. Outer `setUp` may initialize plain lists and channel
handlers; per-test construction must own async state. Dispose only controllers
that the fixture actually created. Retain busy, pending-reply, clipboard,
credential-removal and unmount-ownership assertions and existing timeouts.

Wrong: increase the settle timeout or alter copy UI for a failure before the
first tap. Correct: repair the async fixture boundary and require the complete
hosted suite to verify the diagnosis.

### Concurrent output attribution

Expanded Flutter output interleaves progress from test files. Attribute a
failure using the exception's stack, final test description and `[E]` record.
The nearest progress line may belong to a passing test. Distinguish observed
errors from source-based hypotheses until a hosted retry confirms the repair.

---

## Code Review Checklist

<!-- What reviewers should check -->

(To be filled by the team)
