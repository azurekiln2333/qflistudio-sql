# Handoff status

Recorded on 2026-11-27 before the next Herdr dispatch.

## Bootstrap baseline

- Bootstrap commit: `77ccdd1913ea6992b482cb37726e24ad76d6ecec`.
- GitHub Actions run: `45816028439`.
- Run result: success for workflow lint and Python contracts plus cloud input resolution.
- Flutter analysis and tests were skipped. The bootstrap commit lacked the app helper and full_validation was false on this dispatch. No installer was built.
- The candidate lock was uploaded as GitHub artifact `input-resolution`, ID `15115152511`, digest `sha256:3081df2e22ec220264dbc852699be0c6253effbfd08cef2c94dbfe7bd28d0201`.
- The candidate lock remains cloud-only. It has not been downloaded or written into the working tree.

## Resolved cloud inputs

The resolver streamed the three MySQL archives on GitHub-hosted runners and validated locked size plus upstream MD5 before recording SHA-256:

| Input | Size | SHA-256 |
| --- | ---: | --- |
| `mysql-macos-arm64` | `166683072` | `56ac9150b9d8fc757a36a2661a1214f5b09e5352d0a220e7a6c302685a5fca10` |
| `mysql-macos-x64` | `171124041` | `257d36d7ae26c4d1cc616dacf58cd1498c9b3b6dc592f90a63d7e7ecd83be844` |
| `mysql-linux-x64` | `66009936` | `f284b17b9e038adbe77f0dd5fb11ed30262286b23a390b8b4e367abc3574c42e` |

## Native artifact provenance

The resolver inspected native run `43937691966`. The aggregate run conclusion was `failure` because of iOS, but each selected producer job succeeded and produced a valid artifact. All three records point to source head SHA `5a83aea2ac85230f870d00b06ace2f34e10f8635`.

| Artifact | Artifact ID | Size | SHA-256 | Producer job ID | Expires |
| --- | ---: | ---: | --- | ---: | --- |
| `native-android-arm64-v8a` | `14263552429` | `32407113` | `eededcc8538f1dbb73e75eccf2c2d553660514926a7524cc6df311a541d5acfc` | `133546525343` | `2026-11-30T19:56:24Z` |
| `native-android-x86_64` | `14263699238` | `32652998` | `629ab1bfa4b430f8cbec168ecb2ca3cc54555685a4bda4009b738b7ef134512a` | `133546525295` | `2026-11-30T20:04:38Z` |
| `native-ohos-arm64` | `14263878450` | `48668593` | `1f78023c51866b193d323e98b86270ddda91037a0719e4fdbd04783297f643ee` | `133546524864` | `2026-11-30T20:05:24Z` |

## Ownership and dispatch order

- **p2** owns `tool/ci/app_build.py`, `tool/ci/test_app_build.py`, `tool/ci/app_inputs.lock.json`, application packaging and provenance. Next action: update the checked-in lock with the cloud-resolved MySQL hashes and native artifact records above. No local downloads or tests.
- **p3** owns GitHub workflows and native ABI support. Next action: split the `app-build.yml` repair into small edits: reusable native workflow integration, candidate-lock acquisition from the resolver artifact, core checkout at `qflistudio-core` pinned to the current tested baseline `476a30acee21dc486ee2849dd8064a7be665e4d5`, `armeabi-v7a`, and the OHOS library name. No workflow commit occurs before review.
- **p6** owns README policy text, repo-local cloud-only rules and the selective durable `.gitignore` allowlist. Next action: inspect which edits already landed, resume only missing work, and run `scripts/ste-lint-zh.py` on changed Chinese technical text. Do not expose signing files, local properties, backups, logs or runtime state.
- **p4** owns static preservation and integration review. Dispatch only after p2, p3 and p6 report their edits, then inspect their full diff, ownership boundaries, CI paths, lock provenance, `.gitignore` exposure and controlled-language lint evidence.

## Remaining blockers and review gates

- `app-build.yml` still needs branch/trigger, reusable native workflow, lock candidate acquisition, and sibling core checkout alignment.
- At the bootstrap commit the three native records were empty. At the 2026-11-27 source inspection, the uncommitted p2 lock contained the three archive digests, the three native artifact records including producer and source, and the tested core baseline. The historical native run did not produce armeabi-v7a; its placeholder remains empty pending a fresh runner build.
- The final core migration SHA is not available. `476a30acee21dc486ee2849dd8064a7be665e4d5` is the tested baseline only; use it only as the temporary reviewed baseline until the core owner supplies a final migration SHA.
- `ohos/build-profile.json5` contains tracked signing fields and machine paths. Credential rotation and history cleanup require an explicit user decision. Do not edit history or rewrite the file in this dispatch.
- `build/mysql-port`, detached worktrees, WSL distributions and other preservation-sensitive data remain inventory-only. Do not delete them.
- No commit or push is authorized in this phase. The user must review the complete diff before commit, and push requires a fresh remote and clean-state check.

## Unified migration checkpoint

