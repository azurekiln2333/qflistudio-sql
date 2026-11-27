# Gate publication and clone comparison

Checkpoint date: 2026-11-27. This record proves the published source checkpoint and Git clone equality; it does not assert six-platform product acceptance.

## Published checkpoint

- Source: `D:/MyNewProjects/qfli_sql`, branch `main`.
- Target: `E:/MyNewProjects/QFLIProjects/qflistudio-sql`, branch `main`.
- GitHub: `azurekiln2333/qflistudio-sql`.
- Gate commit: `e848a5da8e18253fa4b93ad6586cffd83a7311e9`.
- Tree: `af1e65da9d2e0718401267b170f611863d31955a`.
- Gate checked at 2026-11-27 14:55:35: `ok=true`, push exit 0, no problems or warnings. Direct source pushes were not used.
- Source fetch and live GitHub head match that commit. Only `main` exists remotely. No local branch contains unique unmerged commits.

## Target acknowledgement and independent comparison

Herdr `w6B:p1` performed only the authorized Git inspection and `pull --ff-only`, advancing from `7d80a068d4b88acf9dd00b0025cb052df4ecbeb0`. It reported exact HEAD/tree equality, branch main, upstream `main...origin/main`, and an empty working-tree status. P1 independently read target HEAD/tree/status and both remote URLs and confirmed the same values.

Both fetch and push URLs are `https://github.com/azurekiln2333/qflistudio-sql.git`. At this checkpoint both source and target status outputs are empty. Ignored local backups/build data are intentionally outside the source tree contract and are not copied to the target. The committed repo AGENTS cloud-only policy is part of the equal tree.

Target acknowledgement: "Git-only refresh completed. Target main fast-forwarded from 7d80a068 to e848a5da8e18253fa4b93ad6586cffd83a7311e9. Verified HEAD=e848a5da8e18253fa4b93ad6586cffd83a7311e9, tree=af1e65da9d2e0718401267b170f611863d31955a, branch=main, upstream status=main...origin/main, worktree clean=True."

## Required follow-up

Cloud validation `45955013018` failed one of 58 Python fixtures: unsupported Flutter asset declaration surfaced ValueError while the boundary expected RuntimeError. Python compilation and shell syntax passed; actionlint and Flutter checks were skipped. P2 owns the narrow repair; p4 reviews it. No local product execution is permitted. A repaired source commit requires another gate request and target fast-forward before equality can be claimed for the new HEAD.

Application run `45955013234` is a real current-checkpoint run. Its iOS native and exact-source evidence jobs succeeded at first inspection; other native jobs were running. See hosted-checkpoint.md for dated producer and artifact evidence. Native intermediate success is not an installer or device pass. ARMv7 upstream 64-bit refusal, final core SHA, non-Android intermediates and signing/installability remain open acceptance gates.

## Coordinator follow-up: ARMv7 failure confirmed

After the frozen observer snapshot, p1 read job `140359457747` log output through the GitHub jobs API with a 25-second process timeout. No artifact was saved or downloaded. At `2026-11-27T07:03:08Z`, CMake reported `CMakeLists.txt:686 (MESSAGE): MySQL supports only 64-bit platforms.` The step exited 1. The real hosted failure therefore confirms the documented upstream ARMv7 design blocker. The 64-bit guard remains intact; a separate reviewed port or explicit product-scope decision is required.

Core owner reconfirmed that no final migration SHA is available. The lock remains at the qualified tested baseline `476a30acee21dc486ee2849dd8064a7be665e4d5`.
