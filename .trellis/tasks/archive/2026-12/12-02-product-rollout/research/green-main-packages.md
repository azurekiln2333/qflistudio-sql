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

## Accepted source 58a2251 - 2026-12-04

Main source 58a2251ea253c16e93dd006b07cb8badf5a10ad8 is an accepted immutable
checkpoint. Application, Cloud and standalone Native validation succeeded for
that exact source. Its eight application jobs provide complete checkout,
receipt, upload-log and artifact-API bindings for nine package files.
The branch/PR inventory gate is also complete, as recorded above at 15:57 UTC.
The fdca11a tables and historical failures above remain unchanged evidence for
their own revisions. This section does not relabel them as 58a2251 evidence.

### Accepted-source identity and collection

| Identity | Value |
| --- | --- |
| Repository | azurekiln2333/qflistudio-sql |
| Main API head, all eight actual application checkouts and receipt source | 58a2251ea253c16e93dd006b07cb8badf5a10ad8 |
| All eight actual core checkouts and receipt core | 8e031313ffc8d531c5a6b4d131f721f35da04c86 |
| Application workflow | .github/workflows/app-build.yml |
| Application event / branch / run / attempt | push / main / 47373126481 / 1 |
| Application run created / updated | 2026-12-04T16:11:22Z / 2026-12-04T19:25:28Z |
| Collector observation started | 2026-12-04T19:50:42.239200+00:00 |
| Collector observation finished | 2026-12-04T19:50:57.378434+00:00 |
| Package version across all eight jobs | 1.0.0 |
| Normalized collection | E:/MyNewProjects/Temp/qflistudio-sql-rollout-closeout-20261204/final-source-collected.json |

The collector exited 0 with collectionStatus=complete, fullyBoundJobs=8/8,
observedValidShapeReceiptJobs=8, observedPackageFiles=9/9 and
successfulJobApiRecords=8. Global gaps, every per-job gaps array and
collectionDiagnostics are all empty. No matrix job remained queued.

Collection used 12 read-only metadata/log GETs, including exactly one attempt
log archive GET of 893793 bytes. Every read succeeded on its first request.
No single-job log fallback was needed. The archive stayed in memory and was
not extracted to disk. Only normalized JSON was saved. No build artifact bytes
were requested, downloaded or locally rehashed. These tables reuse that
collection rather than fetching the archive again.

### Accepted-source workflow conclusions

All three runs below use exact main source
58a2251ea253c16e93dd006b07cb8badf5a10ad8 and attempt 1. The application
aggregate is completed/success with 16/16 successful jobs. The package
collector independently binds the eight application matrix jobs below.
Cloud and standalone Native identities and job conclusions were independently
verified through the attempt-specific run and jobs APIs:

- `repos/azurekiln2333/qflistudio-sql/actions/runs/47394156598/attempts/1`
  and its `/jobs` endpoint.
- `repos/azurekiln2333/qflistudio-sql/actions/runs/47373240944/attempts/1`
  and its `/jobs` endpoint.

| Workflow | Run | Event / branch | Conclusion |
| --- | --- | --- | --- |
| Application packages | [47373126481](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481) | push / main | completed/success, 16/16 jobs successful |
| Cloud validation and input resolution | [47394156598](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47394156598) | workflow_dispatch / main | completed/success, four required jobs successful |
| Mobile native builds | [47373240944](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373240944) | workflow_dispatch / main | completed/success, six jobs successful |

Cloud's API update was 2026-12-04T18:11:55Z. Its four required jobs completed
successfully. All five expected rows are explicit below; the optional resolver
is skipped, not passed. No dispatch input values are inferred from job results.

| Cloud job | Job ID | Conclusion |
| --- | --- | --- |
| Workflow lint and Python contracts | 145255089991 | success |
| Platform helper contracts (macos-latest) | 145255090378 | success |
| Platform helper contracts (windows-latest) | 145255090594 | success |
| Flutter analysis and tests (hosted Linux) | 145255827265 | success |
| Resolve missing input hashes (cloud only) | 145255092581 | skipped, intentionally unselected |

The earlier Cloud 47373126222 attempt 1 at this same source failed, with
macOS job 145181036008 cancelled. That failed run is not counted as successful.
Fresh Cloud 47394156598 supplies the successful accepted-source validation.
Its optional resolver skip does not replace the required shared-lock resolver
in the successful application graph.

| Standalone Native job | Job ID | Conclusion |
| --- | --- | --- |
| OHOS native (arm64) | 145181459270 | success |
| Android native (x86_64) | 145181459755 | success |
| iOS SQLite native package | 145181459813 | success |
| Android native (arm64-v8a) | 145181460192 | success |
| Corresponding native source inputs | 145181460296 | success |
| Native provenance handoff | 145218528820 | success |

