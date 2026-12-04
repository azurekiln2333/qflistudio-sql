# SQL cross-app toolchain research

## Scope and status

This is read-only research for section 4 of `../qflistudio-next/.trellis/tasks/12-02-cross-app-toolchains/prd.md`. The SQL source snapshot inspected was `e7261291fd636f5bc5fff35eeec1f233d246defc` (`feat/product-rollout`, observed during inspection). No product source, workflow, shared-core file or sibling repository was edited. No build, test, analyzer, dependency restore/install, download or Git write was run.

This report does not implement an Android package, protocol, metadata field, OHOS ability or capability response. The cross-app contract and field names must come from the next owner’s reviewed design after `w6D:p1` announces the contract freeze. Until then, keep SQL interop implementation deferred.

## SQL capability facts

The master PRD's action table describes SQL as “execute queries” (`../qflistudio-next/.trellis/tasks/12-02-cross-app-toolchains/prd.md:56-68`). SQL source supports structured execution through `SqlProgramRunner` and selected database engines; it is not a compiler or a general SQL shell binary.

- `lib/main.dart:26-45` configures `.sql` as the supported project extension, installs `SqlProgramRunner`, and registers `SqlTerminalCommands.execute` for the app's terminals. `isOffline` is true.
- `lib/sql_runner.dart:17-28, 251-281` defines a project-scoped request and selects SQLite, local Oracle MySQL or cloud MySQL according to the stored engine choice. The offline product policy disables cloud use (`lib/sql_engine_preference.dart:27-39`).
- SQLite project SQL uses `<project>/.qfli/data.sqlite` (`lib/sql_runner.dart:17-24`). `NativeSqliteDatabase` offers parameterized single-query execution and a separate multi-statement script API (`lib/sql_database.dart:104-177`). `SqlProgramRunner` accepts `.sql` entry files (`lib/sql_runner.dart`, `SqlProgramRunner`).
- The existing terminal delegate accepts `sql <file.sql>` and `sql -e "SQL"`. It rejects shell operators and does not provide an interactive `mysql` or `sqlite3` client (`lib/sql_runner.dart`, `SqlTerminalCommands`).
- Android SQLite is a Flutter FFI shared library, `libqfli_sqlite.so`, loaded by name. The native code is a library and has no standalone command entry point (`native/android/build.gradle:1-...`, `native/runtime/CMakeLists.txt`, `lib/sqlite_ffi.dart:64-...`, `native/SQLITE_PLATFORMS.md:7-23`). Its build enforces 16-KiB page alignment (`native/runtime/CMakeLists.txt`).
- The Android Oracle MySQL stage maps `bin/mysqld` and `bin/qfli_mysql_launcher` to executable ELF files named `libqfli_mysqld_exec.so` and `libqfli_mysql_launcher_exec.so`. It also stages `libqfli_mysql_bridge.so` and `libc++_shared.so` under `jniLibs/<ABI>/` (`native/mysql/android/stage.ps1:18-27`). The same stage puts `mysql-<ABI>.json` and `mysql-<ABI>.zip` under `assets/`.
- The app Gradle source set includes those native and asset directories and sets `jniLibs.useLegacyPackaging = true` (`android/app/build.gradle.kts:108-118`). `AndroidMySqlRuntime.prepare()` reads the manifest, extracts the ZIP to private app files, and returns the extracted library and resource paths (`lib/android_mysql_runtime.dart:1-...`, `android/app/src/main/kotlin/com/example/qflistudio/c/MySqlRuntime.kt`). `LocalMySqlRuntime` launches the bundled server through the launcher and uses the bridge for SQL calls; the server starts with `--skip-networking` (`lib/local_mysql_runtime.dart`, `lib/mysql_ffi.dart`). There is no bundled MySQL command-line client in this layout.

Consequently, the existing Oracle server/launcher files are not a substitute for a SQL query interface. Nor does `libqfli_sqlite.so` become a query command merely by copying it into another package. The application currently executes SQL through its own structured engine API and project database path.

