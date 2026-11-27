# GitHub application installer builds for six platforms

## Goal

Build complete QFLISQLab application packages for Android, iOS, OHOS, Linux,
Windows and macOS on GitHub-hosted runners. The user can then download a
package per platform from GitHub Actions instead of building each one locally.

## Background

- `.github/workflows/native-build.yml` is the only workflow. It builds native
  runtimes (`native-android-arm64-v8a`, `native-android-x86_64`,
  `native-ohos-arm64`, `native-ios-sqlite`, `native-source-inputs`). It does not
  build APK, HAP, IPA or desktop packages (`native/CI.md:39`).
- No Windows, Linux or macOS CI exists. `native/mysql/desktop/README.md` records
  that the Windows and Linux Flutter GUI builds and Apple packaging were never
  verified.
- The app depends on the sibling repository `../qfli_studio_core`
  (`pubspec.yaml:15-16`, `pubspec.yaml:26-28`). GitHub `azurekiln2333/qflistudio-core`
  `main` is `573d1b6`. The local core checkout has uncommitted edits that CI does not see.
- The app uses `TargetPlatform.ohos` (`lib/main.dart:49`,
  `test/startup_test.dart:93`). It compiles only on the Flutter-OH SDK.
- The GitHub repository `azurekiln2333/qflistudio-sql` is public. `main` is `7d80a06`.
- `origin` has five push URLs. `gh` and `actionlint` are not installed locally.
- `ohos/build-profile.json5` is tracked and holds machine-local signing material paths.
- There is no iOS MySQL host. iOS ships SQLite only (`native/CI.md:90-91`).
- The native runtime artifacts from run 43937691966 expire on 2026-12-01.
- The tracked macOS project targets macOS 10.15. Oracle publishes MySQL 8.4.6
  for macOS 15 only. `native/mysql/macos/bundle.py` rejects an Oracle input
  whose minimum OS exceeds the project target, and
  `native/mysql/macos/README.md:32` forbids raising the target silently.
- The repository contains no installer definition (Inno Setup, `.deb`, `.dmg`).

Research evidence is in `research/`. The technical design is in `design.md`.

## User Decisions (2026-11-17)

- D1: Configure all six platforms and run them on GitHub.
- D2: Signing follows the proposed default. Android uses the debug key. OHOS
  and iOS are unsigned. macOS is ad hoc signed and not notarized. Windows and
  Linux are unsigned. Store signing with repository secrets is deferred.
- D3: Push only a dedicated CI branch to the explicit GitHub URL. Merge into
  `main` after the runs pass. Do not push to the other mirrors.
- D4: Commits use conventional-commit subjects and carry no assistant
  attribution. Verify the outgoing commits contain none before every push.
- D5: Sub-agents may be added freely to finish faster.
- D6: Sub-agents run on `claude-fable-5-2`. Re-dispatch a sub-agent whose model
  is different or cannot be determined.
- D7: All platforms build in parallel. No platform is adapted first.

## Requirements

- R1: A workflow builds the Android application as APK for arm64-v8a and x86_64
  with the real Oracle MySQL runtime staged through the production stager.
- R2: A workflow builds the OHOS arm64 HAP with the real Oracle MySQL runtime.
  The CI copy removes local signing configuration. The tracked profile is unchanged.
- R3: A workflow builds the iOS application as an unsigned Xcode archive. The
  package states that it contains SQLite only and is not installable without signing.
- R4: A workflow builds the Windows x64 application bundle with the official
  Oracle MySQL 8.4.6 runtime and packages it as a portable `.zip`.
- R5: A workflow builds the Linux x64 application bundle with the official
  Oracle MySQL 8.4.6 generic tarball and packages it as a portable `.tar.gz`.
  The host MySQL of the runner image is not used.
- R6: A workflow builds the macOS application for arm64 and x86_64 with the
  official Oracle MySQL 8.4.6 runtime and ad hoc signing. The tracked project
  keeps the 10.15 target. CI reads the minimum OS of the Oracle binaries and
  applies it as the deployment target for that build only. The provenance and
  the documentation state the macOS version that the CI package requires.
- R7: Every job pins its inputs (Flutter, shared core, SDKs, archives, native
  runtime artifacts) by revision or SHA-256 in one lock file and verifies them
  before use.
- R8: Every job inspects its package before upload (architecture, required
  runtime files) and uploads the package with `SHA256SUMS` and provenance that
  records commit, input revisions, signing state and validation scope.
