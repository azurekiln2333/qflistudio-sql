# Oracle MySQL Workspace and Client

## 1. Scope / Trigger

`MySqlWorkspaceRepository` is the default Oracle repository. Device acceptance
is pending; the default adapter must report actual runtime errors until the
bundled arm64 server is available. Never fall back silently to SQLite.

The current module declares phone. HarmonyOS native-child hosting is limited
to PC/2-in-1 (through API13) and additionally tablets (API14+). Both ArkTS and
native C APIs have this restriction; native C is not a phone workaround. The
compiled Oracle port does not make the phone runtime usable.

## 2. Signatures

- `MySqlWorkspaceRepository(runtimeDirectory, database)` implements the existing
  workspace operations. The injected `SqlDatabase.databasePath` is a schema
  name, not a filesystem path. An empty schema is valid for server operations.
- `qfli_mysql::query(socket_path, schema, source, parameters, limits)` accepts
  one prepared statement. Parameters are nullable strings.
- `columnTypes` supplies engine-specific types to the table dialog.
- `SqlScriptDatabase.executeScript` returns `SqlScriptResult` with a summary
  and ordered results. The summary carries errors after partial execution.

## 3. Contracts

Read object metadata from `information_schema`. Grid identities are opaque JSON
arrays of `[primary_key_column_name, exact_value]` pairs in column order.
Validate them against current metadata before every mutation. Tables without
primary keys are readable and insertable but do not permit row updates/deletes.
Determine primary-key membership from `STATISTICS.INDEX_NAME = 'PRIMARY'`,
not `COLUMNS.COLUMN_KEY = 'PRI'`: Oracle can label a NOT NULL UNIQUE index as
PRI when a table has no actual primary key.

Quote identifiers with escaped backticks, bind cell values, and order by primary
keys after the requested sort to stabilize tied pages. Use HEX projections and
UNHEX bindings for binary columns, including binary primary keys. NULL and empty
bytes are distinct. BIGINT and DECIMAL values must never pass through floating
point conversion.

The native client uses `MYSQL_PROTOCOL_SOCKET`, disables TCP fallback, and sets
`CLIENT_FOUND_ROWS` so unchanged updates still report one matched row. Query
results contain availability, error number/SQLSTATE/message, column metadata,
nullable rows, affected rows, and truncation. Connection failures are
unavailable; SQL failures after connection keep availability true. Client packet
size is limited to 8 MiB; default output limits are 1,000 rows and 1 MiB, including
cell/column storage. Table paging treats truncation as an error.

Scripts use Oracle CLIENT_MULTI_STATEMENTS on one connection. Do not split SQL
with regular expressions or string delimiters. Preserve USE, transactions,
comments and compound statements according to Oracle parsing. Drain every
result even after the global display caps (1,000 rows, 1 MiB, 128 result sets)
are reached, and report truncation. Statements preceding a failure may already
have committed. CLIENT_MULTI_STATEMENTS is never enabled for bound grid queries.

Native sources include mysql.h only inside the real client; NAPI calls
client_version through the local header. x86_64 builds link an unavailable
implementation, while arm64 packages the externally built Oracle libraries.
App destruction awaits the Oracle runtime stop operation before engine cleanup.
`QfliMysqlRuntime.module()` checks `deviceInfo.deviceType` before resource
installation or initialization writes. Only `2in1` and `tablet` are admitted by
the current hosting path. Phone calls return an unavailable result through the
channel with an explicit process-hosting error. Do not change the app's target
device types without the user's agreement.

## 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| Key metadata changed | Reject the old identity before mutation |
| No primary key | Read-only existing rows |
| Update/delete matches zero rows | Stale-row error |
| Binary input contains non-hex characters | Reject before SQL mutation |
| NULL binary value | Bind SQL NULL, not an empty byte sequence |
| Output exceeds its cap | Set truncated; publish only complete rows |
| Wrong parameter count | Return an error before executing |
| Multiple statements in query | Oracle prepare rejects the source |
| Missing socket | Return unavailable without connecting over TCP |
| Phone or another unsupported device | Reject before initialization; expose hosting error |

## 5. Good / Base / Bad Cases

- Good: composite key containing `00FF` bytes and BIGINT `9007199254740993`
  updates only the selected row.
- Base: an integer primary key created by the dialog uses AUTO_INCREMENT.
- Bad: match rows using a visible value shared by several records.

## 6. Tests Required

- `test/mysql_workspace_repository_test.dart`: identity, stale metadata,
  read-only rows, sort tie breakers, parameters, truncation, and error propagation.
- `native/tests/mysql_client_test.cpp`: actual C API round-trips and caps.
- `native/tests/mysql_workspace_test.dart`: actual Oracle repository behavior.
- Host verification does not satisfy HarmonyOS startup/persistence acceptance.
- Compilation and HAP packaging do not prove supported phone process hosting.
  When a supported host is available, verify startup/restart/shutdown there;
  tests and device checks are currently deferred by the user.

## 7. Wrong vs Correct

Wrong: decode BIGINT keys as JavaScript/Dart doubles or UTF-8-decode BLOB bytes.

Correct: keep numeric text exact and use hexadecimal values for binary fields.
