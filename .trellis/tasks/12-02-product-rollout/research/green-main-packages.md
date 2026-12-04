# Merge-main package evidence - 2026-12-04

## Result and acceptance boundary

Actual PR #1 merge fdca11a9a15b6ce2320cb863722be6fcccca4e53 passed
Application packages, Cloud validation and standalone Mobile native builds.
Application attempt 1 completed all 16 jobs successfully and produced eight
package artifacts containing nine inspected package files.

This record accepts that immutable merge checkpoint. At later documentation
commit eababf9bf88f071b4b7e406519df134f146d44f1, application run 47368023921
first failed in job 145164937420, Fresh native inputs / Corresponding native
source inputs, step 3 Download and verify sources. At
2026-12-04T15:47:40.0102483Z, curl returned `(56) Recv failure: Connection reset
by peer`. The observed aggregate was queued with other producers pending.
Cloud run 47368023920 at that same commit completed successfully on attempt 1.
Final rollout closeout still requires successful workflows and package
evidence for the final current main SHA.

## Immutable identity

| Identity | Value |
| --- | --- |
| Repository | azurekiln2333/qflistudio-sql |
| Main API head, actual checkout and receipt source | fdca11a9a15b6ce2320cb863722be6fcccca4e53 |
| Shared core checkout and receipt | 8e031313ffc8d531c5a6b4d131f721f35da04c86 |
| Application workflow | .github/workflows/app-build.yml |
| Application event / branch / run / attempt | push / main / 47292709192 / 1 |
| Complete package evidence collected at | 2026-12-04T15:17:58.441954+00:00 |

Each application checkout and core checkout independently matches its
QFLI_PACKAGE_RECEIPT. Every receipt binds the source, core, artifact, platform,
run and attempt above. This main source differs from PR head 96b296d... and
its tested synthetic merge fc5726d..., recorded in [PR evidence](green-pr-packages.md).

## Workflow conclusions and selected jobs

All three runs use exact main source fdca11a9a15b6ce2320cb863722be6fcccca4e53
and attempt 1. API review confirmed the Cloud and Native results below.

| Workflow | Run | Event | Conclusion |
| --- | --- | --- | --- |
| Application packages | [47292709192](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192) | push | completed/success, 16 successful jobs |
| Cloud validation and input resolution | [47292709222](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709222) | push | completed/success, four selected jobs successful |
| Mobile native builds | [47352273237](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47352273237) | workflow_dispatch, target=all | completed/success, six successful jobs |

Cloud job conclusions:

| Job | Job ID | Conclusion |
| --- | --- | --- |
| Platform helper contracts (windows-latest) | 144904705788 | success |
| Platform helper contracts (macos-latest) | 144904706303 | success |
| Workflow lint and Python contracts | 144904706306 | success |
| Flutter analysis and tests (hosted Linux) | 144905114748 | success |
| Resolve missing input hashes (cloud only) | 144904708481 | skipped, intentionally unselected for push |

The optional Cloud resolver skip does not replace the required shared-lock
resolver in the successful application graph.

Standalone Native job conclusions were all completed/success; its run API
was updated at 2026-12-04T15:31:29Z:

| Job | Job ID |
| --- | --- |
| iOS SQLite native package | 145107537820 |
| Android native (arm64-v8a) | 145107538209 |
| Corresponding native source inputs | 145107538357 |
| Android native (x86_64) | 145107538480 |
| OHOS native (arm64) | 145107538546 |
| Native provenance handoff | 145154899936 |

## Eight successful application jobs

Every job is completed/success in application run 47292709192, attempt 1.
Its source/core checkout, inspection, finalization and package upload steps
succeeded. All times below are UTC.

