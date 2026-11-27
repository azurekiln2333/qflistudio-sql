# Migration widget-suite continuation

## Accepted scope (2026-11-27)

The user directed this continuation to follow
`D:/MyNewProjects/_orchestra/decisions/core-last.md` and
`D:/MyNewProjects/_orchestra/decisions/qflistudio-sql.md` in full.
These decisions supersede earlier task wording that made final core or Oracle
ARMv7 mandatory migration blockers. Keep core pinned to
`476a30acee21dc486ee2849dd8064a7be665e4d5`, with `migrationFinal=false`.
The final core bump and upstream ARMv7 limitation are explicit follow-ups.
Do not remove the upstream guard or silently remove product targets.
Signing, installation, device acceptance and full Linux closure are follow-ups.

## Concrete repair and evidence

Published SQL source and the clean target equal
`d6362da46f551ccbda188564d42784f2b9203a51`, tree
`3a1dd8a4f0d6a916cbf6199aed747301584e396a`.
Gate PASS checked_at is 2026-11-27 16:54:44 +08:00.
Cloud run `45969357997`, job `140405767872`, passed dependency resolution and
analysis, then failed the complete widget suite. Prior filtered excerpts
disagree about exact attribution; recover each actual exception/test block
before asserting causes. Never equate an interleaved progress label with the
test named by an exception's final description.

P2 owns MySQL sharing diagnosis and narrowly necessary repairs in
`test/mysql_sharing_card_test.dart`, `lib/mysql_sharing_card.dart`,
`lib/mysql_sharing_controller.dart`, and `research/widget-sharing-fix.md`.
P6 owns SQL shared-core integration fixture diagnosis and narrowly necessary
repairs in `test/sql_shared_core_integration_test.dart` and
`research/widget-integration-fix.md`. Additional product paths need coordinator
allocation to avoid concurrent writes. Neither owner may change shared core,
dependency pins, workflows, skips, or assertion strength to conceal failures.
P1 additionally allocated `lib/sqlite_ffi.dart` to P6 after confirming the
unconditional fixture lacked a real backend. Only make execute/freeResult
symbol resolution lazy. The widget fixture explicitly injects a real host
SQLite prepare engine through a scoped profile, preflights its availability,
and restores the prior profile on failure. No global test-library override,
automatic production fallback, mock grammar engine or relaxed diagnostics.
P3 owns bounded log/API observation and `research/widget-hosted-failures.md`.
P4 owns independent static review in `research/widget-repair-review.md`.
P1 owns task/spec/status records, commit, push gate, cloud follow-up and target
handoff. All Pi prompts remain ASCII English.

No local product execution, analyzer, import, test, dependency resolution,
SDK/artifact download or build is authorized. Read source and Git metadata;
read GitHub logs as text. Freeze exact changed paths and hashes for review.
After review, commit through the existing gate, require complete hosted tests,
then verify clean source/target equality and handover acknowledgement.
