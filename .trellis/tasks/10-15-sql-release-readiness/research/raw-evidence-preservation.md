# Raw evidence preservation

On 2026-11-27 the SQL migration coordinator preserved 26 tracked raw log files, device-window-request.txt and android-release-run.png outside the source tree. These are the 28 paths reviewed by the migration checker in the 11-26-github-canonical-sync integration review. Each file was moved without alteration, and its SHA-256 after the move matched the source hash. No historical commit was rewritten.

A subsequent content inventory identified curriculum-flutter-tests.txt as raw local test stdout. It was also moved privately and SHA-256 verified, bringing this directory's preserved capture count to 29. Authored TXT/JSON notes and curated inspection/hash reports remain versioned unless a separate content finding requires preservation or redaction.

The empty generated emulator-5582.log.err capture was subsequently preserved the same way. The final capture count is 30. Zero-byte output is still generated data; its removal does not remove a test conclusion.

The local preservation location is D:/MyNewProjects/_migration-backup/qflistudio-sql-20261127/source/.trellis/tasks/10-15-sql-release-readiness/research/. The private tracked-capture-moves.jsonl at that backup root records the verified inventory. This local backup is not part of a GitHub clone and is not an independent off-device backup.

The dated conclusions remain in android-final-report.md, android-release-result.md, platform-report.md, curriculum-report.md, terminal-offline-report.md, ui-report.md, final-quality-review.md and blocker-report.md. Older notes may name the raw files: those references now identify preserved historical evidence, not files that a new checkout will contain. Their historical results do not validate the current migration code.

Current validation must come from GitHub-hosted Actions with the source revision, workflow run, producer job, digest and signing/installability limitations recorded. Raw device captures are excluded from future source commits. The original OHOS profile is separately preserved; current-source sanitization is recorded in the migration task's signing-source-disposition.md. Credential rotation and historical removal are not implied.
