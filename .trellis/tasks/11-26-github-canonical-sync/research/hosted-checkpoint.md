# Bounded hosted evidence checkpoint

## Cutoff and scope

- Observation cutoff: **2026-11-27 07:05:36 UTC** (15:05:36 UTC+08:00).
- Repository: `azurekiln2333/qflistudio-sql`.
- Published source checkpoint: `e848a5da8e18253fa4b93ad6586cffd83a7311e9`.
- The coordinator reported gate publication. Read-only `git ls-remote --heads origin main` independently returned that full SHA. Local HEAD matched it. Gate internals were not inspected.
- Owned output: this file only. No peer files, task records, source, workflows, commits, or remote state were changed.
- This is a dated checkpoint, not a wait for native completion. Running jobs remain **pending acceptance**. No further polling is required for the source-fix publication.

## Evidence method and limits

Required task manifests, their referenced context, PRD, design, and implementation plan were read. Hosted inspection used GitHub CLI read operations only. The final bounded observation used:

```text
gh run view 45955013234 --repo azurekiln2333/qflistudio-sql --json databaseId,headSha,attempt,name,event,status,conclusion,createdAt,updatedAt,url,jobs
gh api repos/azurekiln2333/qflistudio-sql/actions/runs/45955013234/artifacts?per_page=100
```

Earlier in this inspection, the GitHub API supplied run/job/artifact metadata for both runs below. No remote job log was read. The follow-up directive narrowed the final check to the application jobs summary and artifact metadata.

No artifact archive, source archive, SDK, build input, or executable was downloaded locally. No local product test, build, dependency resolution, package inspection, workflow dispatch, cancellation, or workflow modification ran. No web research ran.

Digests below are **GitHub API-advertised artifact digests**, not locally computed hashes or verified inner package checksums. The artifact API identifies the run and source head, but does not include a producer job ID or signing result. Producer associations below use the successful upload-step metadata and timestamps observed earlier. Inner manifests, archive membership, checksums, signatures, installation, and device behavior were not inspected.

## Application run identity

| Field | Observed value |
| --- | --- |
| Run | `45955013234` |
| Name | `Application packages` |
| Workflow path | `.github/workflows/app-build.yml` |
| Event / branch | `push` / `main` |
| Attempt / run number | `1` / `1` |
| API head SHA | `e848a5da8e18253fa4b93ad6586cffd83a7311e9` |
| Created / started | `2026-11-27T06:55:37Z` |
| API updated_at | `2026-11-27T06:56:00Z` |
| Status at cutoff | **in_progress**, no aggregate conclusion |

The run's API update timestamp is not the observation time. Later job and artifact timestamps were present. API head identity is verified. Actual checked-out/build `sourceSha` was not independently read from logs or an inner manifest, so this checkpoint does not substitute API head for a verified built-source identity.

### Job snapshot

All jobs below belong to run `45955013234`, attempt `1`.

| Job ID | Exact job name | Status / conclusion | Started UTC | Completed UTC |
| --- | --- | --- | --- | --- |
| `140359352461` | Plan matrix | completed / success | 06:55:41 | 06:55:56 |
| `140359457691` | Fresh native inputs / Android native (x86_64) | **in_progress / pending** | 06:55:59 | not completed |
| `140359457724` | Fresh native inputs / iOS SQLite native package | completed / success | 06:55:59 | 06:56:58 |
| `140359457729` | Fresh native inputs / OHOS native (arm64) | **in_progress / pending** | 06:55:59 | not completed |
| `140359457734` | Fresh native inputs / Android native (arm64-v8a) | **in_progress / pending** | 06:55:59 | not completed |
| `140359457747` | Fresh native inputs / Android native (armeabi-v7a) | completed / **failure** | 06:55:59 | 07:03:15 |
| `140359457860` | Fresh native inputs / Corresponding native source inputs | completed / success | 06:56:00 | 06:56:37 |

All times in this table are on **2026-11-27**. GitHub CLI's `0001-01-01T00:00:00Z` completion sentinel for running jobs is recorded as not completed, not as a real date.

Earlier job-step metadata showed the three running native jobs inside their build steps. For ARMv7, `Build Oracle and SQLite` failed, `Audit and package` and `Upload Android native runtime` were skipped, and `Upload Android logs` succeeded. The specific failure text was not read. The known upstream 64-bit guard remains a documented blocker, but this observation does not independently attribute the failure to that guard.

Seven jobs were returned. No application packaging job or completed application installer was present in this snapshot. Native producer success is not aggregate application success.

## Application-run artifacts

The final artifact endpoint returned **four artifacts**. Each record had `expired=false`, run `45955013234`, branch `main`, repository ID `1393978774`, and head SHA `e848a5da8e18253fa4b93ad6586cffd83a7311e9`.

### 1. iOS SQLite native intermediate

- Artifact ID: `15178825276`.
- Name: `native-ios-sqlite`.
- Size: `4702289` bytes.
- Advertised digest: `sha256:eba910afc61c54798ea7161c8e9900ada1b7b131e865d68e4181972769739aed`.
- Created / updated: `2026-11-27T06:56:54Z`.
- Expires: `2026-12-11T06:56:53Z` (approximately 14-day retention).
- Associated producer: successful job `140359457724`. Its upload step ran `06:56:52Z` to `06:56:54Z`; artifact creation falls inside the job interval.
- Scope: native SQLite input/intermediate. The documented producer contract is a static XCFramework, not an iOS application or IPA installer. Archive contents and Mach-O slices were not independently inspected here.
- Signing: not established by metadata. No release signing, provisioning, application installation, device execution, or iOS MySQL support is established.

