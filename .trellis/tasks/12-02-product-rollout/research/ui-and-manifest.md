# SQL rollout research: UI wording and release artifact identity

Research scope: `.dart`, `.arb`, `.ets`, and OHOS `string.json` UI/localization text; Android/OHOS package identifiers and current artifact production. No product files or workflows were changed. Source rulings reviewed from `qflistudio-next` plan commit `b0cd70cc0a6a08c437032249c9b1980d25a6b089` (2026-12-02).

## Findings

### UI wording

- The targeted defensive phrases do not reveal unsupported coverage claims. No `可能未包含`, `部分数据`, `暂时无法`, `仅供参考`, `或许`, `may not`, or `might not include` matches were found in the app UI/localization files.
- `lib/mysql_sharing_controller.dart:123` says `无法确认服务状态。请刷新状态。` after the native status request throws. This states the actual unknown state and the recovery action. Keep it unless the product owner specifically wants different wording.
- `lib/sql_syntax_validator.dart:372` says a trigger token `可能是列名` and lexical statement boundaries `无法确认`. This is a documented parser limitation, not a disclaimer. Preserve both the uncertainty and engine-validation instruction.
- Other matches describe real limits or execution semantics: `lib/sql_code_analyzer.dart:334,347,357`, `lib/sql_syntax_validator.dart:217,362`, `lib/sql_tools_tab.dart:465,501,772`, `lib/sql_workbench_page.dart:670,719,2175`, and `lib/sqlite_ffi.dart:478`. Keep these facts and their confidence qualifiers.
- `lib/mysql_sharing_card.dart:109` says `应用退出后，服务可能停止。` This is lifecycle behavior with uncertain device verification; do not strengthen it without evidence. The adjacent `双应用连接仍待设备验证。` at line 108 states the validation status directly.
- The broader search found tutorial statements such as `assets/content/sql_tutorials.json:1995,6036`. They describe database-specific behavior, not UI coverage disclaimers. Preserve their technical facts and confidence.
- No `.arb` files exist in this repository. OHOS `string.json` resources contain app/module labels and descriptions, not matching defensive messaging. Relevant user-facing strings are currently hard-coded in Dart; there is no English counterpart to update in this repository.

**Recommendation:** no UI wording change is warranted from this search. In particular, do not mechanically remove `可能`, `部分`, or `无法确认`; these occurrences report parser limits, truncated results, or actual unknown state. No bilingual replacement is proposed because the matched status text has no paired English resource here.

### Android and OHOS identifiers

- Android release `applicationId`: `com.azurekiln.qfli.sqlab`, declared in `android/app/build.gradle.kts:94`. `applicationIdSuffix = ".integrationtest"` applies only to integration-test builds. The product release APK uses the base ID.
- OHOS `bundleName`: `com.azurekiln.qfli.sql`, declared in `ohos/AppScope/app.json5:3`. `ohos/build-profile.json5:3` currently has an empty `signingConfigs` array. This matches the approved plan table. Android's application ID is separately `com.azurekiln.qfli.sqlab`; do not conflate the two identifiers.

### Existing workflow and artifacts

- `.github/workflows/app-build.yml:1-8` is the application workflow and already has `pull_request` trigger coverage.
- Its matrix names Android artifacts `app-android-armeabi-v7a`, `app-android-arm64-v8a`, and `app-android-x86_64`; OHOS is `app-ohos-arm64`. See `tool/ci/app_build.py:50-59`.
- The Android build is release mode and `tool/ci/app_build.py:721-723` selects APK/HAP outputs. Packaging creates `QFLISQLab-1.0.0-android-<abi>.apk` and `QFLISQLab-1.0.0-ohos-arm64-unsigned.hap` from the checked-in version `1.0.0+1`; see `tool/ci/app_build.py:1111-1121`. Artifact names are static, while package filenames include the version. Packages are stored under the artifact's `packages/` directory (`tool/ci/app_build.py:1144-1151`), so release file patterns should include that directory.
- The current OHOS job emits only an unsigned `.hap`. It does not run Hvigor `assembleApp` or package an `.app`. The source plan requires both `.hap` and `.app`, so the OHOS release-artifact contract is not satisfied yet.

## Manifest candidate and decision

The schema has one Android `artifact` field, while the current workflow emits three ABI-specific APK artifacts. Select one only if central signing is meant to publish that ABI. For an arm64-only release, the exact current-source mapping is:

```json
{
  "schema": 1,
  "branch": "main",
  "android": {
    "workflow": "app-build.yml",
    "artifact": "app-android-arm64-v8a",
    "files": ["packages/*.apk"],
    "applicationId": "com.azurekiln.qfli.sqlab"
  },
  "ohos": {
    "workflow": "app-build.yml",
    "artifact": "app-ohos-arm64",
    "bundleName": "com.azurekiln.qfli.sql",
    "hap": ["packages/*.hap"],
    "app": ["packages/*.app"]
  }
}
```

This is a candidate, not a ready-to-publish contract: `app-ohos-arm64` currently has no `.app`, and choosing the arm64-only Android artifact would exclude the other two APK variants. The bundle name matches the approved plan. Before writing `.github/release-artifacts.json`, the main owner should decide whether the release publishes only arm64 or changes the producer/schema to expose all three APKs. The OHOS producer must add and verify `.app` output under the same artifact before the manifest claims it. Keep the `packages/` prefix in all file patterns because that is the package path inside the uploaded artifact. Do not guess an `.app` filename; the manifest uses `packages/*.app`.

## Files for later implementation ownership

- UI, only if a wording change is separately approved: `lib/mysql_sharing_controller.dart`, `lib/mysql_sharing_card.dart`, and `test/mysql_sharing_card_test.dart`. Current research found no required change.
- Android/OHOS producer: `.github/workflows/app-build.yml` and `tool/ci/app_build.py`.
- OHOS app assembly configuration/output: `ohos/build-profile.json5` and the producer workflow/helper. Preserve `ohos/AppScope/app.json5` bundle identity and the empty signing configuration.
- Release metadata: new `.github/release-artifacts.json` after the artifact decision and `.app` producer exist.

## Preservation and validation notes

At inspection start, Git showed pre-existing changes: `.gitignore` modified; `.trellis/.version`, `.trellis/tasks/12-02-product-rollout/`, and `icon/` untracked. Preserve them; `icon/` is out of scope. At handoff, `AGENTS.md` also appears modified; its owner change was not inspected or altered. This research file is the only file written for this assignment. No build, test, analyzer, dependency, product, artifact-download, or CI command was run. Later workflow/code changes require the approved PR-success gate; run validation on GitHub-hosted runners only.
