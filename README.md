# QFLISQLab
English | [简体中文](docs/README.zh-CN.md) | [繁體中文](docs/README.zh-TW.md)

QFLISQLab is an offline SQL editor and learning app for people who work with local databases.
SQL is a language for querying and changing database data.

## Features

- Create local databases and tables. Browse and edit supported data rows.
- Choose SQLite or the bundled Oracle MySQL server on supported platforms.
- Write and run SQL scripts in a worksheet. View ordered results and errors.
- Save queries and reopen query history.
- Inspect query plans, table columns, and indexes.
- Format SQL command words at the start of statements. Copy results as CSV (comma-separated values).
- Open SQL projects and saved workspaces in the built-in editor. Each project uses its own database.
- Learn with bundled tutorials and runnable SQL examples.

## Platforms

| Platform | Database engines |
| --- | --- |
| Android 9 or later (API 28+), 64-bit | SQLite and local MySQL |
| HarmonyOS / OHOS | SQLite and local MySQL |
| Windows | SQLite and local MySQL |
| Linux | SQLite and local MySQL |
| macOS | SQLite and local MySQL |
| iOS | SQLite only |

## Getting started

The steps use the Chinese labels shown in the app.

1. Open **数据库** (Databases) to create or select a local database.
2. Open **SQL** and enter a query.
3. Select **执行** (Run) to view the results.
4. Save queries you want to reuse.
5. Open **教程** (Tutorials) or **示例** (Examples) to learn SQL.

## Privacy

The app works offline with local databases, without a cloud account or connections to cloud or remote databases. On HarmonyOS, clipboard permission enables pasting, and network permission enables same-device MySQL sharing.

## Not supported

- Remote or cloud database connections.
- Web SQL execution.
- An interactive `mysql` or `sqlite3` shell.
- SQL breakpoints or step debugging.

## Related projects

- [QFLIStudio](https://github.com/azurekiln2333/qflistudio-next)
- [Rust app](https://github.com/azurekiln2333/qflistudio-rust)
- [Notes app](https://github.com/azurekiln2333/qflistudio-note)
- [QFLIStudio Core](https://github.com/azurekiln2333/qflistudio-core)

## License

QFLISQLab uses [GNU GPL v3.0](LICENSE).
Bundled native components keep their own licenses and notices. See [third-party notices](docs/development.md#upstream).

Developer documentation: [docs/development.md](docs/development.md)