Standalone Native is separate validation. It does not replace the successful
same-run native producers, handoff or shared-lock resolver in App 47373126481.

### Eight successful upstream application jobs

Pi p2 independently read the App 47373126481 attempt-1 jobs API at
2026-12-04T19:50:33Z. These eight upstream jobs were completed/success at exact
source 58a2251ea253c16e93dd006b07cb8badf5a10ad8. Together with the eight
package jobs below, they retain the complete 16/16 successful job inventory.

| Upstream application job | Job ID | Conclusion |
| --- | --- | --- |
| Plan matrix | 145190605602 | success |
| Fresh native inputs / iOS SQLite native package | 145193720901 | success |
| Fresh native inputs / Corresponding native source inputs | 145193720979 | success |
| Fresh native inputs / Android native (x86_64) | 145193720983 | success |
| Fresh native inputs / Android native (arm64-v8a) | 145193721033 | success |
| Fresh native inputs / OHOS native (arm64) | 145193721067 | success |
| Fresh native inputs / Native provenance handoff | 145241040917 | success |
| Resolve one shared candidate lock | 145241107038 | success |

### Eight accepted-source application jobs and checkouts

Every job below is completed/success in App 47373126481 attempt 1 on a
GitHub-hosted runner. Its application checkout, pinned core checkout,
inspection, finalization and package-upload steps succeeded. All times are UTC.

| Target | Job ID | Started at | Completed at | Receipt emitted at |
| --- | --- | --- | --- | --- |
| android arm64-v8a | [145241220125](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220125) | 2026-12-04T17:44:21Z | 2026-12-04T17:54:05Z | 2026-12-04T17:53:59.7431702Z |
| android x86_64 | [145241220118](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220118) | 2026-12-04T17:44:22Z | 2026-12-04T17:51:54Z | 2026-12-04T17:51:44.1256936Z |
| ios arm64 | [145241220187](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220187) | 2026-12-04T18:42:52Z | 2026-12-04T18:47:57Z | 2026-12-04T18:47:49.8370880Z |
| ohos arm64 | [145241220116](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220116) | 2026-12-04T17:44:37Z | 2026-12-04T17:49:59Z | 2026-12-04T17:49:38.5131333Z |
| linux x64 | [145241220075](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220075) | 2026-12-04T17:44:22Z | 2026-12-04T17:49:03Z | 2026-12-04T17:48:53.1155251Z |
| windows x64 | [145241220143](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220143) | 2026-12-04T17:44:21Z | 2026-12-04T17:50:31Z | 2026-12-04T17:50:20.2957235Z |
| macos arm64 | [145241220328](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220328) | 2026-12-04T19:16:37Z | 2026-12-04T19:25:28Z | 2026-12-04T19:25:05.7617970Z |
| macos x64 | [145241220254](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/job/145241220254) | 2026-12-04T18:22:48Z | 2026-12-04T18:31:36Z | 2026-12-04T18:31:10.4870910Z |

Each application checkout printed the full accepted source
58a2251ea253c16e93dd006b07cb8badf5a10ad8. Each core checkout printed
8e031313ffc8d531c5a6b4d131f721f35da04c86. The following timestamps locate
those actual `git log -1 --format=%H` results inside their successful steps.
Every receipt independently repeats both exact commits, run 47373126481,
attempt 1 and its expected artifact/platform. No checkout identity is inferred
from an artifact name or a moving branch.

| Target | Application checkout result at | Core checkout result at |
| --- | --- | --- |
| android arm64-v8a | 2026-12-04T17:44:25.6845623Z | 2026-12-04T17:44:27.1394376Z |
| android x86_64 | 2026-12-04T17:44:33.5005109Z | 2026-12-04T17:44:34.8799097Z |
| ios arm64 | 2026-12-04T18:42:56.5066770Z | 2026-12-04T18:42:58.6864160Z |
| ohos arm64 | 2026-12-04T17:44:41.4198140Z | 2026-12-04T17:44:42.8653404Z |
| linux x64 | 2026-12-04T17:44:26.7233196Z | 2026-12-04T17:44:28.4497082Z |
| windows x64 | 2026-12-04T17:44:28.9984051Z | 2026-12-04T17:44:33.8130148Z |
| macos arm64 | 2026-12-04T19:16:43.3789480Z | 2026-12-04T19:16:46.0315260Z |
| macos x64 | 2026-12-04T18:22:58.6503890Z | 2026-12-04T18:23:02.6555410Z |

