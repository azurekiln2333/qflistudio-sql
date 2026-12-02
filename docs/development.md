# QFLISQLab developer notes

User guides: [English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md)

A standalone, offline-first SQL IDE built with Flutter. It bundles its own
SQLite engine, can run a bundled Oracle MySQL server locally, and ships a built-in
SQL curriculum. You do not need an external database server, a cloud account, or a network
connection to use the app.

This repository is one product in the QFLIStudio family. The applications share
the `qfli_studio_core` Dart package from the `qflistudio-core` repository.

Development commands and validation records in this document are for maintainers.
Follow [`../AGENTS.md`](../AGENTS.md) for current contributor rules. The cloud
execution and preservation contract lives in
[the cloud execution spec](../.trellis/spec/backend/cloud-execution.md).

## Overview

- Built with Flutter as `qfli_sql` (product key `sqlab`, bundle
  `com.azurekiln.qfli.sqlab`, version `1.0.0`); entry point `lib/main.dart`,
  which installs the offline-only `sqlProfile` for `.sql` files.

- The main navigation labels are Chinese. Shared controls follow the system locale.
  The home screen has five swipeable destinations: 数据库 (Databases), 项目
  (Projects), 功能 (Tools), 教程 (Tutorials) and 示例 (Examples). A phone shows a
  bottom navigation bar; a wide window shows a navigation rail.

## Capabilities

**数据库 — Databases.** An expandable database → table tree (the phone body, a
desktop side panel) next to a data grid. Row edits use stable hidden row identity
and bound parameters; a SQLite table without an unshadowed `rowid` alias is shown
read-only, and an update that does not affect exactly one row is reported as a
stale row. Saved queries are stored independently of the engine.

历史记录上限为 100 条（`lib/sql_query_library.dart:71`）。

**项目 — Projects.** Project list with search, plus add/remove actions. Opening a
project uses the shared editor route, and each project runs against its own
database: `<project>/.qfli/data.sqlite` for SQLite, or the schema named in
`<project>/.qfli/mysql.json` for Oracle. Editor state persists across project
navigation. The Projects page opens saved workspaces. See the
[workbench contract](../.trellis/spec/frontend/sql-workbench.md).

**功能 — Tools.** SQL features are embedded directly here, not behind a
secondary landing page:

- Worksheet with the captured engine and database identity, ordered result sets,
  affected rows and errors, retained across tab switches.

- Query plan: plain `EXPLAIN QUERY PLAN` (SQLite) or `EXPLAIN` (MySQL) for one
  guarded statement. It never runs `EXPLAIN ANALYZE` and never re-executes your
  worksheet statement.

- Structure and indexes: columns with type, nullability, primary-key and
  generated flags, plus index inspection with real names, uniqueness, origin,
  partial and expression markers. Index creation is a previewed `CREATE INDEX`
  that never runs on its own.

- Text and value tools: formatting that preserves literals, quoted identifiers
  and comments; identifier and literal helpers; explicit NULL-versus-empty-string
  handling; CSV copy of captured rows.

**教程 / 示例 — Tutorials and Examples.** The app's own curriculum, loaded from
the SQL assets in this repository. Every example is a self-contained script
(create, insert, query) with an authored expected result, and the dialect
(SQLite 3.50 or MySQL) is stated in the entry.

**Editor diagnostics.** The
[SQL diagnostics contract](../.trellis/spec/backend/sql-diagnostics.md)
owns unsaved snapshots, lexical checks, isolated SQLite preparation, UTF-16
ranges, refusal rules and incomplete coverage reporting.

**Terminal.** One SQL delegate serves both terminals: `sql <file.sql>`,
`sql -e "SQL"`, `sql --execute "SQL"`, `sql --help`. There is no interactive
`mysql`/`sqlite3` client and no SQL cancellation API.

## Engine and platform support

Two independent local engines exist. Selecting one never silently switches to the
other, and tools never relabel a SQLite run as MySQL.

### SQLite (bundled 3.50.0, public domain)

| Platform | Transport |
| --- | --- |
| Android, iOS, Windows, Linux, macOS | Bundled C library through FFI on a worker isolate |
| HarmonyOS | Native NAPI bridge `libqfli_sql.so` on the `qfli_sql/native` channel |
| Web | Not available — the SQL engines are native only |

The [SQLite runtime contract](../.trellis/spec/backend/sqlite-native-runtime.md)
documents row, byte, statement and lock-wait limits, plus truncation behavior.
The [diagnostics contract](../.trellis/spec/backend/sql-diagnostics.md) documents
input caps, prepare limits, offsets and the non-cancelling FFI deadline.

### Oracle MySQL 8.4.6 (bundled server)

| Platform | State |
| --- | --- |
| Windows, Linux | Local server started by the app over a private pipe/socket, with TCP disabled |
| Android | 64-bit only, API 28+ |
| macOS | Local MySQL helper integration is present in source; Apple packaging and execution remain unverified |
| iOS | Not implemented |
| HarmonyOS | arm64-v8a and x86_64 runtimes are packaged; a phone starts the server as a forked, privately loaded image because the sandbox forbids child-process start |

