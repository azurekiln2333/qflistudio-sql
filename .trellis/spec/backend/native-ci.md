# Mobile Native CI

## 1. Scope / Trigger
Applies to .github/workflows/native-build.yml and tool/ci orchestration.
Build OHOS arm64, Android arm64-v8a/x86_64 and iOS SQLite on hosted runners.
ARMv7 plumbing exists but pinned Oracle MySQL 8.4.6 rejects 32-bit pointers.
The approved 2026-12-02 rollout limits default all/Android producers to
arm64-v8a and x86_64. Preserve historical ARMv7 receipts and low-level plumbing
as an unsupported follow-up. Do not remove the upstream guard or call ARMv7
supported.
Do not build desktop engines when official upstream binaries are available.

## 2. Signatures
- bash tool/ci/build_android_native.sh
- bash tool/ci/build-ios-sqlite.sh <fresh-output-directory>
- bash tool/ci/audit_android_native.sh <package> <abi>
- bash tool/ci/audit_ohos_native.sh <package>
- python3 tool/ci/package_native.py package <root> <destination> <target>
- QFLI_BUILD_JOBS defaults to 1 in native scripts; CI sets 2.
- workflow_dispatch input target is all (default), android, ohos or ios.
  workflow_call additionally accepts none for app rows without native inputs.
- native-build.yml declares pull_request for main and push for
  ci/native-build-**. The main/PR app workflow retains its same-run reusable
  invocation named Fresh native inputs. Direct native PR execution and the
  reusable app producers are separate runs; each preserves its own provenance.
  Manual runs retain targeted native retries.

## 3. Contracts
Reuse pinned MySQL8.4.6/OpenSSL3.5.3 archives and existing target patches.
Verify hashes before extraction. OHOS SDK API23/6.1.0.31 for Linux (the local Windows SDK is 6.1.0.32) is checked separately
from mirror archive provenance. Preserve SDK/compiler overrides in CMake
try-compile contexts. Android uses NDK27/API28 and validates 16 KiB ELF loads.
Android package/mysql is the exact Oracle stager input; SQLite stays separate.
OHOS exports libs/arm64-v8a plus rawfile/mysql. iOS exports a static XCFramework
with one device and one universal simulator library. It is SQLite only.
Runtime artifacts contain manifests/checksums and use tar for Unix modes.
New packages include the repository LICENSE unchanged alongside upstream notices.
The manifest and SHA256SUMS cover that license, as they cover other packaged files.
Logs upload on failures; incomplete runtimes never upload as successful packages.

The Android producer matrix is exactly `[arm64-v8a, x86_64]`. The resolver's
`NATIVE_TARGET_ARTIFACTS` requires both corresponding native artifacts for
`android`, OHOS arm64 for `ohos`, and their union for `all`. Historical lock
keys do not define this set. Preserve any ARMv7 receipt without making it a
required producer. iOS SQLite remains a native workflow output and does not
become an Android/OHOS resolver input.

The native handoff waits for source-inputs and every selected platform job.
It exposes the current run ID only when those jobs succeed. The app workflow
resolves the candidate from its own reusable producers; a direct native PR run
cannot substitute for them. Keep the exact job-name, source/head, attempt,
artifact interval and digest checks in [Cloud execution](./cloud-execution.md).

## 4. Validation / Errors
Bad source hash, SDK metadata, ABI, dependency or missing required file fails.
Existing iOS output directory fails without deleting it. Failed tee pipelines
must fail the workflow (explicit bash pipefail). Artifacts expire after 14 days.
Audit every packaged OHOS shared library after adding SQLite NAPI. Each dependency
must be packaged or be an allowed platform library. The private Oracle image must
depend only on libc.so. An earlier Oracle-only export check does not cover SQLite.

| Condition | Required result |
| --- | --- |
| Selected native job failed or skipped | Fail native handoff |
| Required arm64-v8a, x86_64 or selected OHOS artifact missing/invalid | Fail required-target resolution |
| Supported lock entry removed | Keep the artifact mandatory; reject its absence |
| Historical ARMv7 artifact/job present or absent | Ignore it for supported-target selection and preserve its lock receipt |
| Separate native PR run succeeds | Keep app same-run producer authentication mandatory |

