# Hosted platform checkpoint and remaining repairs

## Source and workflow identity

- PR head: `fc7d3b72ecb0b76542be6c729e55a4a844036e93`.
- Main/base: `51669f2627a718353c1accb014281cc92c49dfeb`.
- Built PR merge: `ce74e7d4dc4411bdf0e347af9a8e116b1b00f74e`.
- Core: `8e031313ffc8d531c5a6b4d131f721f35da04c86`.
- Cloud `47052739572` succeeded, including all selected helper and Flutter jobs.
- Native `47052739587` succeeded with all six jobs, including handoff.
- App `47052739569`, attempt 1: all same-run producers, handoff
  `144118781630` and resolver `144120052043` succeeded.

## Verified package receipts

The following receipts were emitted after checksum verification in app job
logs. All bind the built PR merge, core and app run/attempt above. These are
package results, not installation, device or formal signing acceptance.

| Platform/job | Package | Size | SHA-256 |
| --- | --- | --- | --- |
| Linux / 144120521911 | packages/QFLISQLab-1.0.0-linux-x64.deb | 98112826 | 824533cc3d3801d7d9376e22cbe02fd9269554cc1be65226ed782eddf3b3ceb9 |
| Windows / 144120521754 | packages/QFLISQLab-1.0.0-windows-x64-setup.exe | 73573459 | 46e8d4845c228fd10d0868612c6e93e457f215498fce96821bd6606fa58266e0 |
| Android x86_64 / 144120521729 | packages/QFLISQLab-1.0.0-android-x86_64.apk | 46663465 | edaf5d65996a6498a38e7fcbc8e38df17df3e23825704c1684a780dd8d0ab95d |
| Android arm64 / 144120521783 | packages/QFLISQLab-1.0.0-android-arm64-v8a.apk | 46132915 | 7d3508d6c014fac91571f99944ac1c018b8efd155ed4874600a49f56ad78cb40 |

The artifact API separately reports APK artifact IDs `15701371821` and
`15701881869`, Linux `15700762092` and Windows `15700342317`. Artifact archive
digests are distinct from the per-package hashes above.

## Concrete failures

- OHOS job `144120521743` built HAP/APP but failed inspection at
  2026-12-03T08:45:01Z: `libs/x86_64/libqfli_git.so` contains EM_X86_64 (62),
  while the selected package requires EM_AARCH64 (183). Pinned Git dependency
  `697291a27818612ae9dc53d83d4f99fa5887908e` tracks both ABI libraries.
  Entry compilation ABI filters did not filter prebuilt HAR libraries.
- macOS x64 job `144120521747` failed its build source guard at
  2026-12-03T08:56:54Z after CocoaPods changed the protected project. The full
  portable diff and public lock are available in the diagnostic log.
- Targeted iOS run `47052929755`, attempt 1, built the exact PR head rather
  than its merge source. Job `144091470316` built Runner.xcarchive (191.2 MB)
  and passed the build source guard. Inspection failed at 07:54:25Z because
  nm did not report the SQLite bridge export. It did not reach the later
  inspection source check. There is no accepted iOS package artifact.

## Root causes and prevention

These are cross-layer and implicit-assumption failures: native compilation
filters do not define HAR packaging, stripped nlist is not the dyld lookup
table, and generated CocoaPods integration was absent from reviewed source.
The earlier iOS wiring repair fixed the source guard and exposed the separate
export inspection failure; it did not prove callable exports.

Retain fail-closed ELF and source checks. Add consumer packaging exclusions,
require the retained Git library, inspect exact Runner dyld exports, retain
every mandatory Dart linker root, and commit reviewed portable macOS wiring.
Hosted source contracts and the Darwin symbol-format smoke shorten feedback;
new exact-head real package results remain the acceptance gate.

## Documentation and preservation

Three user READMEs and developer notes are published on main `51669f2`.
The merged docs branch was removed after ancestry verification. Both README
worktrees were detached and moved intact under Temp/ARecyclerBin. The primary
feature branch, user `icon/`, prior detached CLAUDE worktree and all receipts
remain preserved. PR #1 is open; rollout and cross-app delivery are unfinished.

## Reviewed Apple integration and smoke follow-up

macOS integration commit `cc9c698221b297ccd0b548fa6fb0469bc3fc86f1`
contains the independently reviewed PBX and portable Podfile.lock. The full
240-line PBX diff equals the logged diff from job `144120521747` line for
line. PBX blob is `9985aba363881dd4a7bf2a2931fe3d07bcd683ef`; lock blob is
`1f5383eb8490281d9374b0595c1590d3d489b352`. This source review preserves IDs,
Oracle/Flutter build phases and deployment/signing settings. A new hosted
build must still prove source stability and successful DMG inspection.

Cloud run `47094071110` at `32020842f075a61e012207dff2bbc9d19664aec5`
passed Linux contracts (137 tests, one Darwin-only skip), 22 bundle tests,
Windows helpers and Flutter validation. macOS job `144210286042` ran 77
tests with one failure: the new stripped-Mach-O smoke required strsize zero.
Its actual LC_SYMTAB had nsyms 0, symoff/stroff 16872 and strsize 8. The
production dyld inspector was not reached by that failed smoke.