| Target | Job ID | Completed at | Receipt emitted at |
| --- | --- | --- | --- |
| android arm64-v8a | [144926918606](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918606) | 2026-12-04T08:47:46Z | 2026-12-04T08:47:37.3391827Z |
| android x86_64 | [144926918619](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918619) | 2026-12-04T08:48:19Z | 2026-12-04T08:48:14.2575930Z |
| ios arm64 | [144926918718](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918718) | 2026-12-04T09:21:13Z | 2026-12-04T09:20:58.2430990Z |
| ohos arm64 | [144926918686](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918686) | 2026-12-04T08:44:50Z | 2026-12-04T08:44:44.4366157Z |
| linux x64 | [144926918665](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918665) | 2026-12-04T08:43:11Z | 2026-12-04T08:43:00.6991536Z |
| windows x64 | [144926918579](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918579) | 2026-12-04T08:47:25Z | 2026-12-04T08:47:12.3086967Z |
| macos arm64 | [144926918825](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918825) | 2026-12-04T09:48:28Z | 2026-12-04T09:48:14.9286830Z |
| macos x64 | [144926918722](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/job/144926918722) | 2026-12-04T08:52:36Z | 2026-12-04T08:52:01.2122190Z |

## Nine package files

Paths are relative to the application artifact root. These sizes and SHA-256
values describe the package files recorded by the hosted finalizer.

| Artifact | Package path | Bytes | Package SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | `packages/QFLISQLab-1.0.0-android-arm64-v8a.apk` | 46132859 | `723cdec4235d145fc0749181e328d0e09ff8b1b7ab5afe0a3d6b81ac5c2b6b34` |
| app-android-x86_64 | `packages/QFLISQLab-1.0.0-android-x86_64.apk` | 46663505 | `eec0b9b4ade13d4a6b566d8ebb6890362266a1b6260a35ef3101facdf4b76619` |
| app-ios-arm64 | `packages/QFLISQLab-1.0.0-ios-arm64-unsigned.xcarchive.zip` | 54518232 | `dd8461eb65711435c8324f088812bc13c6c98f0d39e82b020b1c0b7e8fecc835` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.hap` | 196625314 | `c610a8fdde0e4c12a2f54c00b91ff54d7d116fa2693907208744ee0d6a0a1e12` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.app` | 70584944 | `cb9beec7b4141bbd5f190e244b56deba254c6d7d91f9fcd8b993f4ca3e4528a2` |
| app-linux-x64 | `packages/QFLISQLab-1.0.0-linux-x64.deb` | 98113374 | `bdea992a709e6f3b1e39e32b83d91ac31b04c5f89cd77bc0e4ca9684618516cf` |
| app-windows-x64 | `packages/QFLISQLab-1.0.0-windows-x64-setup.exe` | 73581991 | `f7c1c8a43a318d03b60972a7569b6f644d1e0a46cdef66fa015b8d5ef1826a84` |
| app-macos-arm64 | `packages/QFLISQLab-1.0.0-macos-arm64.dmg` | 82306196 | `42cebeb0f173424f62b199a4bc91b921d062e23571344e6901d9ee7d04644a65` |
| app-macos-x64 | `packages/QFLISQLab-1.0.0-macos-x64.dmg` | 86487548 | `76fe33fd28b44f0fec8d04d54e8764da56d5c7de0fda4d1ea6238a00b8a5b43b` |

## Eight uploaded artifact archives

These values describe the outer GitHub artifact archives. They are separate
from the package-file hashes and sizes above. Each successful package-upload
log reports the same artifact name, ID, archive size and archive digest as
both the run artifact list and individual artifact API record.

| Artifact | Artifact ID | Archive bytes | Archive SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | [15823951584](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15823951584) | 46280037 | `06cd43a76744008322c777156f78e9dc66b111320d98ed347510aa716f697816` |
| app-android-x86_64 | [15824555749](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15824555749) | 46812640 | `9d6b45d99054f4ec15c11f21898b96fa910f5875e1abf754fee392287ba26f1a` |
| app-ios-arm64 | [15826022227](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15826022227) | 54671964 | `01448943ae877fc32a871ceb3106413bac33065d50ed1d8595c92c536ed83be7` |
| app-ohos-arm64 | [15824107825](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15824107825) | 267368289 | `2df905187da5f673712837d7ff0df2e1be9dbefd97ef1502dbb0fe7273471953` |
| app-linux-x64 | [15824345191](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15824345191) | 98270442 | `d86b4d3e7380b41dc82095ca395a4a18da233ff3dbd8b266d4ac98bbe591ca38` |
| app-windows-x64 | [15824545533](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15824545533) | 73759119 | `e03d71334e57309e54e1e079478b47e9679f4022bee179b34b1ba582840ec772` |
| app-macos-arm64 | [15828128580](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15828128580) | 82563551 | `634f820680a0c06fc2031d5f4734d071645c87c5caf7284b4880c494e64ee419` |
| app-macos-x64 | [15824189283](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47292709192/artifacts/15824189283) | 86737380 | `c3dfd4ebef35deb997dbe6da539b494b37a214e43281befed7f9701283bb46b7` |