### Nine accepted-source package files

Paths are relative to each application artifact root. File sizes and SHA-256
values below come from the hosted finalizer's verified package receipt.
They are not outer artifact archive digests or locally recomputed hashes.

| Artifact | Package path | Bytes | Package SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | `packages/QFLISQLab-1.0.0-android-arm64-v8a.apk` | 46132835 | `1633ff69f6bddaa70f56108c8ca323cc9b0cb286ba6ca19607e3c4b900234473` |
| app-android-x86_64 | `packages/QFLISQLab-1.0.0-android-x86_64.apk` | 46663289 | `26c02b577d24f6a7fae10cd0652b8462649c1d47eada23b858d43da58c714119` |
| app-ios-arm64 | `packages/QFLISQLab-1.0.0-ios-arm64-unsigned.xcarchive.zip` | 54518223 | `e5774222ceb1b7cb32cee92800d30a2092153e953e273892f4277d608ed8219a` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.app` | 70580539 | `292f2b1678f2fb394c976e47c74376a0f50593ec0c7dd361d9c48c69a6d332f7` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.hap` | 196625314 | `6ceb10adb2d18209f727d04d4d06db1f10a5c5b7512cfe3fedb17fa9094bb643` |
| app-linux-x64 | `packages/QFLISQLab-1.0.0-linux-x64.deb` | 98113632 | `43b9a5a288ee3b36300c0b4bf94764a0dc1ebea8587ff84453e8df92334fa6fc` |
| app-windows-x64 | `packages/QFLISQLab-1.0.0-windows-x64-setup.exe` | 73595772 | `53a9622aebc4742a06617d2ee6f69f85cc4502984f684926c55d5857162ca31c` |
| app-macos-arm64 | `packages/QFLISQLab-1.0.0-macos-arm64.dmg` | 82447558 | `67ec288bc864f135caed70b475d5147585f6920d4e4dbed90312025f9269ab5a` |
| app-macos-x64 | `packages/QFLISQLab-1.0.0-macos-x64.dmg` | 86488809 | `4eff0996cc7768f98efe8027a9ea13879d31744a1cb546c23bb3956c5d9484d7` |

### Eight accepted-source artifact archives and upload bindings

These are the outer GitHub artifact archives, not the individual package
files. Every successful upload log reports the same artifact name, ID, archive
size and SHA-256 as both the run artifact list and individual artifact API.
All eight API records bind run 47373126481, branch main and full accepted
source 58a2251ea253c16e93dd006b07cb8badf5a10ad8.

| Artifact | Artifact ID | Archive bytes | Archive SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | [15871041205](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15871041205) | 46280586 | `7d5dfa41b97bf9b3998f3d2e1000020b193cac5738d093437e8493cd4a801ec0` |
| app-android-x86_64 | [15870288363](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15870288363) | 46810390 | `87e1ef7cd05744373ca792f15858a167284e32dc885303fea395db562151caca` |
| app-ios-arm64 | [15874739876](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15874739876) | 54672368 | `0bd1fc1ad87d0cd6303448e28b37ec09f8794e835e435f076876319849f7f4c2` |
| app-ohos-arm64 | [15870731127](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15870731127) | 267363193 | `ea3fd203eb58c3bb63c4ecbb7e8d40bb1ece73757e2daa5f16edc3507985fa00` |
| app-linux-x64 | [15869932987](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15869932987) | 98270088 | `da4c63634f2b5a3f1586929e52bafda4bf2b6cb4bacd1ff1450c7f59236d9e55` |
| app-windows-x64 | [15868979983](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15868979983) | 73772902 | `ce1743d18a474f25d661446df3ba8e608b48d4c2cd374ec3f6d7875512ec340b` |
| app-macos-arm64 | [15880870711](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15880870711) | 82696934 | `077cf22deeefc232610b9b9bb8b3094ad4aee61d19f3b7e8709aab4324809e0b` |
| app-macos-x64 | [15876286550](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47373126481/artifacts/15876286550) | 86738583 | `bea6cd37965916025e4d803dd0ff7ee23816812cfc8a0ac1eeeac099f863ea85` |

Creation falls inside each successful job interval. Expiry and expired=false
are observations from the collection window, not guarantees of future retention.
The success timestamps below are the matching upload-log events, not times
inferred from API creation metadata.