- All four Herdr Pi sessions were read and are running on gpt-6.1-sol. p2 rechecks the on-disk lock and helper. p3 repairs workflows and ABI handling. p6 handles README, ignore rules and the versioned parent policy. p4 has acknowledged the independent review and will receive p3/p6 delivery notices. An idle badge is not delivery evidence.
- `branch-disposition.md` records every branch and the safe local main fast-forward. `source-cleanup.md` records the 50 reversible moves. A separate private backup preserves the 10 checkpoint and 5 workspace files that differed from main. All 15 copies matched their originals by SHA-256. No worktree was reset or removed.
- GitHub Actions `43942332046`: native iOS retry succeeded for job `133562851558` and artifact `native-ios-sqlite` (`14265598166`). It built an intermediate, not an iOS installer. Jobs for Android and OHOS were skipped on this iOS-only retry.
- For this proposed SQL migration there is no six-platform app run yet. Windows/Linux/macOS installers, Android APK, iOS and OHOS package contents, signing and installability have not been validated at a handoff SHA. Do not substitute old native or bootstrap runs.
- Options for the signing owner: if the credentials may still be active, revoke or rotate them, keep signing material outside Git, and use runner secrets for any future signed build. If confirmed inactive/test-only, document that determination and use a clean build profile going forward. Neither choice expunges published history. A history purge is a separate owner decision and is prohibited during this migration. No value has been reproduced here.
- Only the orchestra push request is permitted for publication. No request has been created. Source and target equality and final handoff are still pending.

## Superseding continuation checkpoint: 2026-11-27

The unified directive at `D:/MyNewProjects/_orchestra/qfli-unified-migration.md` was read in full, including the user approval dated 2026-11-27 09:35. All migration plans are approved. The earlier no-commit/no-profile-edit dispatch above is historical and no longer blocks the authorized migration work. Publication still requires safe reviewed source, clean main, and the orchestra push gate. No direct push or history rewrite is permitted.

- p2 helper/test/lock delivery is frozen. p1 independently matched all four delivery hashes. p4 marks R1/R2/R7/R8 statically resolved; hosted fixtures have not run.
- p3 workflow/native delivery is frozen PARTIAL. p4 matched all 16 manifest hashes. ARMv7 still fails the upstream 64-bit guard and blocks default all. Non-Android intermediate collection remains incomplete.
- p6 policy and exact preservation-note exception passed static review; R9 is resolved. The 28 raw deletions and curated narrative remain pending commit.
- The original OHOS profile was privately copied and SHA-256 verified. p6 now owns portable unsigned current-source sanitization and its disposition note. Rotation and historical secret removal remain separate owner decisions.
- p3 owns only native/CI.md documentation alignment in this continuation. p2 owns only publication-inventory.md safety inventory. p4 owns integration-review.md. p1 owns task/spec/status updates and eventual reviewed commit/gate request.
- Core w63:p1 confirms no final migration SHA. The tested baseline remains 476a30acee21dc486ee2849dd8064a7be665e4d5, core-check 45689025146 success. Do not mark migrationFinal true.
- No local product execution, artifact/input download, WSL startup or deletion is authorized. Remaining checks run on GitHub after gate publication. A truthful partial source publication does not establish six-platform migration acceptance.
## Pre-publication source checkpoint

- Private capture preservation now covers 30 tracked paths. The final two are raw test stdout and an empty emulator error capture. Curated TXT/JSON progress is retained; publication-inventory.md records content-based classifications.
- P6's unsigned profile and six minimally redacted narratives are frozen. The seventh narrative was a source-reference false positive and remains unchanged. The original profile and all seven narrative originals are preserved privately. Final disposition note hash: 4316d475cf5ffc79ec8d86a246e68e46402b0a9342e49ea4822a4fa168c61a94. Current-tree sanitization does not remove historical exposure or rotate credentials.
- P3 documentation is refrozen at 14:25 +08:00. native/CI.md SHA-256 a8c93135a1da6c69a3d4b3b8f88f28e68d96def8bd81c80827426ddedf615137; workflow-doc-delivery.md SHA-256 93d53f4cac7cb6bdb1bb368a22fc4bb06c743b2af4c204552bc7a315033bd3f1. P4 independently matched both. Product source hashes remain frozen.
- P4 recovered through /compact and continues bounded final source-publication review. P2 content inventory covers all visible candidate text plus the 28 newly exposed Trellis Python sources for publication safety only, not runtime correctness.
- Latest live GitHub main is still 77ccdd1913ea6992b482cb37726e24ad76d6ecec; only one GitHub head exists. Latest successful cloud run remains bootstrap 45816028439. No current implementation execution is claimed.
- Target w6B:p1 acknowledged the checkpoint and keeps E:/MyNewProjects/QFLIProjects/qflistudio-sql untouched pending final handoff. Full acceptance still requires final core, resolved ARMv7 scope/port, non-Android intermediates, hosted builds and source/target equality.
## Reviewed local commit sequence

The 25 frozen product/CI/config files are committed on main at 4c31e0a9c4aebdc9df7d4eb6286b35ff7e84d0ca. P2's final publication inventory hash is 05fcbe706c9572f12a27d619878f8dd629e5f0a148ef3c49bc585f363684869b. P4's frozen closeout accepts a bounded static publication-safe PARTIAL source checkpoint with no further concrete blocker in the reviewed scopes. Six-platform/product acceptance remains NOT MET. The remaining progress/policy/preservation batch is staged separately; its staged whitespace check found only two inherited skill-doc whitespace defects and a planning-document EOF blank line, which are being corrected before commit. No product source or validated delivery contract is changed by that formatting correction.