The exact cross-app SQL capability boundary remains a contract-owner question: the code exposes both SQLite and local-MySQL choices, while the PRD's example says “execute queries.” The frozen design must state whether the advertised capability means one request/query, a script, engine selection, or a narrower operation. Do not encode a guess in metadata or response fields.

## Android package and manifest findings

- `android/app/src/main/AndroidManifest.xml:1-45` declares the visible SQLab application and `MainActivity` with `MAIN`/`LAUNCHER`. It has no main-source `<uses-permission>` declaration.
- `android/app/src/debug/AndroidManifest.xml:1-7` and `android/app/src/profile/AndroidManifest.xml:1-7` each declare `android.permission.INTERNET` for development. The Android app package and any future toolchain APK are separate package targets. The toolchain APK's no-launcher/no-permission requirement must not be applied by removing SQLab's user-facing activity or altering its app runtime.
- `native/android/build.gradle:1-...` is an Android library for the SQLite FFI plugin, with an empty manifest (`native/android/src/main/AndroidManifest.xml`). It is not an independently installable APK or a compiled SQL command package. The Android app separately stages Oracle server, launcher, bridge and assets as above.
- SQLab's Gradle `applicationId` is `com.azurekiln.qfli.sqlab`; its release build currently uses the debug signing configuration (`android/app/build.gradle.kts:92-105, 120-131`). The 2026-12 rollout PRD also records the separate OHOS bundle name `com.azurekiln.qfli.sql`. The contract owner must preserve these identities and decide signing integration; this research does not set extension package names, signing checks or metadata layout.

For the new pure Android module, “no launcher” means it must not gain an exported `MAIN`/`LAUNCHER` activity just to host the toolchain. “No permissions” applies to that extension APK, not to SQLab or its existing debug/profile manifests. Verify the merged extension manifest on a GitHub runner with the PRD's `aapt2 dump badging` acceptance. Source inspection alone cannot establish the generated APK's merged permissions. The absence of a launcher also means the extension is not a user-openable SQL UI; installation discovery and the install instruction belong to the main app's frozen integration contract.

## OHOS receiver integration findings

- `ohos/entry/src/main/module.json5:3-47` currently declares one `EntryAbility`, with the system home skill. Its permission list contains `INTERNET` and `READ_PASTEBOARD`.
- `ohos/entry/src/main/ets/entryability/EntryAbility.ets:13-17, 50-57` registers the existing SQLite NAPI channel and the Oracle MySQL channel when Flutter configures its engine. `ohos/entry/src/main/ets/plugins/QfliSqlNative.ets:59-...` exposes `execute`, `executeScript`, `query`, `validate` and `version` over `qfli_sql/native`.
- `ohos/entry/hvigorfile.ts:7-40` stages the Oracle ABI libraries and rawfile resources into the existing entry module before Hvigor builds native content. `native/CMakeLists.txt` builds `libqfli_sql.so` from SQLite and the SQL NAPI implementation. Thus the existing app has a native SQL execution channel but no cross-app request receiver.
- SQL's module manifest has no interop ability/action, and the inspected SQL sources contain no `qfli-interop` receiver. The package currently exposes only its ordinary home `EntryAbility`.
- The existing Java receiver is a concrete precedent, not a source to copy blindly: `../qflistudio-java/ohos/entry/src/main/ets/interop/InteropReceiver.ets` validates the request, caller, payload and paths, copies the granted archive into the receiver's own cache, then invokes that app's Java bridge. `InteropAbility.ets` handles the exported receiver. Java's `module.json5` declares `InteropAbility` as exported and attaches the matching interop request action. The current core package contains `lib/interop/` protocol and transport code, but its observed `InteropTargets` list does not include SQL (`../qflistudio-core/lib/interop/interop_targets.dart`).

