# SQL post-migration platform follow-ups

## Scope and authority

Planning only. The user-directed orchestra decisions `core-last.md` and
`qflistudio-sql.md` of 2026-11-27 classify these items as follow-ups to migration,
not reasons to hold source/target migration after its own tests pass. This task
does not authorize a new feature, 32-bit port or release acceptance claim.

## Required decisions and evidence

1. **Oracle MySQL ARMv7:** pinned MySQL 8.4.6 CMakeLists.txt:679-687 checks
   pointer size; line 686 rejects non-64-bit builds. Hosted app run
   `45955013234`, job `140359457747`, logged that exact failure. Newer run
   `45969358175`, ARMv7 job `140405804894`, also failed. Preserve the guard.
   A separately reviewed real 32-bit port or explicit product decision is
   required. Do not spoof pointer size or silently remove the target.
2. **Core pin:** the authorized 2026-11-28 CORE_REF wave uses published
   `1ae4674a4b153701b0c3b3ff04b1a1b77a318611`, `migrationFinal=true`.
   The active migration owns this coordinated bump, aligned lock/workflow
   contracts and explicit core preparation. Hosted consumer validation and
   both vendor dependency roots must still be verified at the new SQL SHA.
3. **Platform packages:** preserve latest per-platform run/job/artifact records
   in the migration research. Retry packaging blocked by required ARMv7 after
   its product decision; do not equate source/log/native evidence with an
   installer. Diagnose independent build defects separately.
4. **Flutter intermediates:** Android has bounded app.so evidence; define and
   review equivalent appropriate evidence for other platforms.
5. **Release acceptance:** signing, credential rotation and historical signing
   remediation, installation, device validation and macOS notarization remain
   separate owner decisions. No history rewrite is authorized here.
6. **Linux native closure:** inspect the complete ELF dependency set; current
   evidence truthfully covers only three explicit ldd targets.

## Acceptance for future implementation

Before activating this task, review the product decision and implementation
plan. Validate on GitHub-hosted runners only, preserving source and artifact
provenance. Record platform-specific signing and installation limits and
never convert missing evidence into success. Leave the migration's clean
GitHub-only clone and portable Trellis history intact.