| Artifact | Created at | Expires at | Expired at read | Upload succeeded at |
| --- | --- | --- | --- | --- |
| app-android-arm64-v8a | 2026-12-04T17:54:01Z | 2026-12-18T17:53:59Z | false | 2026-12-04T17:54:01.3358834Z |
| app-android-x86_64 | 2026-12-04T17:51:47Z | 2026-12-18T17:51:44Z | false | 2026-12-04T17:51:47.3486408Z |
| app-ios-arm64 | 2026-12-04T18:47:52Z | 2026-12-18T18:47:50Z | false | 2026-12-04T18:47:51.6706640Z |
| app-ohos-arm64 | 2026-12-04T17:49:42Z | 2026-12-18T17:49:38Z | false | 2026-12-04T17:49:43.0288923Z |
| app-linux-x64 | 2026-12-04T17:48:55Z | 2026-12-18T17:48:53Z | false | 2026-12-04T17:48:56.1751570Z |
| app-windows-x64 | 2026-12-04T17:50:22Z | 2026-12-18T17:50:20Z | false | 2026-12-04T17:50:22.5578116Z |
| app-macos-arm64 | 2026-12-04T19:25:10Z | 2026-12-18T19:25:06Z | false | 2026-12-04T19:25:10.0538900Z |
| app-macos-x64 | 2026-12-04T18:31:15Z | 2026-12-18T18:31:11Z | false | 2026-12-04T18:31:15.4452410Z |

All upload start, digest, finalization, success and URL events fall inside the
corresponding successful upload step. Finalization and URL IDs equal the
artifact API ID; the URL run ID equals 47373126481. Additional matching log
event timestamps are retained below so an API digest never substitutes for a
missing upload emission.

| Artifact | Upload started at | Digest emitted at | Artifact finalized at | Artifact URL emitted at |
| --- | --- | --- | --- | --- |
| app-android-arm64-v8a | 2026-12-04T17:54:00.1433838Z | 2026-12-04T17:54:00.9398503Z | 2026-12-04T17:54:01.3357585Z | 2026-12-04T17:54:01.3363045Z |
| app-android-x86_64 | 2026-12-04T17:51:44.6790844Z | 2026-12-04T17:51:46.7244073Z | 2026-12-04T17:51:47.3485523Z | 2026-12-04T17:51:47.3489552Z |
| app-ios-arm64 | 2026-12-04T18:47:50.5484320Z | 2026-12-04T18:47:51.3178900Z | 2026-12-04T18:47:51.6705460Z | 2026-12-04T18:47:51.6719800Z |
| app-ohos-arm64 | 2026-12-04T17:49:39.0162957Z | 2026-12-04T17:49:42.4850981Z | 2026-12-04T17:49:43.0288055Z | 2026-12-04T17:49:43.0292945Z |
| app-linux-x64 | 2026-12-04T17:48:53.7104806Z | 2026-12-04T17:48:55.6518850Z | 2026-12-04T17:48:56.1750243Z | 2026-12-04T17:48:56.1756451Z |
| app-windows-x64 | 2026-12-04T17:50:20.7650038Z | 2026-12-04T17:50:22.0988847Z | 2026-12-04T17:50:22.5577249Z | 2026-12-04T17:50:22.5586663Z |
| app-macos-arm64 | 2026-12-04T19:25:06.7320790Z | 2026-12-04T19:25:09.5106230Z | 2026-12-04T19:25:10.0537230Z | 2026-12-04T19:25:10.0558800Z |
| app-macos-x64 | 2026-12-04T18:31:11.8272600Z | 2026-12-04T18:31:15.0052570Z | 2026-12-04T18:31:15.4433610Z | 2026-12-04T18:31:15.4454960Z |

### Accepted source versus final publication gate

Accepted 58a2251 closes its source-workflow gate, not the CI gate of a future
commit. The final documentation, task archive and journal publication remains
the root coordinator's responsibility. Root will publish those records, then
validate the resulting exact final HEAD through GitHub and save a read-only
GitHub seal outside the repository. That seal must identify the final HEAD,
run IDs/attempts and actual job conclusions without adding another evidence
commit merely to record the seal. No claim is made here that an unwritten or
future publication commit has already passed CI.

The completed branch cleanup above is not a pending feature-ref deletion.
Root retains final ref/PR verification with the final-HEAD seal. Preserve the
primary workspace, detached recycled worktrees, peer files and user icon/.
Only root owns commits, pushes, task archival and journal changes.

Android APKs remain debug-key signed for testing with application ID
com.azurekiln.qfli.sqlab. OHOS HAP and APP remain unsigned with bundle name
com.azurekiln.qfli.sql. iOS remains an unsigned archive; Linux and Windows
packages are unsigned. macOS applications are ad hoc signed, not notarized,
with unsigned DMGs. ARMv7 remains unsupported. Central production signing,
installation, device execution and store acceptance remain outside this
hosted packaging evidence and rollout acceptance boundary.