### 2. iOS producer logs artifact

- Artifact ID: `15178735733`.
- Name: `native-ios-sqlite-logs`.
- Size: `526` bytes.
- Advertised digest: `sha256:9e2711c3b60f9a6733ec2c230bf4cbdf2931a31909dbd6f45c77fd2d5f22e45e`.
- Created / updated: `2026-11-27T06:56:55Z`.
- Expires: `2026-12-11T06:56:55Z` (14-day retention).
- Associated producer: job `140359457724`; its logs-upload step ran `06:56:54Z` to `06:56:56Z`.
- Scope: diagnostic artifact only. Contents were not read. No installer or signing evidence.

### 3. Failed ARMv7 producer logs artifact

- Artifact ID: `15178213732`.
- Name: `native-android-armeabi-v7a-logs`.
- Size: `43388` bytes.
- Advertised digest: `sha256:a3485eb5640efb95a4c4eefb968e5f79802485550ce628ca45cc2972bab19bc6`.
- Created / updated: `2026-11-27T07:03:09Z`.
- Expires: `2026-12-11T07:03:08Z` (approximately 14-day retention).
- Associated producer: failed job `140359457747`; logs upload ran `07:03:08Z` to `07:03:09Z`.
- Scope: failure diagnostics only. No ARMv7 runtime artifact was listed, and the runtime-upload step was skipped. No APK, installer, or signing evidence.

### 4. Corresponding native source evidence

- Artifact ID: `15178212602`.
- Name: `native-source-inputs`.
- Size: `535070906` bytes.
- Advertised digest: `sha256:1a824609b62d7a99f7b5412587e7f6eb82846b4e5e29ad662f8621a1c9f3409d`.
- Created / updated: `2026-11-27T06:56:34Z`.
- Expires: `2026-12-11T06:56:26Z` (approximately 14-day retention).
- Associated producer: successful job `140359457860`; corresponding-source upload ran `06:56:26Z` to `06:56:34Z`.
- Scope: source/provenance evidence, not a compiled runtime or application installer. The exact allowlist, member report, inner provenance, and archive hashes were not independently inspected.
- Signing: not an application signing result.

No `app-*` installer, Android Flutter intermediate, Android runtime package, or OHOS runtime package was listed at the cutoff. Absence is limited to this observation, not a prediction of the final run.

## Cloud validation failure: separate run

Earlier API metadata in this inspection confirmed:

| Field | Observed value |
| --- | --- |
| Run / attempt / run number | `45955013018` / `1` / `3` |
| Name / workflow | Cloud validation and input resolution / `.github/workflows/cloud-validation.yml` |
| Event / head SHA | push / `e848a5da8e18253fa4b93ad6586cffd83a7311e9` |
| Created / run started | `2026-11-27T06:55:37Z` |
| Updated / outcome | `2026-11-27T06:55:56Z` / completed, **failure** |
| Failed job | `140359351802`, Workflow lint and Python contracts |
| Job interval | `2026-11-27T06:55:41Z` to `2026-11-27T06:55:55Z` |
| Failed step | Run Python CI contract tests |
| Successful preceding steps | Inspect lock and helper availability; Compile Python and check shell syntax |
| Skipped steps | Install verified actionlint; Lint every GitHub workflow; Check whitespace errors |
| Skipped jobs | `140359353756`, Resolve missing input hashes (cloud only); `140359455091`, Flutter analysis and tests (hosted Linux) |

The coordinator reported **58 tests, 1 error**, with p2 owning repairs. That count is user-supplied context, not independently verified from remote logs in this checkpoint. No claim is made that Flutter analysis/tests or workflow lint passed. A later repair requires evidence at its own immutable revision.

The cloud run had one artifact:

- Artifact ID: `15177998287`.
- Name: `cloud-validation-logs`.
- Size: `2554` bytes.
- Advertised digest: `sha256:c02656d2e5efc15e49afbc62cb73511c656804eaed053508c0b3d6ab4db9d878`.
- Created / updated: `2026-11-27T06:55:53Z`.
- Expires: `2026-12-11T06:55:51Z` (approximately 14-day retention), `expired=false`.
- Run / head SHA: `45955013018` / `e848a5da8e18253fa4b93ad6586cffd83a7311e9`.
- Associated job: `140359351802`, whose validation-log upload succeeded.
- Scope: diagnostic artifact only. No product package, installer, signing, or product acceptance result.

## Handoff decision

This source revision has successful hosted iOS-native and corresponding-source producers, one failed ARMv7 producer, three still-running native producers, and a separate failed cloud-validation run. **It does not have complete six-platform acceptance or an observed application installer.**

Freeze this evidence now. Do not wait hours for native work and do not gate the coordinator's source-fix publication on this inspection. p2 owns the reported contract-test repair. p1 owns integration/publication decisions and any later bounded evidence refresh. This observer changed only this evidence file. No workflow was dispatched, cancelled, rerun, or modified. No source edit, commit, or push was made.