## 5. Good / Base / Bad
Good: download verified Oracle native output and stage through production scripts.
Base: compilation and ABI checks pass, device execution remains unverified.
Bad: claim iOS MySQL support from a SQLite XCFramework or delete all build/ data.

## 6. Tests Required
Actionlint, shell syntax, Python compilation, package hash/archive inspection,
real GitHub cross-build results, and production ELF/staging audits. Check iOS
platform triples and XCFramework slices, not architecture alone.
Record each Mach-O slice's actual minimum OS. Xcode 16.4 emits an iOS 14.0
minimum for the arm64 simulator slice even when the requested target is 13.0;
the device arm64 and simulator x86_64 slices retain 13.0. The requested compiler
target alone does not establish the minimum encoded in every object.
Pass the input file before lipo -verify_arch. That option consumes following
arguments as architecture names, so a trailing filename is rejected by Apple lipo.

Hosted resolver tests cover supported targets, missing/failed producers,
removed lock entries, ARMv7 receipt preservation and both Android current-run
provenance records. Workflow tests require literal PR triggers and agreement
between the native matrix, app helper and resolver. Preserve same-run candidate
handoff and rejection of failed selected producers.

## 7. Wrong vs Correct
Wrong: push code/workflow changes directly to main or publish to mirror URLs.
Correct: use GitHub-only fetch/push URLs, publish a branch and merge after
applicable/selected PR checks and workflow aggregates succeed. Record optional
unselected jobs as skipped, not passed. Documentation/Trellis-only commits may
push main directly.
Track exact source/core/run evidence and latest-main results under
[Cloud execution](./cloud-execution.md). Historical orchestra receipts do not
replace the current branch/PR rule.
Wrong: derive required Android producers from every historical lock key.
Correct: require arm64-v8a and x86_64 explicitly and preserve ARMv7 history.
Wrong: delete build/mysql-port wholesale as a cache.
Correct: preserve runtime packages and production database backups there.
Wrong: lipo -verify_arch arm64 path/to/lib.a.
Correct: lipo path/to/lib.a -verify_arch arm64.

## 8. Application packages
Applies to .github/workflows/app-build.yml, tool/ci/app_build.py,
tool/ci/test_app_build.py and tool/ci/app_inputs.lock.json.

### Signatures
- python tool/ci/app_build.py plan --platform <all|android|ios|ohos|linux|windows|macos>
- python tool/ci/app_build.py <setup-flutter|setup-ohos|stage|build|inspect>
- python tool/ci/app_build.py finalize --job-status <status>
- Options: --platform, --arch (defaults QFLI_PLATFORM, QFLI_ARCH), --output-dir,
  --work-dir, --flutter-root.
- workflow_dispatch input platform is all (default) or one platform. An empty
  value (push event) means all.

### Contracts
- The plan job prints the matrix. A job-level if cannot read matrix, so the plan
  job is what lets one selected platform skip every other runner.
- Matrix entries carry platform, arch, runner and artifact (app-<platform>-<arch>).
- Android rollout rows are arm64-v8a and x86_64. Keep app/native/resolver target
  sets aligned without removing historical ARMv7 lock records or low-level code.
- The Flutter-OH tag in the lock builds every platform. Non-OHOS jobs run
  flutter config --no-enable-ohos; otherwise pub get demands an OHOS SDK.
- The app and qflistudio-core check out side by side (qfli_sql/, qflistudio-core/).
  The workflow ref of the core must equal core.commit in the lock.
- The lock is the only place for URLs, sizes, digests and revisions. The helper
  refuses an input with a missing or null sha256 or artifact id.
- Android and OHOS download native runtime artifacts by locked artifact id with
  GITHUB_TOKEN (permissions: actions: read). Check the ZIP digest, the outer
  SHA256SUMS, then the inner SHA256SUMS. The token never reaches a command line,
  a log or the manifest.