- R9: Logs upload on failure. An incomplete package never uploads as a success.
- R10: `workflow_dispatch` can select one platform so a retry does not rebuild the others.
- R11: Push the CI branch, run the workflows for real, fix scoped failures and
  record each platform's observed result with run URLs.
- R12: Document how to run the workflows, download packages, and what each
  package does and does not prove. Update `.trellis/spec/backend/native-ci.md`.
- R13: Preserve unrelated working-tree changes, local databases, runtime
  packages, the untracked root files and the non-GitHub mirrors.
- R14: Fix the two packaging defects that block a complete desktop bundle.
  - Windows: `windows/CMakeLists.txt:65-70` sets the install prefix to a
    generator expression. The relative destinations in
    `native/mysql/desktop/CMakeLists.txt:53-74` do not resolve under it.
  - Linux: `install(DIRECTORY ...)` at
    `native/mysql/desktop/CMakeLists.txt:61-64` drops the executable bit of
    `mysqld`.
  - The standalone `cmake --install` layout stays unchanged.

## Additions (2026-11-18)

User request: cover Windows x86/x64, Linux x86/x64, macOS x86_64/arm64, iOS,
Android x86_64/armeabi-v7a/arm64-v8a and OHOS arm64. Remove every Node.js 20
deprecation warning. The user approved fixing all gaps.

- D8: Continue this task. Do not open a new task.
- D9: `.github/workflows/native-build.yml` and the Android native scripts may
  change for armeabi-v7a. The guard rail on `native-build.yml` is lifted.
- D10: 32-bit x86 Windows and Linux are out of scope. Flutter desktop supports
  only x64 and arm64. MySQL 8.4 has no 32-bit Windows or Linux support.
- R15: The native workflow builds `native-android-armeabi-v7a` with the real
  MySQL runtime. Build, audit and packaging scripts accept the ABI. The audit
  checks ELF32 and machine 40 (ARM).
- R16: The application workflow builds the Android APK for armeabi-v7a,
  arm64-v8a and x86_64.
- R17: Every JavaScript action in both workflows runs on Node.js 24 or later.
  `android-actions/setup-android` is pinned to v4.0.4
  (`be39fa834029ff78f1a44aa3bb0819b8fc2bd8fd`). A run log shows no Node.js 20
  deprecation annotation.

## Acceptance Criteria

- [ ] R15/R16: The armeabi-v7a native and APK jobs have a recorded result with a run URL.
- [ ] R17: The run annotations of both workflows contain no Node.js 20 warning.

- [ ] R1-R6: Each platform has a job on a GitHub-hosted runner. Each job result
  is recorded from the GitHub API with its run URL.
- [ ] R1-R6: Each successful job publishes a downloadable package. A platform
  that still fails is reported as failed with the blocking cause. No failure is
  reported as a pass.
- [ ] R4/R5/R14: The Windows and Linux packages contain `qfli_mysql/` with an
  executable `mysqld` that reports version 8.4.6 in the inspection report.
- [ ] R6: The macOS provenance records the applied deployment target and the
  Oracle minimum OS. `git diff` shows no change to the Xcode project.
- [ ] R7: No job downloads an unpinned toolchain or an unverified archive.
- [ ] R8: Each uploaded package has a checksum file and provenance, and the
  inspection step ran before upload.
- [ ] R2/R13: `git diff` shows no change to `ohos/build-profile.json5`.
- [ ] R10: A manual run with one selected platform skips the other platform jobs.
- [ ] R12: `native/CI.md` lists workflows, artifacts, retention and limits. The
  spec records the new contracts.
- [ ] D3/D4: Only the GitHub URL receives pushes. Outgoing commits contain no
  assistant attribution. `main` is merged only after the runs are reported.
- [ ] Static checks pass: workflow YAML parse, Python compilation and helper
  unit tests. `actionlint` runs if it is available.

## Out of Scope

- Store signing, notarization, IPA export and store publishing.
- Desktop installers (Inno Setup `.exe`, `.deb`, `.dmg`). Desktop packages are
  portable archives in this task.
- Device or emulator runtime acceptance of any package.
- A new iOS MySQL host.
- OHOS x86_64 application packages.
- GitHub Releases publication and a durable store for the native runtime artifacts.
- Changes to application behaviour or to `qfli_studio_core`.
