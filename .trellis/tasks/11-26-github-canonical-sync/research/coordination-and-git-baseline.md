# Coordination and Git baseline

Recorded on 2026-11-26.

## Ownership

- SQL source coordinator: Herdr `w62:p1`, `D:/MyNewProjects/qfli_sql`.
- SQL target coordinator: Herdr `w6B:p1`, `E:/MyNewProjects/QFLIProjects/qflistudio-sql`. Target acknowledged no writes or pull until final source handoff.
- Core coordinator: Herdr `w63:p1`. Published tested baseline `476a30acee21dc486ee2849dd8064a7be665e4d5`, core-check run `45656065902` passed. Core migration final SHA remains pending.
- SQL parent convenience policy writer: `w62:p1` at `E:/MyNewProjects/QFLIProjects/AGENTS.md`; coordinated with core after core/app reported no existing parent owner. Per-repository versioned policies remain mandatory.
- Four SQL Pi panes use `gpt-6.1-sol`: p2 helper/tests/lock, p3 workflows/resolver/native ABI support, p4 preservation audit/check, p6 portable layout/repo policy. Communication uses Herdr only.

## Remote heads

All five explicit endpoints were accessible during read-only inspection and advertised only `refs/heads/main`.

| Endpoint | SHA |
| --- | --- |
| GitHub azurekiln2333/qflistudio-sql | 7d80a068d4b88acf9dd00b0025cb052df4ecbeb0 |
| CNB azurekiln/qflistudio-sql | 7890d283148daebe1a132979317f1eb161d244a0 |
| Gitee azurekiln/qflistudio-sql | 7890d283148daebe1a132979317f1eb161d244a0 |
| GitCode azurekiln/qflistudio-sql | 7890d283148daebe1a132979317f1eb161d244a0 |
| GitLab azurekiln-team/qflistudio-sql | 7890d283148daebe1a132979317f1eb161d244a0 |

Local HEAD equals GitHub main. The old mirror SHA is an ancestor of local HEAD; `git merge-base --is-ancestor` returned zero. The displayed 14-commit lead was against a stale CNB tracking ref, not GitHub. No remote feature branches require merging.

## Artifact evidence

Run `43937691966` failed only its iOS job. Android arm64, Android x86_64 and OHOS producer jobs passed and published valid artifacts. Run `43942332046` is the successful iOS retry. Never infer every producer result from an aggregate run conclusion.

The artifacts expire on 2026-11-30 UTC; fresh pipelines must recreate them. Repository secret-name inventory was empty. Do not invent signing credentials or claim unsigned iOS/OHOS archives are ready for device installation.

## Preservation exceptions

`build/mysql-port` is 3,451,153,808 bytes and includes production backups. Two detached worktrees have merged commit ancestry but uncommitted file differences. These paths are retained until the content-level audit finishes.

The two base64-named root files contain only paths to historical diagnostic reports. `research/tmp-status.txt` contains an obsolete status listing. Their purpose is captured here; they are not source or current progress.