Artifact creation falls within its successful job interval. Each API record
binds run 47292709192, branch main and full source fdca11a... above.
Expiry and expired describe the recorded API observation.

| Artifact | Created at | Expires at | Expired at read | Upload succeeded at |
| --- | --- | --- | --- | --- |
| app-android-arm64-v8a | 2026-12-04T08:47:39Z | 2026-12-18T08:47:37Z | false | 2026-12-04T08:47:40.1678837Z |
| app-android-x86_64 | 2026-12-04T08:48:15Z | 2026-12-18T08:48:14Z | false | 2026-12-04T08:48:15.5655009Z |
| app-ios-arm64 | 2026-12-04T09:21:04Z | 2026-12-18T09:20:58Z | false | 2026-12-04T09:21:04.1450460Z |
| app-ohos-arm64 | 2026-12-04T08:44:46Z | 2026-12-18T08:44:44Z | false | 2026-12-04T08:44:46.6037418Z |
| app-linux-x64 | 2026-12-04T08:43:02Z | 2026-12-18T08:43:00Z | false | 2026-12-04T08:43:02.8705778Z |
| app-windows-x64 | 2026-12-04T08:47:13Z | 2026-12-18T08:47:12Z | false | 2026-12-04T08:47:14.0295560Z |
| app-macos-arm64 | 2026-12-04T09:48:18Z | 2026-12-18T09:48:15Z | false | 2026-12-04T09:48:17.9483550Z |
| app-macos-x64 | 2026-12-04T08:52:12Z | 2026-12-18T08:52:02Z | false | 2026-12-04T08:52:12.6718290Z |

## Receipt and upload binding

The attempt-specific job API, timestamped checkout/receipt/package-upload
log events, run artifact list and individual artifact APIs form eight complete
bindings. Package upload digests come from the upload logs and match API
digests. API values were not substituted for missing upload events.

The complete normalized collection merge-main-collected.json supersedes
the earlier partial merge-main collections with transport or parser gaps.
Its summary records eight fully bound successful jobs, nine package files
and no global or per-job gaps. These tables preserve the immutable values.

## Branch and worktree closeout

On 2026-12-04 at 15:57 UTC, the final branch inventory contained only main,
origin/main and symbolic origin/HEAD. The open-PR query returned an empty list.
Before removing feat/product-rollout locally and remotely,
`git merge-base --is-ancestor feat/product-rollout main` returned exit 0.
The deleted feature tip was 96b296d8203ae3283c65607efe7bbec3322f8f53,
preserved through merged PR #1 and main merge fdca11a9a15b6ce2320cb863722be6fcccca4e53.

The three detached temporary worktrees remain in E:/MyNewProjects/Temp/ARecyclerBin/.
The primary worktree E:/MyNewProjects/QFLIProjects/qflistudio-sql remains in place.
User icon/ content is preserved. These checks close the branch/PR inventory
gate; they do not establish current-main workflow acceptance.

## Delivery boundaries

Android release APKs retain the testing debug signature and application ID
com.azurekiln.qfli.sqlab. OHOS HAP and APP remain unsigned and retain
com.azurekiln.qfli.sql. iOS delivers an unsigned .xcarchive.zip.
The descriptor selects app-android-* APKs and app-ohos-arm64 HAP/APP
under packages/; logs-* artifacts remain outside those families.

This evidence establishes hosted packaging, inspection, checksums and uploads.
It does not establish production signing, installation or device acceptance.
Package bytes were not downloaded for local execution or rehashing.
