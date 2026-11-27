# Preservation audit

Read-only inventory only. No tests or product commands ran. No files outside this report were changed.

## Detached worktrees: dirty deltas to preserve

Both detached `HEAD`s are ancestors of `main` and have zero commits unique to their worktrees. Their dirty files still contain changes and must not be discarded based on ancestry. Comparison below is against current `main`, with CRLF/LF normalized.

### `qfli_sql_checkpoint_review_20261022` — `42602e37e75dff348ed4d2a453f7c8af009a4fbb`

56/66 changed or untracked files match current `main`. Exact 10 nonmatches:

- `.trellis/spec/backend/index.md`
- `.trellis/spec/backend/ohos-audit-packaging.md` (ignored in that worktree)
- `.trellis/spec/frontend/index.md`
- `.trellis/spec/frontend/sql-terminal-offline.md`
- `.trellis/spec/frontend/sql-workbench.md`
- `lib/main.dart`
- `lib/sql_tools_tab.dart`
- `tool/ohos/build_audit_hap.ps1`
- `tool/ohos/inspect_audit_hap.py`
- `tool/ohos/test_inspect_audit_hap.py`

### `qfli_sql_workspace_review_20261023` — `3bd36f1a0c5759f568d5e9eea823064b877d8bb0`

81/86 changed or untracked files match current `main`. Exact 5 nonmatches:

- `lib/sql_tools_tab.dart`
- `pubspec.lock`
- `tool/ohos/inspect_audit_hap.py`
- `tool/ohos/test_inspect_audit_hap.py`
- `pubspec_overrides.yaml` (absent from `main`; exclude as a machine-local dependency override)

**Lossless evidence proposal — not executed:** after owner review, save separate `git diff --binary <worktree-HEAD> -- <approved tracked paths>` patches under this task’s `research/`, plus equivalent no-index patches for approved untracked source/spec files. Record each source worktree, HEAD, path, and SHA-256. Exclude machine overrides, signing/local config, credentials, generated files, and any unreviewed artifacts. Keep the original worktrees untouched until each delta has an owner disposition.

## Ignored Trellis allowlist

Remove or narrowly supersede the root-ignore entries for:

- `.agents/skills/**` — the shared project skills (46 currently ignored files).
- `.trellis/.gitignore`.
- `.trellis/agents/check.md` and `.trellis/agents/implement.md`.
- `.trellis/config.yaml` — inspected; currently contains portable workflow/worker defaults, not credentials.
- `.trellis/scripts/**/*.py` — the Trellis runtime source (28 files).
- `.trellis/spec/**/*.md` — all 19 project specifications and indexes.
- `.trellis/tasks/**` — task metadata, PRDs, plans, manifests, and curated research, including the ignored bootstrap task and current task research. Do not blanket-unignore raw `*.log` or caches; retain curated summaries instead.
- `.trellis/workflow.md` and `.trellis/workspace/**/*.md` — workflow and durable journal/index records, including the currently ignored workspace root index.

Keep the nested `.trellis/.gitignore` protections for `.developer`, `.current-task`, `.runtime/`, agent/session state, temporary/update files, `__pycache__/`, and `*.pyc`. Continue excluding `.template-hashes.json` and `.version` unless they are deliberately adopted as repository-managed metadata. Do not blanket-unignore `.claude/`, `.pi/`, `.cursor/`, and other tool state directories; selectively review project-owned integrations only.

## Credential and local-config findings (key names only)

- **Tracked `ohos/build-profile.json5`:** signing entries contain `keyPassword`, `storePassword`, `certpath`, `profile`, and `storeFile` fields. The signing values are populated, and several paths are machine-absolute. Do not publish this file unchanged. Check signing material, rotate credentials if live, and use repository secrets or sanitized signing-free CI config. Existing tracked history also needs review before publication.
- Ignored `android/local.properties` and `ohos/local.properties` are local SDK configuration; keep excluded.
- A limited signature-pattern scan found no token/private-key pattern hits in the scanned tracked text files. This does not override the explicit signing-field finding above.
- Production-backup directories under `build/mysql-port` contain TLS/key-named files; their contents were not read or reported.

## Build preservation warning

`build/` is about 10.5 GiB. **Do not delete, clean, stage, or force-add `build/mysql-port` wholesale.** It is about 3.45 GB and contains source/build helpers, packaged MySQL runtimes, HAPs, preserved native snapshots, and both `prod-cold-backup-20261009` and `prod-backup-UNVERIFIED-live-20261009` database backups (each about 176 MB), plus inspection/revalidation evidence. The tracked `native-ci.md` explicitly requires preserving the runtime packages and production backups. Classify individual subpaths and obtain owner approval before any cleanup; keep database/key material out of Git.

Tracked generated-platform scaffolding includes Linux and Windows `generated_plugins.cmake` and `generated_plugin_registrant.{cc,h}`, plus `macos/Flutter/GeneratedPluginRegistrant.swift`. These are generated source/configuration, not build binaries; review ownership rather than deleting them automatically.

## Immediate bootstrap review: actionable integration blocker

Static read of `.github/workflows/cloud-validation.yml`, `tool/ci/resolve_app_inputs.py`, `tool/ci/test_resolve_app_inputs.py`, and `tool/ci/app_inputs.lock.json` found no additional standalone blocker in those four files. No tests were run.

- **Fix before relying on the application workflow:** `.github/workflows/app-build.yml` checks the shared core out as `qfli_studio_core`, but `tool/ci/app_build.py` and `pubspec.yaml` require the sibling directory `qflistudio-core` (`../qflistudio-core`). The cloud-validation workflow already uses the required directory name. Align the application workflow checkout path before its `stage`/Flutter dependency steps, or those jobs cannot resolve the pinned core.
- The checked-in input lock intentionally still needs resolver output: several archive SHA-256 values and native artifact IDs are null. Application packaging remains blocked until those inputs are resolved and reviewed; do not treat a candidate lock as a trusted replacement automatically.