Historical host checks used MySQL 8.4.6 on Windows and MySQL 8.0.46 on Linux.
Android engine integration tests passed on an API 37 x86_64 emulator on
October 2, 2026, and a physical API 36 ARM64 OPD2413 on October 15, 2026.
These historical results do not establish acceptance of the current source.
The previous README described macOS MySQL integration and helper signing as
pending. Current sources include the helper bundle and signing integration;
actual Apple packaging and sandboxed execution remain unverified. See the
[desktop runtime contract](../.trellis/spec/backend/mysql-desktop-runtime.md).

The [desktop runtime contract](../.trellis/spec/backend/mysql-desktop-runtime.md)
documents local MySQL transport and lifecycle. The
[OHOS runtime contract](../.trellis/spec/backend/mysql-ohos-runtime.md)
documents same-device sharing and process lifecycle. The
[workbench contract](../.trellis/spec/frontend/sql-workbench.md) documents
script execution and retained results. MySQL output budgets and client packet
limits live in the
[MySQL client contract](../.trellis/spec/backend/mysql-workspace.md#3-contracts).

MySQL 输入上限为 1 MiB。
两个引擎都为每次调用打开新连接。
应用不提供独立的开始、提交或回滚按钮。
事务必须写在一次脚本内。
截断只限制输出。后续语句仍然执行。
MySQL 的许多 DDL 会隐式提交事务。
脚本出错时前面改动可能留在库中。

## Prerequisites and sibling checkout

`pubspec.yaml` depends on the shared core and the vendored editor by relative
path, so both must sit beside this repository:

```text
checkout-parent/
  qflistudio-core/
  qflistudio-sql/
```

The core path is `../qflistudio-core`. The `re_editor` and `xterm` overrides
resolve to `../qflistudio-core/vendor/re_editor` and
`../qflistudio-core/vendor/xterm`.

The application declares Dart `^3.11.5`. HarmonyOS builds use the Flutter OHOS
fork and DevEco Studio tools. Keep the shared core at `../qflistudio-core` and
record the immutable core revision used for each hosted run.

## Build

The commands below document the build entry points. Current contributor policy
requires product commands to run on GitHub-hosted runners; see
[`../AGENTS.md`](../AGENTS.md). `flutter pub get` resolves the relative
dependencies above.

```bash
flutter pub get
flutter run -d <device-id>
flutter build windows        # also: linux, macos
```

The Oracle server runtime is a separate native build that must exist before an
application build for a supported ABI. `native/CMakeLists.txt` and Hvigor fail
rather than substitute a stub when a required image or resource is missing:

- [native/README.md](../native/README.md) — bundled SQLite bridge and packaging.
  该说明仍只描述两个 NAPI 函数。实际桥接暴露五个方法。
  Use the [SQLite runtime spec](../.trellis/spec/backend/sqlite-native-runtime.md)
  and [diagnostics spec](../.trellis/spec/backend/sql-diagnostics.md) for the
  current interface.
- [native/mysql/README.md](../native/mysql/README.md) — pinned Oracle/OpenSSL inputs
  and the HarmonyOS arm64 port

- [native/mysql/android/README.md](../native/mysql/android/README.md) — Android build
- [native/tests/README.md](../native/tests/README.md) — Oracle host verification setup

Windows and Linux native preparation is documented in
[native/mysql/desktop/README.md](../native/mysql/desktop/README.md). It requires
upstream Oracle distributions. The macOS helper bundle and signing integration
are present in source. Actual Apple SDK packaging and sandboxed execution remain
unverified; see the [desktop runtime contract](../.trellis/spec/backend/mysql-desktop-runtime.md).

The mobile workflow documentation is in
[native/CI.md](../native/CI.md). The HarmonyOS audit wrapper builds a separate
audit package, then restores the original configuration byte for byte. Read the
[audit packaging contract](../.trellis/spec/backend/ohos-audit-packaging.md) first:

```powershell
& tool/ohos/build_audit_hap.ps1 -Target <entry>.dart -Architecture ohos-arm64
& tool/ohos/sign_audit_hap.ps1 -DeviceUdid <actual-device-udid>
```

A successful package build does not establish installation or runtime acceptance.

## Checks

```bash
flutter analyze --no-pub lib test integration_test
flutter test --no-pub
```

Suites that need a real native library or a device print an explicit skip; a
skip is not a pass. Keep unavailable-engine skips separate from passes.

```powershell
& native/tests/run-sql-validation-test.ps1        # validation core, real SQLite
& native/tests/check-ohos-sql-napi-syntax.ps1     # HarmonyOS bridge, -Werror
```

The compile gate prints `SKIP` when no DevEco SDK is installed. Device suites
under `integration_test/` need an attached target. The offline policy handler
check does not require a device:

```bash
node tool/test_sql_offline_platform.cjs
```

## Offline boundary

The SQL product uses local databases and does not open cloud connections. The
[terminal and offline contract](../.trellis/spec/frontend/sql-terminal-offline.md)
documents the engine policy, OHOS entry refusals, permissions and same-device
MySQL sharing boundary. Developer research and Git publication remain outside
the product runtime policy.

## Historical acceptance record

The following status statements were carried forward from the previous
README.en.md at source revision
`1a11dea88914fb48ea173d407a719b20e3865c9c`. They preserve that snapshot; check
current hosted run records for newer revisions. They are not release acceptance.

**Established:** the bundled SQLite engine and its per-platform packaging; a
consistent Dart/NAPI/ArkTS contract for the native methods, result shapes and
limits; host suites and native harnesses for engines, diagnostics, terminal,
offline policy and content; the bridge compiling for arm64 and x86_64 with
`-Wall -Wextra -Werror`.

**Open — no pass claimed:**

- No current HarmonyOS build, install or normal-app run is attested here. The
  recorded audit package predates the native offline policy change, so it cannot
  prove the current policy. Normal application acceptance is still pending.

- Production signing files are missing. Audit packages use only the installed
  public SDK test identity, and signature verification does not establish install
  trust or ordinary device trust.

- **Packaging is not execution proof for Oracle.** The x86_64 runtime is staged
  and closure-audited, and its own record marks it runtime- and device-unverified:
  it is packaged, not proven to start, persist or shut down. The same distinction
  applies to the packaged arm64 runtime.

- macOS Oracle execution, iOS Oracle hosting and any HarmonyOS UI interaction
  each need their own host and run.

- No SQL debugger, breakpoint/step backend or managed port forwarding exists, so
  none is offered.

## Known gaps

The [diagnostics contract](../.trellis/spec/backend/sql-diagnostics.md)
documents lexical-only MySQL analysis and SQLite's empty validation schema.
The [SQLite workspace contract](../.trellis/spec/backend/sql-workspace.md)
and [SQL workbench contract](../.trellis/spec/frontend/sql-workbench.md)
document grid editing, export and index-operation limits.

## Content

The shipped catalog has 126 tutorials and 126 examples: 120 SQLite examples
and six MySQL examples. It includes 246 exercise answers, so the full original
audit denominator is 372 scripts. These counts do not establish an OHOS pass.

Curriculum authoring lives in `tool/sql_curriculum/lessons/`, and the shipped
assets under `assets/content/` are generated from it. Checks:

```bash
python tool/sql_curriculum/coverage.py
python tool/sql_curriculum/validate_content.py
python tool/sql_curriculum/validate_assets.py
```

`tool/sql_curriculum/build_content.py` regenerates the shipped assets; it has no
`--help` parser, so passing `--help` still rewrites them. Read its source and run
it deliberately.

## Prior Chinese developer notes

The previous Simplified and Traditional Chinese readmes contained detailed
contracts now maintained in the linked specs. These references preserve the
technical source of truth without duplicating it here:

- Five-page navigation, retained pages, project workspaces, SQL worksheet, plan
  inspection, and row editing: [SQL workbench](../.trellis/spec/frontend/sql-workbench.md).
- SQLite result budgets, script boundaries, native transport, and failure
  handling: [SQLite runtime](../.trellis/spec/backend/sqlite-native-runtime.md).
- Unsaved-buffer snapshots, UTF-16 ranges, prepare-only validation, and coverage
  limits: [SQL diagnostics](../.trellis/spec/backend/sql-diagnostics.md).
- Offline engine policy, OHOS entry refusals, terminal commands, and local-only
  MySQL sharing: [terminal and offline contract](../.trellis/spec/frontend/sql-terminal-offline.md).
- Curriculum source, shipped assets, authored expectations, and validation
  denominator: [SQL content repository](../.trellis/spec/frontend/sql-content-repository.md).
- OHOS private-host runtime, child lifecycle, and same-device sharing:
  [Oracle OHOS runtime](../.trellis/spec/backend/mysql-ohos-runtime.md).

The earlier Chinese readmes described retained editor state and named workspaces
as pending. Current source includes both; the workbench spec records the contract.

`native/third_party/sqlite/` 是未修改的 SQLite 3.50.0 单文件。
它属于公有领域。
原生源码导航：

- `native/src/qfli_sql_bridge.c`: FFI script/result bridge with tab-separated output.
- `native/src/qfli_mysql_client.cpp`: Oracle C API client.
- `ohos/entry/src/main/cpp/qfli_sql_napi.cpp`: OHOS NAPI module.
- `ohos/entry/src/main/cpp/qfli_sql_validation.cpp`: isolated prepare-only core.
- `ohos/entry/src/main/ets/plugins/QfliSqlNative.ets`: ArkTS channel dispatcher.
- `native/mysql/`: server patches, cross-build scripts, packaging and child entry.
- `native/tests/`: native validation tools.

## Upstream

Repository code uses [GNU GPL v3.0](../LICENSE). Individually licensed components
retain their own licenses.

Bundled engines: [SQLite](https://www.sqlite.org/) 3.50.0 (public domain),
[Oracle MySQL](https://www.mysql.com/) 8.4.6 community source, and OpenSSL 3.5.3.
Release distributions must ship the corresponding upstream sources, patches,
build scripts and license notices for these native components.
