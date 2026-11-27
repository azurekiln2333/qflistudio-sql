# SQL source cleanup and rollback

Source: `D:/MyNewProjects/qfli_sql`. Target: `E:/MyNewProjects/QFLIProjects/qflistudio-sql`. The target receives only GitHub content. The external backup is local to D: and cannot substitute for GitHub source or for a separately protected database backup.

## Already moved on 2026-11-27

50 source paths were renamed on the same volume under `D:/MyNewProjects/_migration-backup/qflistudio-sql-20261127/source/`. The corresponding source path no longer existed and the destination existed after each move. No tracked files were included in these 50 moves. The private `source-moves.jsonl` records both the planned and verified entries. Do not publish it.

Groups: the 19 root Flutter crash logs, two historical test marker files, a stale Git status export, both platforms' local.properties files, Flutter's local dependency metadata, .dart_tool, Android Gradle caches and build output, selected build/app/plugin/test/asset directories, Flutter platform ephemeral directories, and selected native and OHOS build/cache directories. The move protects the originals; it does not free space on D:.

To recover a misplaced entry, stop consumers of that path. Look up its verified record. Check that both paths resolve to the recorded roots, that the backup exists, and that the original path is absent. Restore only that item to its original relative path using a same-volume move. Never overwrite a new file.

## Retain until separately verified

An additional 28 reviewed tracked raw-evidence files were moved, not deleted: 26 release-readiness logs, one device request TXT and one screenshot. Each destination SHA-256 equals its original. `tracked-capture-moves.jsonl` is private backup evidence. The current-source removal was published in checkpoint `e848a5da8e18253fa4b93ad6586cffd83a7311e9`; the corresponding dated conclusions and a preservation note remain in Trellis. Published history was not rewritten.

The final content inventory added curriculum-flutter-tests.txt (raw test stdout) and emulator-5582.log.err (empty generated capture), both from the same research directory. Both moves were SHA-256 verified. The final tracked-capture preservation count is 30. The original OHOS profile and seven narrowly redacted signing/device narratives are separately preserved under `signing/`; see signing-source-disposition.md for the exact inventory. No private backup is part of the GitHub clone.

- Keep `build/mysql-port` in place. Its earlier inventory measured 3,451,153,808 bytes. The database backups, inspection copy, runtime capsules, key material and helper sources need different owners and preservation decisions. Never archive this tree to GitHub. Do not treat a same-disk rename as a tested database backup.
- Keep the rest of `build/` in place pending inspection. In particular, local helper scripts, a SQL patch and evidence coexist with rebuildable outputs. Port any unique source into reviewed source paths before retiring originals.
- Keep both detached review worktrees intact. See `preservation-audit.md`. An ancestor commit does not establish that its uncommitted changes are safe to discard.
- Keep active Trellis identity/runtime, agent sessions, and any signing material local. A history change or credential rotation requires the user's separate decision. Do not put values in migration notes.
- WSL inventory on 2026-11-27: Ubuntu, qfli-terminal-test, qfli-terminal-al3-clean, qfli-terminal-al3-test and qfli-java-build. All five were stopped and use WSL 2. No distribution was started, exported, unregistered or deleted.

## Before reclaiming space

First match source main, GitHub main and the target by commit and tree, verify both status outputs and check GitHub Actions packages. Have the relevant owners release each remaining path. Only confirmed regenerated build caches from the manifest are candidates for later deletion. Database backups, signing material, unique sources, worktrees and WSL distributions are excluded. No deletion was performed.