The reviewed correction retains zero nlist symbols and validates decimal
table fields, image bounds and NUL padding before the unchanged production
dyld call. P2 and P5 traced Apple's cctools strip.c blob
`268ac8a7f6a14b9b00d55ac75d28c666cc0ab94e` at revision
`e0d56624eca2a76c2ace4c21850df9e666de4ca5`: the 64-bit empty string table
retains alignment padding; zero-size truncation applies only to 32-bit.
P5 and the independent Codex check found no source blocker. The next hosted
smoke and real iOS/OHOS/macOS package results remain required.

## ea1ebb4 hosted results and remaining mobile failures

The exact PR head is `ea1ebb4ede1d994f06a7c8f26b8f2298d63ef603`.
The built PR merge is `0c065822a5d26211ce7a1c7949c469d87c2fa292`, with
ordered parents `[51669f2627a718353c1accb014281cc92c49dfeb,
ea1ebb4ede1d994f06a7c8f26b8f2298d63ef603]`. Core remains
`8e031313ffc8d531c5a6b4d131f721f35da04c86`.

- Cloud `47124634877` succeeded. macOS helper `144317537790` ran 77 tests
  successfully, including the real stripped-nlist smoke. The production dyld
  parser saw all 20 fixture exports with nsyms 0 and strsize 8. This validates
  the fixture and parser, not the application's linked exports.
- Direct native `47124636015` succeeded on attempt 2. Attempt 1 x64 job
  `144317531579` failed downloading the pinned MySQL source with curl 56 at
  2026-12-03T14:16:40Z. The failed-job rerun preserved source and hash checks.
- Full PR app `47124634868`, attempt 1, failed only iOS and OHOS. All native
  producers, handoff `144355702294`, resolver `144358322852`, both Android,
  both macOS, Windows and Linux package jobs succeeded.
- OHOS `144360613517` failed at 2026-12-03T15:33:26Z: the APP entry HAP bytes
  differ from the standalone unsigned HAP. No accepted HAP/APP receipt exists.
  The prior foreign-ABI failure did not recur. The diagnostic patch preserves
  exact equality, ZIP validation and finalization rejection. Its hosted member
  report is still required before deciding the packaging repair.
- Targeted dispatch `47130098425` built ea1ebb4 itself, separately from the PR
  merge. iOS job `144410141071` built Runner and passed arm64 lipo, but its
  actual dyld export trie contained only `__mh_execute_header`. At
  2026-12-03T16:37:00Z the gate rejected missing `_qfli_sql_execute`. The same
  job's 20-export fixture smoke passed. Actual application linking remains
  the blocker; the successful fixture does not prove application exports.

Both macOS package jobs preserved the tracked project and passed packaging:

| Job | Package | Bytes | SHA-256 |
| --- | --- | --- | --- |
| 144360613575 | packages/QFLISQLab-1.0.0-macos-x64.dmg | 86489947 | 274a64d2389aa7f3c99672ce9e77a63a10c9eb9e0d4c0eec2aaadea4a80b3ecf |
| 144360613430 | packages/QFLISQLab-1.0.0-macos-arm64.dmg | 82306245 | db0958e739512184c2768e0bf275c38dbd0773981dec3c0459e8b2a5b3802ad0 |

The x64 artifact ID is `15747545147`. Arm64 artifact `15748447645` has
82,547,914 archive bytes, digest
`sha256:92dd7d5123f3e80e56e2f3b121a1c957d1954225aef8d08612725d5d8487ee54`
and expiry `2026-12-17T16:17:12Z`. Archive and DMG digests are distinct.
These receipts bind the PR merge/core/run/attempt above. They establish
packaging, not installation, device execution or central release signing.

## iOS stripping repair and stronger hosted regression

The source review identified a missing Runner strip policy. Flutter's official
legacy FFI-plugin guide directs the iOS Runner target to change Strip Style
from All Symbols to Non-Global Symbols. Apple's cctools `misc/strip.c` at
`e0d56624eca2a76c2ace4c21850df9e666de4ca5`, blob
`268ac8a7f6a14b9b00d55ac75d28c666cc0ab94e`, calls `prune_trie` for default
executable stripping. Its condition excludes `strip_all_nlists` (`-N`) and
`xflag` (`-x`). Thus the existing successful `-N` smoke did not model the
application's default strip mode.

The repair sets non-global stripping on Runner's three configurations. A new
hosted-only iPhoneOS static fixture checks exports before stripping, requires
default stripping to lose a required export, and requires `-x` to preserve
all mandatory exports. Both existing macOS helper entrypoints discover the
new test. The application still must pass the exact Runner arm64 export gate
and package inspection on the new immutable head.

## Historical failed-only application rerun

Application run `47234765975` reran the failed Android x86_64 package job.
On attempt 2, job `144812149663` stopped in native input staging before the
application build. The log names the two failed checks,
`environment_attempt_matches` and `run_api_attempt_matches`. The candidate
attempt disagreed with both the runner and the run API. The diagnostic did
not print the candidate's attempt number.

Use a fresh full application run at the same immutable source revision. The
new run resolves its own native artifacts and keeps the producers, handoff,
resolver and package consumers in one attempt. Retained artifacts with
duplicate unexpired names can block resolution when all jobs reuse a run ID.