The SQL-side integration point is therefore in the OHOS entry module and app-owned receiver/runtime boundary, with common request handling owned by the shared core per the master PRD. Preserve the existing home ability, SQL method channels and permission policy. Do not add permissions or modify `EntryAbility` as a shortcut. The exact ability shape, capability handshake, request action, callback path, payload behavior, allowlist update and API/permission implications must follow the frozen `w6D:p1` contract and the shared-core owner’s coordinated changes.

The OHOS “no launcher/no permission” Android extension constraints do not remove the need for an exported OHOS ability that can receive a cross-bundle Want. These are separate platform/package contracts. Conversely, the current SQL app's `INTERNET` and `READ_PASTEBOARD` permissions do not authorize the Android toolchain APK to request permissions. No new OHOS permission requirement was established by this source review.

## Bounded implementation handoff after contract freeze

After `w6D:p1` publishes and announces the reviewed `design.md` contract freeze:

1. Re-read the frozen design and the shared-core API at its immutable revision. Confirm the SQL request action and declared capability with the owner before wiring them.
2. Decide with the owner how an interop request reaches the existing SQL engine while preserving project database identity and the offline policy. Keep SQLite and local MySQL distinctions truthful. Never expose cloud MySQL under the offline SQL profile.
3. Add only the Android pure module and OHOS receiver/capability integration assigned to SQL by that design. Reuse the existing NDK/native outputs only where their executable-vs-library roles match the frozen interface.
4. Keep toolchain package manifest free of launcher activity and permissions. Prove the merged APK manifest, ABI files, ELF page alignment, query output and package signing on GitHub-hosted Actions.
5. On OHOS, test protocol encoding/decoding, payload path validation and capability results in hosted CI. Leave hardware-only acceptance explicit until a user device check is recorded.

No module names, metadata keys, Android command names, wire payloads, capability object shape or version fields are proposed here.

## Source anchors

- Master scope and SQL action: `../qflistudio-next/.trellis/tasks/12-02-cross-app-toolchains/prd.md:40-68`.
- Android app identity, native/assets source sets and packaging: `android/app/build.gradle.kts:92-118`.
- Android source manifests: `android/app/src/main/AndroidManifest.xml`, `android/app/src/debug/AndroidManifest.xml`, `android/app/src/profile/AndroidManifest.xml`.
- Oracle Android staging layout: `native/mysql/android/stage.ps1:18-...`; runtime consumption: `android/app/src/main/kotlin/com/example/qflistudio/c/MySqlRuntime.kt`, `lib/android_mysql_runtime.dart`, `lib/local_mysql_runtime.dart`.
- SQLite runtime and Android FFI: `native/pubspec.yaml`, `native/android/build.gradle`, `native/runtime/CMakeLists.txt`, `native/SQLITE_PLATFORMS.md:7-23`, `lib/sqlite_ffi.dart`, `lib/sql_native_channel.dart`.
- SQL query/run API: `lib/main.dart:26-45`, `lib/sql_runner.dart`, `lib/sql_database.dart`, `lib/sql_native_channel.dart`, `lib/sql_engine_preference.dart`.
- OHOS SQL integration: `ohos/entry/src/main/module.json5`, `ohos/entry/src/main/ets/entryability/EntryAbility.ets`, `ohos/entry/src/main/ets/plugins/QfliSqlNative.ets`, `ohos/entry/hvigorfile.ts`, `native/CMakeLists.txt`.
- Shared interop API and target list: `../qflistudio-core/lib/interop/interop_protocol.dart`, `../qflistudio-core/lib/interop/interop_targets.dart`.
- Existing OHOS receiver precedent: `../qflistudio-java/ohos/entry/src/main/ets/interop/InteropAbility.ets`, `../qflistudio-java/ohos/entry/src/main/ets/interop/InteropReceiver.ets`, `../qflistudio-java/ohos/entry/src/main/module.json5`.

## Validation boundary

This report is source inspection only. No product command was run, no artifact was downloaded, no sibling/core source was changed, and no protocol or module fields were invented. All subsequent builds, tests, APK manifest checks and package acceptance belong on GitHub-hosted Actions after the contract freeze.
