# Workflow documentation closeout - FROZEN / PARTIAL

Refrozen on 2026-11-27 at 14:25 +08:00 after the p4 OHOS wording follow-up.
Task: `.trellis/tasks/11-26-github-canonical-sync`.
Owner: Herdr `w62:p3`. Reviewers/coordinators: `w62:p4`, `w62:p1`.
Source HEAD: `77ccdd1913ea6992b482cb37726e24ad76d6ecec`.

## Ownership and authority

This narrow closeout changes only:

- `native/CI.md`
- `.trellis/tasks/11-26-github-canonical-sync/research/workflow-doc-delivery.md`

Read order was task JSONL context, PRD, design, execution plan, then the frozen
`workflow-native-delivery.md` contract and relevant specs/source. The named task
already has `status=in_progress`; no task was created, activated or archived.
Existing owner changes in `native/CI.md` were retained through targeted edits.
No other agent's files were edited, staged or reset.

The 16 workflow/native files listed in `workflow-native-delivery.md` matched all
16 recorded SHA-256 values before documentation edits. They remain read-only.
The p2 helper/test SHA-256 values also match the final handoff supplied by p2.
The tracked input lock and frozen native delivery note remain unchanged.

## Documentation corrections

- Native direct triggers are `ci/native-build-**`, manual dispatch and reusable
  workflow calls. Main pushes and PRs targeting main enter through app-build.
- App triggers are main, `ci/app-build-**`, PRs targeting main and manual dispatch.
  The planner selects native producers for the requested platform, or none for
  desktop. Empty push/PR selection means all.
- Canonical checkouts are sibling `qfli_sql/` and `qflistudio-core/`. Dart package
  `qfli_studio_core` resolves through `../qflistudio-core`; `re_editor` resolves
  through `vendor/re_editor`. Core pin remains tested baseline
  `476a30acee21dc486ee2849dd8064a7be665e4d5`, with `migrationFinal=false`.
- Every app job consumes one shared resolver candidate, checks its SHA-256 and
  receives `QFLI_APP_INPUTS_LOCK` through `GITHUB_ENV`. The tracked lock is not
  overwritten. Native metadata resolution does not download native ZIP bytes.
- Current provenance distinguishes API `headSha` from built-event `sourceSha`,
  including PR merge source. Repository/run/event/attempt, successful hosted
  producer identity, artifact timestamps, checksums and expiry remain required.
  Inner native manifests do not contain or require `runAttempt`. Historical
  failed-aggregate runs require an individually successful selected producer.
- Windows uses an Inno Setup `-setup.exe`, Linux an amd64 `.deb`, and each macOS
  architecture a `.dmg`. The docs no longer describe portable archives as the
  current desktop delivery. Installer construction is implemented, not validated.
- Package/source/log/candidate retention is 14 days. The separate bounded Android
  AOT intermediate retains only `app.so`, manifest and checksums for 7 days.
- Native/source artifacts are not applications. iOS is SQLite-only. iOS/OHOS
  remain unsigned and require signing/provisioning before device installation.
  Android is debug-key signed, Windows unsigned, Linux an unsigned Debian package,
  and macOS ad hoc signed without notarization; the DMG is unsigned.
- Hosted-only validation/staging instructions replace stale local execution
  examples. Existing database backups and shared WSL data remain protected.
- OHOS wording now reflects P6's private-preservation handoff: tracked source is
  sanitized to unsigned and current source contains no signing credentials.
  Hosted-runner profile generation preserves product/module/build fields except
  the explicit unsigned configuration, verified bundled compile-SDK default and
  arm64 ABI selection. The stale claim that the tracked profile is unchanged is
  removed. Signing-history/source-publication review remains separate.

## Explicitly retained blockers and acceptance gaps

1. **ARMv7 remains required and blocked.** Matrix/toolchain/ELF32 staging plumbing
   does not implement a reviewed Oracle 32-bit port. Oracle MySQL 8.4.6's
   unchanged pointer-size guard requires 64-bit pointers. No scope removal,
   pointer-size spoofing or guard bypass is permitted.
2. **Default-all and Android orchestration fail closed.** Every selected native
   producer must succeed before shared resolution and any app packaging. Required
   ARMv7 failure blocks that handoff, including otherwise independent app rows.
   A targeted non-Android retry is not ARMv7 acceptance or scope removal.
3. **Non-Android Flutter intermediate collection is not implemented.** Desktop-only
   retries produce no selected Flutter intermediate. This is an open acceptance
   gap. Android/full collection is also unreachable through the current ARMv7
   gate; no intermediate upload or acceptance is claimed.
4. **No current hosted execution or installation acceptance.** Implemented helper
   commands, installer paths and hosted-only test definitions are not passes.
   Historical input-resolution/native evidence does not validate this source.
   Windows compiler/MZ checks do not install or extract the setup EXE. Linux
   `ldd` evidence covers exactly the Oracle bridge, mysqld and launcher, not full
   Flutter/plugin/bundle closure. DMG verification/mount comparison is not macOS
   installation or Gatekeeper acceptance.
5. Final core migration acceptance, signing-history/source-publication decisions,
   store signing, notarization, device/emulator execution and real packaged-app
   database lifecycle remain separate owner/hosted/device gates.

## Inspection and freeze evidence

The narrow follow-up changed only the same two documentation files. The OHOS
source-sanitization status comes from the coordinator/P6 handoff; no signing
credentials were opened or printed. The runner helper was read as text to verify
its explicit profile transformations. All 16 frozen workflow/native files and
p2 helper/test/lock hashes matched again before the follow-up edits. ARMv7,
default-all failure and the non-Android intermediate gap remain unchanged.

Only read-only source/document inspection, Git diff/metadata inspection and
SHA-256 hashing were used. `git diff --check -- native/CI.md` returned exit 0.
The final note is also subject to read-back and whitespace inspection before
handoff. No local test, build, benchmark, helper/module execution, dependency
installation, artifact/SDK download, workflow dispatch, commit or push ran.
No guard environment was spoofed. No workflow, code, lock, shared core or signing
profile was edited. Frozen status is documentation closeout, not task completion.

SHA-256 identities:

```text
a8c93135a1da6c69a3d4b3b8f88f28e68d96def8bd81c80827426ddedf615137  native/CI.md
794a9e7710bc956e76551a887c827aae36c28b83cb1e4375cc2f839559019c99  research/workflow-native-delivery.md (task-relative)
eb2be8f26f4b6f5d4dadd2ccfc5d1cf6de4faea21060ace3710ac8608ae4fb8b  tool/ci/app_build.py
a9c4785724ff5f18e6eaa9f4331095b39dee2363a0c4820ce987d89d1f804528  tool/ci/test_app_build.py
cf9d3908ab7e64b31ed8b0dbc9b9087b7e23a5f3d4c83f8460ea2cf7bd8f8a84  tool/ci/app_inputs.lock.json
```

The final SHA-256 of this note is supplied externally in the Herdr notices to
`w62:p4` and `w62:p1`, avoiding a self-referential hash. Those notices also supply
`native/CI.md`'s frozen hash and the final 16-file comparison result. No further
documentation edits are planned after that handoff.
