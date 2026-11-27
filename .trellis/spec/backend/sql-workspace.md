# SQLite Workspace Boundary

## 1. Scope / Trigger

`SqlWorkspaceRepository` is the current SQLite implementation used by the grid.
It is groundwork for the final Oracle MySQL repository, not a MySQL dialect.

## 2. Signatures

`loadTable(databaseName, table, page, filterColumn, filter, sortColumn,
descending)` returns `SqlTablePage`. `updateCell` and `deleteRow` use one of its
`rowIds`, never a visible data cell as an implicit identifier.

## 3. Contracts

SQLite has three hidden row-id aliases: `rowid`, `_rowid_`, and `oid`.
Choose the first alias not shadowed by real column metadata, ignoring case.
Use the same choice when loading and mutating a row. Read `PRAGMA main.table_list`
metadata to detect `WITHOUT ROWID`; do not parse native error messages. If all
aliases are shadowed, or `wr` is 1, return `editable: false` and empty `rowIds`.

Use bound parameters for cell values and filters. A truncated native result is
an error for fixed-offset table paging; displaying it as a full page would skip
undisplayed rows on the next page.

## 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| User column named `rowid` | Use an unshadowed alias for hidden row identity |
| Hidden row identity unavailable | Read-only grid |
| Invalid filter/sort column | Reject before querying |
| Update/delete affects other than one row | Report stale row error |
| Native page truncated | Report display-limit error |

## 5. Good / Base / Bad Cases

- Good: two rows have equal visible `rowid` text; editing one changes only one.
- Base: a normal INTEGER primary-key table uses its hidden row identifier.
- Bad: bind a visible `rowid` value to `WHERE rowid = ?` and update multiple rows.

## 6. Tests Required

`integration_test/sql_native_test.dart` checks actual SQL round-trips, nullable
parameters, grid mutation, row-id shadowing, and `WITHOUT ROWID` read-only state.

## 7. Wrong vs Correct

Wrong: hardcode `SELECT rowid, *` for every SQLite table.

Correct: select an unshadowed alias from schema metadata and use that alias for
both row loading and mutation.
