# Trellis metadata review

## Decision

The portable metadata unit is ready for the main owner to commit with the existing `.gitignore` change and `.trellis/.version`:

- `.trellis/.version` contains `0.6.17`, matching `../qflistudio-next/.trellis/.version`.
- The two existing exact-path `.gitignore` exceptions allow `.trellis/.version` through both the durable-metadata allowlist and hidden-file defense.
- `.trellis/.template-hashes.json` has schema 2 and 61 relative-path SHA-256 entries. All 61 files currently exist and match: 53 `.claude/` paths and 8 `.pi/` paths.
- Do not track `.template-hashes.json` in this repository. Its entries describe files under `.claude/` and `.pi/`, which remain intentionally ignored local platform configuration. Those paths are absent from a clean clone, so this generated local update-state file is not portable metadata for the repository.
- Keep `.template-hashes.json` ignored. Do not stage either `.claude/` or `.pi/`.
- `icon/` remains user-owned and excluded.

## Ignore change

No new ignore exceptions are needed. `.gitignore` already preserves `.trellis/.version` at both required layers. The root ignore rule excludes `.trellis/.template-hashes.json`; leave it in place because the file tracks local generated platform state, not clone-durable product content.

## Ownership and validation

No changes were made to `.gitignore` or `.trellis/.version`; both are pre-existing owner changes. The metadata paths for the main owner to handle are `.gitignore` and `.trellis/.version`. Do not stage `.trellis/.template-hashes.json`, `.claude/`, `.pi/` or `icon/`.

Validation was read-only: compared version markers; checked all 61 manifest paths and SHA-256 values; inspected Trellis generated-file guidance, safe staging rules, sibling ignore policy, and Git tracking status. No build, test, analyzer, dependency command or Git write ran.

## Peer workflow review

The current peer-owned `.github/workflows/native-build.yml` diff narrows the Android native matrix to `arm64-v8a` and `x86_64` and adds a direct `pull_request` trigger. The planned helper/resolver/test files have no current diffs in this checkout, so the broader ABI contract is not yet verifiable here.

The new `.github/release-artifacts.json` selects `app-android-*`. The unchanged baseline `.github/workflows/app-build.yml` named Android log artifacts `app-android-<abi>-logs`, which would also match and fail the central consumer's `packages/*.apk` requirement. The current working diff now renames these logs to `logs-${{ matrix.artifact }}`. The descriptor selection concern is addressed in the observed diff; hosted selector coverage and CI success remain unverified. Existing task research records the central consumer behavior and the reviewed plan's required selector fixture.

No peer-owned file was edited, staged or committed.
