# SQL product rollout

## Goal

Deliver SQL's user-approved rollout requirements from sections 0, 1, 2 and 5
of ../qflistudio-next/.trellis/tasks/12-02-product-rollout/prd.md.
Users receive accurate product documentation. The central release repository
receives verified release APK and unsigned OHOS HAP/APP artifacts.

The user authorized this scope, incremental commits/pushes, PRs, green-CI
merges and branch closeout on 2026-12-02. Master plan revision
9b727ecb26fdaba4bcca2a5294e620ad3e971588 includes the Pi fallback rule.
The current task is in planning. Its final SQL planning summary awaits review
before task.py start, as required by the injected workflow-state instruction.

## Background and evidence

- Base: 30ceefa05b9f171f9bfd2391e375cf8b54dee06f.
- Cloud run 46063488350 passed contracts, analysis and Flutter validation.
- App run 46063488490 failed at the unsupported ARMv7 producer. Downstream app
  packages were skipped. MySQL 8.4.6 enforces 64-bit pointers.
- Android already has release APK assembly and native inspection.
- OHOS builds an unsigned HAP, with no assembleApp or APP inspection.
- Android ID is com.azurekiln.qfli.sqlab; OHOS ID is com.azurekiln.qfli.sql.
- Product title is QFLISQLab across OHOS, Android and Flutter.
- The initial dirty files are .gitignore, .trellis/.version and user icon/.
- Detailed source anchors live in research/packaging.md, workflows.md,
  trellis-and-branches.md, ui-and-manifest.md and readme.md.

## Requirements

- R1: Persist the master section 1.1 rules verbatim, followed by user additions:
  detach before recycling, three-session Pi fallback and README separation.
- R2: Commit verified portable Trellis 0.6.17 metadata, including version and
  template hashes when confirmed durable. Preserve local runtime/private state.
- R3: Replace the service status-read failure with a direct failure/retry
  message. Preserve parser uncertainty, tutorial facts and lifecycle behavior.
  No ARB/paired English resource exists for this message.
- R4: Limit Android rollout packaging to arm64-v8a and x86_64. Preserve the
  upstream 64-bit guard and keep ARMv7 as an explicit unsupported follow-up.
  Retain other existing platform targets and their validation.
- R5: Produce release APKs and unsigned OHOS HAP plus APP on hosted runners.
  APP must come from Hvigor assembleApp. Preserve empty signingConfigs and IDs.
- R6: Add .github/release-artifacts.json with schema 1 and branch main.
  Select app-android-* APK artifacts and app-ohos-arm64 HAP/APP artifacts from
  app-build.yml, using packages/ patterns and the real package identifiers.
  Package selectors must exclude log artifacts. Preserve distinct Android and
  OHOS IDs; central-consumer identity repair belongs to the release owner.
- R7: Every build/test workflow declares pull_request. Code/workflow changes
  follow branch -> PR -> all PR CI success -> main. Check CI using gh.
- R8: Rewrite README.md in English, docs/README.zh-CN.md in Simplified Chinese
  and docs/README.zh-TW.md in Taiwan Traditional Chinese. Use QFLISQLab as
  the title. Keep identical facts/sections and 40-100 lines per README.
  Apply ste-zh Chinese-smooth rules. Write only existing user capabilities.
- R9: Move developer material without loss into docs/development.md. Keep
  existing technical language and link existing specs instead of duplicating.
  Move old translated README files with git mv and repair all inbound links.
  Commit each README and development.md separately.
  Move README.en.md into the developer-notes destination so no stale fourth
  user README remains. Keep dated historical command evidence unchanged.
- R10: Inventory branches/worktrees/PRs. Merge useful branches through green
  PRs. Push archive/<branch> tags for obsolete unmerged work before deleting
  refs. Detach and move eligible Temp worktrees into ARecyclerBin. Preserve
  outside-Temp worktrees and report their paths.

## Acceptance criteria

- A1 (R1-R3): Rules and durable metadata are tracked; UI failure text states the
  observed result; unrelated work and icon/ remain preserved.
- A2 (R4-R6): Successful hosted jobs upload non-empty release APKs and unsigned
  HAP/APP with correct IDs, ABI/native/asset checks, manifests and SHA256SUMS.
  The central descriptor selects those exact artifact families.
- A3 (R7): PR checks succeed before merge. Final main's latest commit has all
  applicable workflows at success. Record full source/core SHAs and run IDs.
- A4 (R8-R9): Three user READMEs have working relative language/file links,
  matching facts and sections, prescribed lengths and separate commit SHAs.
  Developer information survives in docs/development.md or linked specs.
- A5 (R10): Only main/origin/main and symbolic origin/HEAD remain, gh pr list
  is empty, and every removed branch has merge/archive evidence.
- A6: No local product builds, tests, analyzers, dependency installation,
  SDK/artifact downloads or WSL execution occurs.

## Boundaries

Keep shared core at 8e031313ffc8d531c5a6b4d131f721f35da04c86 and preserve the
sibling core/vendor path contract. Do not edit shared core or central signing.
Store signing, installation/device acceptance and a real ARMv7 port are outside
this task. Preserve existing private captures, build/mysql-port and secrets.
Temporary files/worktrees belong only under
E:/MyNewProjects/Temp/qflistudio-sql-<purpose>-20261202.
No file deletion is authorized; the user empties ARecyclerBin.
