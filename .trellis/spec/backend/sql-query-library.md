# SQL Query Library

## 1. Scope / Trigger

`lib/sql_query_library.dart` persists real SQL history and saved queries outside
database files. This contract is independent of SQLite or Oracle MySQL.

## 2. Signatures

`SqlQueryLibrary.open(File)` and `openDefault()` load storage.
`recordExecution(database, source, success)`, `saveQuery(database, name, source)`,
`deleteSavedQuery(database, name)`, and `clearHistory()` persist mutations.

## 3. Contracts

Production storage is `sql_queries.json` under `AppPaths.storageDirectory()`.
JSON has `version: 1`, `history`, and `saved` lists. History entries contain
`database`, `source`, UTC `executedAt`, and `success`. Saved entries contain
`database`, `name`, `source`, and UTC `updatedAt`.

History is newest-first and capped at 100. Saved names are unique per database;
saving the same name replaces its source. Mutations write and flush a temporary
file, replace the destination, then publish the new lists. The workbench
serializes writes through its busy state.

## 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| File absent | Return empty library |
| Invalid JSON/version | Propagate error without discarding existing file |
| Empty query name/source | Throw `ArgumentError` |
| File write/rename fails | Propagate filesystem error; keep visible lists unchanged |
| Same name in different databases | Retain both queries |

## 5. Good / Base / Bad Cases

- Good: save, reopen, update, reopen, and read the updated source.
- Base: first SQL execution creates storage and records its actual outcome.
- Bad: mutate saved queries before a failed filesystem write and display a
  success state that will disappear on restart.

## 6. Tests Required

`test/sql_query_library_test.dart` verifies reopening, replacement, deletion,
history clearing, invalid-file preservation, and failed-write state consistency.

## 7. Wrong vs Correct

Wrong: modify `_saved`, then try to write the file.

Correct: construct the next list, persist it, then replace `_saved` only after
the write succeeds.
