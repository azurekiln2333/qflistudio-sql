# SQL branch disposition

2026-11-27, Git repository azurekiln2333/qflistudio-sql. These records identify the bootstrap point, not a finished migration.

| Ref | Observed tip | Disposition |
| --- | --- | --- |
| GitHub main / origin/main | `77ccdd1913ea6992b482cb37726e24ad76d6ecec` | Only live GitHub head. Verified directly by ls-remote. Its tree is `3651cb87363929a1fc09cd6003e95d45b37c92ee`. |
| Local main | `7d80a068d4b88acf9dd00b0025cb052df4ecbeb0` before reconciliation | Verified ancestor. Fast-forwarded the unoccupied local main to the full GitHub SHA above without switching or altering the active worker checkout. |
| Local chore/sql-github-migration-20261126 | `77ccdd1913ea6992b482cb37726e24ad76d6ecec` | No unique commits at this checkpoint. Dirty source/CI/Trellis changes are still under review. Keep the ref and checkout while peers are editing. No published migration commit. |
| CNB main | `7890d283148daebe1a132979317f1eb161d244a0` | Previously verified ancestor of GitHub main; no unique work. No push or deletion. |
| Gitee main | `7890d283148daebe1a132979317f1eb161d244a0` | Same ancestor; no unique work, push or deletion. |
| GitCode main | `7890d283148daebe1a132979317f1eb161d244a0` | Same ancestor; no unique work, push or deletion. |
| GitLab main | `7890d283148daebe1a132979317f1eb161d244a0` | Same ancestor; no unique work, push or deletion. |

origin/HEAD is symbolic, not an additional branch. Source and target each have one fetch URL and one push URL; all four URL observations name the same GitHub repository. Target main was clean at `7d80a068d4b88acf9dd00b0025cb052df4ecbeb0`, tree `ec525efd57bbf751778fcd0e37bff52ce585097a`. No target pull or final handoff has taken place.

The detached checkpoint and workspace HEADs are ancestors, but their dirty trees are distinct from the refs. The path-by-path inventory is in `preservation-audit.md`; both original directories are retained.
## Approved source integration checkpoint

On 2026-11-27 the source checkout switched safely from the migration branch to main while both refs pointed at 77ccdd1913ea6992b482cb37726e24ad76d6ecec. Reviewed product/CI files were committed on main as 4c31e0a9c4aebdc9df7d4eb6286b35ff7e84d0ca. The migration ref retains the bootstrap tip and has no unique commits relative to main. No ref was deleted or rewritten. The subsequent progress/preservation commit is a descendant on main; GitHub publication is gate-only. This source checkpoint is not final six-platform or core acceptance.
