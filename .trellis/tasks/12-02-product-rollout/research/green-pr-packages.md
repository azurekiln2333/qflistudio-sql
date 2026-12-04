# PR #1 package evidence — 2026-12-04

## Result and acceptance boundary

Before PR #1 merged, `gh run list` confirmed all three workflows below were
`completed/success` at exact head
`96b296d8203ae3283c65607efe7bbec3322f8f53`. Application attempt `1` produced
eight successful package jobs, eight artifacts and nine package files.

Each checkout/receipt and upload/API pair matches. This is **PR evidence**;
post-merge main requires separate validation at its exact current commit.

## Immutable identity

| Identity | Value |
| --- | --- |
| Repository | `azurekiln2333/qflistudio-sql` |
| Pull request | `#1`, `feat/product-rollout` into `main` |
| PR API head | `96b296d8203ae3283c65607efe7bbec3322f8f53` |
| Checked-out ref | `refs/remotes/pull/1/merge` |
| Actual checkout and receipt source | `fc5726d7e0c4ae251479d5dd408a15630e05c67d` |
| Base in checkout merge message | `51669f2627a718353c1accb014281cc92c49dfeb` |
| Shared core checkout and receipt | `8e031313ffc8d531c5a6b4d131f721f35da04c86` |
| Shared resolved input-lock SHA-256 | `175ee5a3575b7b9cb7918b14fbe5438c138e3c9937b1145bf3ca0c9d0f351fae` |
| Application run / attempt | `47267275176` / `1` |
| Actual PR merge commit | `fdca11a9a15b6ce2320cb863722be6fcccca4e53` |

API `head_sha` identifies PR head `96b296d…`; checkout and receipt identify
tested source `fc5726d…`; actual merge is `fdca11a…`. These are distinct.
The lock checksum is recorded for both Android jobs and OHOS; the other
receipt records bind source, core, run and attempt.

## Three PR workflow runs and the optional skip

| Workflow | Run ID | Pre-merge conclusion at exact PR head |
| --- | --- | --- |
| Application packages | [47267275176](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176) | `completed/success`; application attempt 1 |
| Cloud validation and input resolution | [47267275070](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275070) | `completed/success` |
| Mobile native builds | [47267275037](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275037) | `completed/success` |

Cloud's optional `Resolve missing input hashes (cloud only)` job
`144820881343` was `completed/skipped`, not successful. The workflow still
completed successfully; this skip does not replace required app resolution.

## Eight successful application jobs

All jobs are `completed/success` in run `47267275176`, attempt `1`, with the
source/core identities above. Inspection, finalization and upload succeeded.
All timestamps are UTC.

| Target | Job ID | Completion | Receipt emission |
| --- | --- | --- | --- |
| Android arm64-v8a | [144861454489](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454489) | 2026-12-04T06:21:59Z | 2026-12-04T06:21:54.4803813Z |
| Android x86_64 | [144861454499](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454499) | 2026-12-04T06:22:22Z | 2026-12-04T06:22:19.1042234Z |
| OHOS arm64 | [144861454493](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454493) | 2026-12-04T06:19:07Z | 2026-12-04T06:18:53.0998548Z |
| iOS arm64 | [144861454527](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454527) | 2026-12-04T06:30:48Z | 2026-12-04T06:30:37.4548650Z |
| macOS arm64 | [144861454478](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454478) | 2026-12-04T06:20:44Z | 2026-12-04T06:20:33.9704000Z |
| macOS x64 | [144861454501](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454501) | 2026-12-04T06:35:15Z | 2026-12-04T06:34:52.3347190Z |
| Windows x64 | [144861454524](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454524) | 2026-12-04T06:19:42Z | 2026-12-04T06:19:31.1069074Z |
| Linux x64 | [144861454533](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/job/144861454533) | 2026-12-04T06:17:08Z | 2026-12-04T06:17:04.2786861Z |

## Nine package files: hosted receipt sizes and SHA-256

Paths are relative to each artifact root. Hosted receipts report these
**package-file** sizes and hashes, distinct from artifact archive values.