- stage, build and the OHOS profile edits write into the checkout. They require
  GITHUB_ACTIONS=true and RUNNER_ENVIRONMENT=github-hosted. They never delete
  build/mysql-port content.
- OHOS: the CI checkout removes signing configuration and narrows abiFilters to
  arm64-v8a. The staged package omits libs/arm64-v8a/libqfli_sql.so because
  Hvigor builds that library. Current source must contain no signing credentials;
  runner profile generation is separate from historical signing remediation.
- Android: one ABI per job, flutter build apk --pub, the Gradle gate stays active.
- APK inspection locates aapt beside the selected apksigner, reads dump badging,
  and requires applicationId com.azurekiln.qfli.sqlab before signature checks.
  Preserve both supported ABI/native-library and source-bound asset checks.
- OHOS HAP assembly precedes `flutter build app --release --target lib/main.dart
  --no-pub --no-codesign --target-platform ohos-arm64`. The pinned Flutter-OH
  wrapper dispatches assembleApp. Require the pinned tool archive receipt,
  HOS_SDK_HOME and PATH-selected hvigorw. Reject a project-local ohos/hvigorw,
  including dangling symlinks, because it can take precedence over PATH.
- Accept exactly build/ohos/app/ohos-default-unsigned.app from the current
  invocation. Reject stale, missing, ambiguous, symlink, empty or non-ZIP output.
  Record standalone HAP and APP digests after assembly.
- Inspect both archives for safe unique entries, bundle identity and unsigned
  markers. The HAP must declare entry/release, the exact offline permission set,
  arm64-v8a native libraries, Oracle runtime data and source-bound Flutter assets.
  Store the standalone HAP inspection before inspecting the APP. Require exactly
  one nested HAP whose bytes and inspection equal the standalone HAP.
- copy_ohos_packages binds both inspected files to packages/ paths. Finalization
  requires both HAP and APP in the generic package inventory, verifies sizes and
  digests, then writes and verifies SHA256SUMS. These source checks require an
  exact pinned hosted run before claiming actual package acceptance.
- macOS: the tracked project keeps 10.15. CI passes max(Oracle minimum OS, 10.15)
  as FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET and records both values. Never --ci.
- Linux: the Oracle generic tarball is QFLI_ORACLE_HOME. The runner's MySQL is
  not an input.
- Hosted Windows enables and verifies `git config --global core.longpaths true`
  after application checkout and before the pinned core/Flutter dependency
  checkouts. Preserve pinned source paths instead of pruning long dependency
  paths. Linux installs `libsecret-1-dev` for flutter_secure_storage_linux's
  `libsecret-1>=0.18.4` pkg-config requirement.
- `extract_archive(archive, destination)` accepts a repeated TAR directory
  only when both records are DIRTYPE with size zero and empty linkname, and
  the existing target and its path components remain real directories inside
  the extraction root. Skip the repeat without changing the first extraction
  or metadata. Oracle's Linux minimal archive repeats its `bin` directory.
  Duplicate files, links, type changes and malformed directory records still
  fail with archive/member and previous/current type/link/size diagnostics.
- Desktop install: native/mysql/desktop installs under QFLI_MYSQL_INSTALL_DIR.
  The Flutter Windows runner's install prefix is a generator expression, so
  native/windows passes an absolute destination, including for ARCHIVE.
  install(DIRECTORY) uses USE_SOURCE_PERMISSIONS to keep executable bits.
- Artifact layout: packages/, reports/, licenses/, manifest.json, SHA256SUMS.
  The package moves into packages/ only after inspection passes.
- Inspect raw ZIP member spelling through `ZipInfo.orig_filename` before
  using `filename`. Reject normalization, including Windows backslashes and
  NUL truncation, then apply duplicate, traversal and symlink checks. Hosted
  fixtures must create raw malformed ZIP names; a platform ZIP writer can
  otherwise normalize away the unsafe input before the validator sees it.
