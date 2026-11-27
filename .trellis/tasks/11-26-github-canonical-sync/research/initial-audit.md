# Initial Audit Evidence

Date: 2026-11-26

## Repository and target roots

- Source: `D:\MyNewProjects\qfli_sql`.
- Handoff root: `E:\MyNewProjects\QFLIProjects`.
- The handoff root contains 13 independent Git repositories, including `qflistudio-sql`.
- `E:\MyNewProjects\QFLIProject` does not exist.
- The target SQL clone has only the GitHub `origin`, branch `main`, commit `7d80a06`, and a clean status.

## Source Git state

- Local branch: `main`.
- Fetched remote branch: `origin/main`.
- Local `main` is 14 commits ahead of `origin/main` and has no behind count.
- `origin` has a CNB fetch URL and five push URLs. GitHub is one push URL among them.
- GitHub currently advertises only `refs/heads/main` at `7d80a068d4b88acf9dd00b0025cb052df4ecbeb0`.

## Dirty and generated state

- The working tree has intentional SQL, CI, native, documentation, and Trellis changes mixed with untracked diagnostic and generated files.
- The local `build/` directory is approximately 10.5 GiB.
- Large output groups include `mysql-port`, `ohos-audit`, `app`, `ohos`, `native-ci-runs`, and platform release/debug directories.
- `.gitignore` excludes `**/build/`, Flutter state, OHOS generated directories, native build output, and common caches.
- Two base64-like temporary marker files and `research/tmp-status.txt` are untracked. They require classification before staging.
- `tool/ci/app_inputs.lock.json` is untracked and is a source-bound CI input manifest. It must be reviewed before staging.

## CI evidence

- `.github/workflows/native-build.yml` covers Android, OHOS, and iOS native packages and uploads packages and logs.
- `.github/workflows/app-build.yml` declares Android, iOS, OHOS, Linux, Windows, and macOS application packages and uploads packages and logs.
- Both workflows currently trigger on temporary `ci/*` push branches plus manual dispatch.
- `app-build.yml` calls `tool/ci/app_build.py` and discovers `tool/ci/test_app_build.py`, but those files were not present in the current working tree scan.
- `app-build.yml` checks out the shared core into `qfli_studio_core`, matching the Dart package and sibling path. The target product-line folder uses `qflistudio-core`, so the checkout layout must be documented and kept explicit.
- The app workflow pins shared core commit `573d1b6eecf1c2b392ad753264a5a09f62f8335e`. The core owner says the final migration SHA is not ready; `ee83f1c0d72708547d0692e6cd05498d3539ce02` is only a baseline.

## WSL evidence

WSL lists five stopped distributions: `Ubuntu`, `qfli-terminal-test`, `qfli-terminal-al3-clean`, `qfli-terminal-al3-test`, and `qfli-java-build`. Deletion is deferred until cross-product preservation sign-off.