| Artifact | Package path | Bytes | Package SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | `packages/QFLISQLab-1.0.0-android-arm64-v8a.apk` | 46132827 | `0ebe49269878c5008fff11fa5247edc2e8403fc89745cba832686e330f6aeee0` |
| app-android-x86_64 | `packages/QFLISQLab-1.0.0-android-x86_64.apk` | 46663597 | `b3ce6213754e9879d00d0dc412960884aae6d4503ffed6c378f748345c5b2e89` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.app` | 70580562 | `9a3617c303d60b3950a18cd7ccbfba36f6db7352a9760d435fba7ccd3392231c` |
| app-ohos-arm64 | `packages/QFLISQLab-1.0.0-ohos-arm64-unsigned.hap` | 196625314 | `15969feafa2286f4c77463391ae20e6d30a339ad22d2a75c224fb495d376e0c9` |
| app-ios-arm64 | `packages/QFLISQLab-1.0.0-ios-arm64-unsigned.xcarchive.zip` | 54518233 | `8af524879583cfb2c5a801067ee88c11e62683e297dfea07dc7b5b5a9c5647ca` |
| app-macos-arm64 | `packages/QFLISQLab-1.0.0-macos-arm64.dmg` | 82306179 | `49fcd134e5a7e4d2f30b7f18bad95a0e86a6e7598a9b9c80cae69b47018cbc71` |
| app-macos-x64 | `packages/QFLISQLab-1.0.0-macos-x64.dmg` | 86487545 | `373ca425e68c924ed9342fc02edf59bfdd05e990a47c2ebdf4525e59b2efcf63` |
| app-windows-x64 | `packages/QFLISQLab-1.0.0-windows-x64-setup.exe` | 73593193 | `24a62bfe53b93b8a4794a4399af0560c8b60963b533936ea4addc6699b01e8ac` |
| app-linux-x64 | `packages/QFLISQLab-1.0.0-linux-x64.deb` | 98113616 | `6c2aa3ef377415a498bb21e2e9767f413d5839cd5f47d6a387219864be01f73a` |

## Eight uploaded artifact archives

Each artifact API record binds run `47267275176` and PR head `96b296d…`.
Archive sizes and SHA-256 digests below match the successful upload logs;
digests omit the API's `sha256:` prefix.

| Artifact | API artifact ID | Archive bytes | Archive SHA-256 |
| --- | --- | ---: | --- |
| app-android-arm64-v8a | [15816110704](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15816110704) | 46280795 | `05447193117c1f7faf96df95714731387cff264ae32b00aaeb3e770a55777f1e` |
| app-android-x86_64 | [15815471446](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15815471446) | 46811231 | `c38afde2edf8ea5198ee0d4b59b888cd4c807f8915e253cc74f91818eaa972db` |
| app-ohos-arm64 | [15814887042](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15814887042) | 267363275 | `58ad3f3001f577865cbef476db7bc2cc6303d0fd7ab2ff4acf86d43208ff4bf8` |
| app-ios-arm64 | [15815931777](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15815931777) | 54672042 | `3628df02c8482bf2054ec7619d8bd21e0e86cabe7fc3a8cdb2f25a7158950404` |
| app-macos-arm64 | [15815695748](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15815695748) | 82555979 | `dd3b55f6e43f562445ed82d04972504c402c205feef8c9fc04b1a22c158d849b` |
| app-macos-x64 | [15816268744](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15816268744) | 86730351 | `cb1f62aa6d3091844832a907a4aa6b16b8f2de0146bd48b306d2798c46b3c18d` |
| app-windows-x64 | [15815545840](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15815545840) | 73770321 | `5892cd5fe31d92aee8e808aa5a225de8a1070c28620a96040b17be2ef44a8007` |
| app-linux-x64 | [15814594386](https://github.com/azurekiln2333/qflistudio-sql/actions/runs/47267275176/artifacts/15814594386) | 98270842 | `bf1c6a36cfc9894a72de8d1739b5cce99cc60fd037d14ec64691cf69419c207f` |

### Creation, expiry and successful-upload bindings

Successful-upload events match the artifact names, IDs and archive sizes above.
Expiry and `expired` values describe the recorded API snapshots.

| Artifact | API created at | API expires at | Expired at read | Upload succeeded at |
| --- | --- | --- | --- | --- |
| app-android-arm64-v8a | 2026-12-04T06:21:55Z | 2026-12-18T06:21:54Z | false | 2026-12-04T06:21:55.8904437Z |
| app-android-x86_64 | 2026-12-04T06:22:20Z | 2026-12-18T06:22:19Z | false | 2026-12-04T06:22:20.2024788Z |
| app-ohos-arm64 | 2026-12-04T06:18:57Z | 2026-12-18T06:18:53Z | false | 2026-12-04T06:18:57.4503295Z |
| app-ios-arm64 | 2026-12-04T06:30:39Z | 2026-12-18T06:30:38Z | false | 2026-12-04T06:30:39.9200260Z |
| app-macos-arm64 | 2026-12-04T06:20:37Z | 2026-12-18T06:20:34Z | false | 2026-12-04T06:20:36.3838070Z |
| app-macos-x64 | 2026-12-04T06:34:58Z | 2026-12-18T06:34:52Z | false | 2026-12-04T06:34:57.7681280Z |
| app-windows-x64 | 2026-12-04T06:19:32Z | 2026-12-18T06:19:31Z | false | 2026-12-04T06:19:32.7524312Z |
| app-linux-x64 | 2026-12-04T06:17:05Z | 2026-12-18T06:17:04Z | false | 2026-12-04T06:17:05.8477691Z |

## Signing and delivery scope

- Android outputs are CI-built APKs. OHOS APP/HAP and the iOS xcarchive ZIP
  are unsigned; the iOS package is not an installable IPA.
- macOS DMGs, Windows EXE and Linux DEB have hosted packaging evidence, not
  production-signing or notarization acceptance.
- Receipts and upload/API bindings do not establish production publication,
  provisioning, installation or device acceptance. No artifact bytes were
  downloaded or rehashed locally.

## Evidence sources

Package tables transcribe `current-android-receipts.json`,
`current-desktop-receipts.json`, `current-apple-receipts.json` and
`current-ohos-receipt.json`. Their checkout, receipt, upload and artifact API
bindings cover all eight jobs without unresolved package fields. Root verified
the three final workflow conclusions with `gh run list` before merge.