- `inspect_elf(data, abi, *, android=False, member=None)` keeps ELF validation
  fail-closed. HAP callers supply the archive member. Type/machine errors report
  that member and numeric/named actual and expected values, so hosted logs
  identify the rejected library without downloading an artifact. A wrong-machine
  HAP fixture must reject with that complete diagnostic; do not relax the ABI
  requirement merely because HAP/APP assembly succeeded.
- After final checksum verification, print one `QFLI_PACKAGE_RECEIPT ` JSON
  line: `schema:1`, artifact, platform, sourceCommit, coreCommit, runId,
  runAttempt and the verified packages array of path/size/sha256 records.
  Run identity retains the manifest's string values. Do not emit a success
  receipt when inspection or checksum verification fails. Read this evidence
  through gh job logs; the Actions artifact API digest describes the archive,
  not an individual APK/HAP/APP. Keep job summaries alongside the log receipt.
- App package artifacts retain `${{ matrix.artifact }}`. App logs use
  `logs-${{ matrix.artifact }}`, so the release selector `app-android-*` matches
  both supported APK artifacts and excludes logs. This naming change does not
  rename native workflow log artifacts.
- `.github/release-artifacts.json` uses schema 1, branch main and workflow
  app-build.yml. Its Android selector is app-android-* with packages/*.apk and
  applicationId com.azurekiln.qfli.sqlab. Its OHOS selector is app-ohos-arm64
  with packages/*.hap, packages/*.app and bundleName com.azurekiln.qfli.sql.
  These IDs intentionally differ. Validate each package against its own
  platform-specific identity; changing SQL IDs to satisfy a cross-platform
  equality assumption is not an allowed repair.
- Central owner report: qflistudio-release PR #1 merged at main
  `90cc3fd6f40fe256c9bab926520148d30d086633` after successful run
  `46787186705`. Its release.py now validates Android applicationId separately
  from OHOS bundleName, with regression coverage for distinct IDs. This is
  owner-reported central evidence; real SQL package acquisition and acceptance
  remain pending.
- A release descriptor declares acquisition paths; it does not prove that a
  hosted package exists or passes inspection. Record exact artifact/run/source
  evidence before claiming central acquisition. Installed SDK source inspection
  explains the wrapper but does not validate the locked Flutter revision.
- Desktop installers are Inno Setup EXE, Linux DEB and macOS DMG. Source
  implementation does not prove successful generation, installation or signing.
- Current-run native identity, candidate-lock handoff, source allowlists and
  bounded intermediate evidence follow [Cloud execution](./cloud-execution.md).
- The manifest records the signing state, checksRun and checksNotRun. Device
  runtime and installation are always listed as not run.

### Validation / Errors
- Unknown platform selection, lock mismatch, missing required file, wrong
  architecture or a changed Xcode project fails the job.
- A failed job removes packages/ and SHA256SUMS and keeps reports/. The package
  upload runs only on success. The logs upload runs always.
- Expired native artifacts fail with a message that names the fix.
- A release glob matching an app log artifact fails selector coverage. Require
  representative package/log artifact names and package paths in hosted tests.
- Reject a package whose ID differs from its own platform descriptor. Do not
  compare Android applicationId with OHOS bundleName or change SQL's identities
  to satisfy such a comparison.

### Hosted regression coverage
Exercise the full inspect-to-finalize path with real ZIP archives, valid ELF
headers and source-bound application/core assets. Cover both APK ABIs, aapt
discovery and signature commands; OHOS identity, permissions, native/asset
omissions, unsafe members, exact nested HAP bytes and two-package checksums.
Reject local wrapper precedence and stale/missing/ambiguous APP outputs before
publication. Preserve the standalone immutable-input-lock test when adding
fixtures. Never execute these fixtures on a developer machine.

Run the app helper suite on hosted Windows/macOS and Linux. Round-trip raw ZIP
member bytes and assert the original name survives until validation. Capture
successful finalization stdout and bind each receipt hash/size to the actual
fixture package. Changed or missing packages and checksum failures emit no
successful receipt. TAR fixtures must accept a repeated empty directory around
an unchanged child without re-extraction. Reject duplicate files, links, type
changes, nonempty/link-bearing directory headers, unsafe paths and targets
redirected through links. Keep protected Xcode source checks fail-closed.
Diagnostic evidence alone does not authorize accepting changed package bytes.
Workflow source contracts require the Windows-only long-path step before core
checkout and Flutter bootstrap, and the Linux-only libsecret development package.
Missing either prerequisite must be repaired on hosted runners without changing
dependency pins or disabling platform jobs.

### Protected Apple integration diagnostics

- Scope: when build/inspect/finalize detects a changed protected Xcode project,
  preserve the original byte guard and report the source needed for review.
- Signatures: `record_protected_source_diff(context, name, phase)` records only
  `git diff --no-ext-diff -- <name>`; `record_apple_integration_text()` reads the
  fixed Podfile/Podfile.lock/workspace/public xcconfig allowlist.
- Contract: print the complete redacted diff, including its first lines beyond
  the ordinary command log's 12,000-character tail. Bound the fully rendered
  diff to 256 KiB. Bound each allowlisted file read to 64 KiB and their combined
  rendered blocks to 256 KiB, counting headings and appended newlines.
- Errors: skip absent files; reject symlink components, nonregular files,
  invalid UTF-8 and excessive bytes. Report diagnostic errors without masking
  the original build/source-guard failure. Never scan generated xcconfigs,
  environment files, credentials or arbitrary directories.
- Cases: a bounded public Podfile and full project diff are useful evidence;
  an oversized or linked file is refused. Evidence does not authorize a changed
  project, automatic restoration or advancing the protected baseline.
- Hosted tests: assert the diff prefix and suffix beyond 12,000 characters,
  token/URL/credential redaction, allowlist exclusion, byte-boundary behavior,
  linked/nonregular inputs and preservation of the original build error.
  Write diagnostic fixtures with explicit line endings when asserting exact
  output bytes; Windows text writes otherwise translate LF to CRLF while the
  production diagnostic intentionally preserves the decoded file contents.
- Wrong: accept CocoaPods mutations by replacing the protected digest after
  build. Correct: inspect the hosted integration diff, commit reviewed portable
  source, and require the next hosted build to preserve that committed source.

### Portable CocoaPods integration source

Commit both platform Podfiles from the pinned Flutter revision, the optional
Pods-Runner Debug/Release includes before the generated Flutter include, and
the relative `group:Pods/Pods.xcodeproj` workspace reference. Keep generated
Pods directories and environment-specific Flutter configuration ignored.
Flutter `62357a93d653bf844f730bb1f4b7cc9e2139d14e` supplies the iOS template
blob `620e46eba607b0032bd7eee691b0f40df44b4c5d`, macOS template
`ff5ddb3b8bdcd02db4e59cb12b3488f81ea0bb09` and integration logic
`00614acd8422ec1575eec3d89472cbda7f53b9e8`. Preserve native build hooks,
application identities and deployment targets. Review actual hosted PBX
integration and Podfile.lock text before committing them. Reusing CocoaPods
objects is not evidence of byte-stable serialization; the hosted source guard
must still pass on the committed project.

### OHOS consumer ABI filtering

An arm64 externalNativeOptions.abiFilters setting controls compilation, not
prebuilt libraries contributed by HAR dependencies. The pinned Git plugin at
697291a27818612ae9dc53d83d4f99fa5887908e contains both arm64 and x86_64 outputs.
Use entry buildOption.nativeLib.filter.excludes with `armeabi-v7a/**` and
`x86_64/**`. Hvigor 6.26.4 matches these patterns against paths relative to
each libs directory, including HAR inputs. Do not prefix these with `libs/`.

Keep the arm64 libqfli_git.so mandatory alongside SQLite, MySQL and Flutter
libraries. Inspect every ELF and require the complete HAP ABI set to equal
arm64-v8a; removing unwanted libraries must never hide a missing wanted one.
The nested APP HAP must pass the same checks and equal the standalone HAP bytes.
Hosted contracts cover filter preservation through sanitization, missing Git,
foreign machine/type, foreign directory with arm64 bytes and nested equality.
Only a real pinned-toolchain HAP/APP job proves Hvigor applied the filter.

### OHOS nested-HAP mismatch diagnostics

- Scope: when the APP's entry HAP SHA-256 differs from the standalone HAP,
  retain rejection and collect evidence before changing packaging policy.
- Signatures: `inspect_ohos_app(context, app_path, expected_hap)` emits at most
  one `QFLI_OHOS_HAP_MISMATCH ` JSON line before the existing mismatch error.
  `_ohos_hap_archive_snapshot` only accepts an already validated ZIP reader.
- Contract: include whole-file sizes/digests, member payload digests, CRC,
  sizes, type, compression, timestamps, attributes and hashed extra/comments.
  Compare raw-name digests so truncated or redacted display names cannot merge
  distinct members. Do not log payload bytes. Limit the complete UTF-8 line,
  including prefix and newline, to 256 KiB. Report omitted member counts.
- Errors: validate both ZIPs before diagnostic reads. Unsafe names, duplicates,
  links and CRC failures retain their validation errors. Snapshot/render/output
  failure must retain the original HAP mismatch and never print exception text.
  A bounded digest/size fallback may replace the detailed diagnostic.
- Cases: identical bytes continue through the existing nested inspection.
  Metadata-only differences still fail exact equality. Changed payloads,
  additions and removals are diagnostic categories, never acceptance rules.
- Hosted tests: cover payload/metadata differences, added/removed members,
  invalid ZIPs on both sides, helper/output failure, name-display collisions,
  oversized mixed lists, bounded fallback and inspect/finalize without receipt.
- Wrong: relax equality because ZIP repacking can change metadata. Correct:
  obtain the actual hosted member comparison and review a separate repair.
  Truncation must reduce a singleton list to empty; a one-item floor can loop.

### OHOS final APP packing with preserved HAP bytes

1. Scope / trigger: Hvigor assembleApp rewrites the embedded HAP's pack.info
   and ZIP metadata. Keep assembleApp as the metadata producer, then use the
   official packer from the verified OHOS toolchain to preserve the original
   standalone HAP. Actual package acceptance still requires the hosted job.
2. Signature: `finish_ohos_app(context, env, app_path, *, root,
   inspect_zip_entries)` runs `java -jar app_packing_tool.jar --mode app
   --hap-path <staged-original> --pack-info-path <generated-root-info>
   --out-path <fresh-output> --main-module-limit 2 --normal-module-limit 2
   --replace-pack-info false --deduplicate-so false --force false`. Preserve
   generated pack.res and pac.json through their official optional switches.
3. Contract: require hosted OHOS arm64, the locked toolchain receipt, matching
   SDK environment, JAVA_HOME/PATH agreement and unsigned profile. Work under
   a fresh private context.work directory. Parse bounded JSON with duplicate
   keys and nonfinite values rejected. Require complete type-sensitive equality
   of original-HAP and generated-root pack.info, including unknown fields and
   array order. Bind bundle, effective version and single-entry module/package
   topology to source. Locked Flutter takes version 1 / 1.0.0 from pubspec
   through its in-memory Hvigor app configuration; AppScope code 1000000 is
   not the effective build code. Do not invent compiled API encoding rules.
4. Errors: missing/linked inputs, foreign tools, metadata disagreement, changed
   frozen inputs, unexpected output inventory and changed nested bytes fail
   before recording final-pack success. Freeze original HAP, source, metadata,
   tools and initial APP before the final command; verify all afterward.
   Replace the APP only after the fresh output matches every frozen member.
5. Cases: formatting-only pack.info differences pass parsed comparison while
   the original HAP bytes remain authoritative. Any semantic metadata change,
   coherent wrong version, foreign topology or HAP mutation fails. Matching
   payload contents with different HAP ZIP bytes still fails inspection.
6. Hosted tests: test_ohos_final_pack.py exercises real ZIP/ELF/assets and final
   inspect/checksum/receipt flow with only the external command substituted.
   Assert exact command/env/order, original and staged input mutation refusal,
   invalid outputs, complete metadata equality and no receipt on failure.
   test_app_build.py retains the pinned assembleApp invocation and success
   metadata ordering. Run these only through GitHub Actions discovery.
7. Wrong: replace the standalone HAP with bytes extracted from the APP or
   rebaseline its hash after packing. Correct: preserve the original HAP,
   validate all generated metadata, pack with replacement disabled and retain
   existing source, native, asset, exact-byte, copy-hash and final receipt gates.

### iOS static SQLite exports

The SQLite pod is static and Dart resolves its functions with
DynamicLibrary.process(). Inspect the arm64 Runner executable itself with
`xcrun dyld_info -arch arm64 -exports <Runner>` after lipo validates arm64.
Release nlist stripping makes nm insufficient for this runtime lookup contract.
Require the exact image/architecture header and one regular nonzero definition
of every mandatory bridge/SQLite symbol in lib/sqlite_ffi.dart. Undefined,
indirect/re-export, annotated, duplicate, malformed and absent entries fail.
Do not search unrelated frameworks or substitute debug symbols as a fallback.

Keep native/apple/podspec.rb linker roots aligned with mandatory Dart lookups,
including sqlite3_set_authorizer and sqlite3_libversion. sqlite3_error_offset
is optional and is not part of this mandatory set. Preserve inherited linker
flags, both Apple platform settings and the protected project byte checks.

The hosted macOS helper test builds a tiny static fixture with these linker
roots, strips its nlist and checks the real dyld_info output parser. It does
not execute the fixture or prove the SQL application's exports or SQLite
behavior. Actual iOS package inspection, assets, source guard, archive
roundtrip and verified package receipt must still succeed.

Set `STRIP_STYLE = "non-global"` on the iOS Runner target's Debug, Profile
and Release configurations. Default executable stripping can prune the dyld
export trie; retaining static archive objects with `-u` does not protect
exports from that later operation. Apple's `strip -N` deliberately preserves
dyld exports while discarding nlist, so that parser fixture does not reproduce
Xcode's default All Symbols strip policy. Non-Global Symbols uses `strip -x`.
Keep unrelated target settings and protected PBX identities unchanged.

The separate hosted Darwin policy test compiles an arm64 iPhoneOS fixture
using the real podspec roots and dead stripping. Inspect its exports before
strip, require the default-strip copy to fail the mandatory-export gate, and
require the `strip -x` copy to retain all mandatory exports. Never execute the
fixture. Both the cloud platform helper and app helper steps must discover
`test_ios_link_policy.py`; Linux-only discovery skips its real Apple test.

After `strip -N`, require zero nlist symbols, not a zero-length string table.
Apple's 64-bit writer can retain zero-filled alignment bytes. When LC_SYMTAB
exists, require decimal symoff/stroff/strsize, bound the symbol offset and
complete string range by the fixture image length, and verify the bounded
padding is NUL. Do not hardcode a padding length. Always run the production
dyld export inspector after these assertions; a stripped fixture alone does
not prove its required exports survived.

### Wrong vs Correct
Wrong: hardcode a URL or digest in the helper or the workflow.
Correct: add it to app_inputs.lock.json and read it from there.
Wrong: use relative install destinations under the Flutter Windows runner.
Correct: pass QFLI_MYSQL_INSTALL_DIR as an absolute generator expression.
Wrong: describe a release-mode APK or an unsigned HAP as formally signed or
device-accepted based on packaging alone.
Correct: record build mode and signing state separately in the manifest and
job summary. Formal signing belongs to the private qflistudio-release pipeline;
installation and device acceptance require their own evidence.
Wrong: name app logs app-android-arm64-v8a-logs under an app-android-* selector.
Correct: name them logs-app-android-arm64-v8a and assert the selector excludes
that artifact while retaining both supported APK artifacts.
