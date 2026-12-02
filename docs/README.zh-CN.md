# QFLISQLab
[English](../README.md) | 简体中文 | [繁體中文](README.zh-TW.md)

QFLISQLab 是一款离线 SQL 编辑与学习应用，适合使用本地数据库的用户。
SQL 是用于查询和修改数据库数据的语言。

## 功能

- 创建本地数据库和数据表，浏览并编辑支持的数据行。
- 在支持的平台上选择 SQLite 或内置 Oracle MySQL 服务端。
- 在工作表中编写并运行 SQL 脚本，查看有序结果和错误。
- 保存查询并查看查询历史。
- 查看查询计划、表列和索引。
- 格式化 SQL 语句开头的命令词。将查询结果复制为 CSV 文本（逗号分隔值）。
- 在内置编辑器中打开 SQL 项目和已保存的工作区。每个项目使用独立数据库。
- 使用内置教程和可运行示例学习 SQL。

## 平台

| 平台 | 数据库引擎 |
| --- | --- |
| Android 9 及以上（API 28+），64 位 | SQLite、本地 MySQL |
| HarmonyOS / OHOS | SQLite、本地 MySQL |
| Windows | SQLite、本地 MySQL |
| Linux | SQLite、本地 MySQL |
| macOS | SQLite、本地 MySQL |
| iOS | 仅 SQLite |

## 快速上手

以下步骤保留应用中显示的中文标签。

1. 打开 **数据库**，新建或选择本地数据库。
2. 打开 **SQL** 并输入查询。
3. 点击 **执行**，查看查询结果。
4. 保存需要重复使用的查询。
5. 打开 **教程** 或 **示例** 学习 SQL。

## 隐私

应用离线使用本地数据库，不使用云账号，也不连接云或远程数据库。HarmonyOS 会申请剪贴板权限供粘贴，并申请网络权限供同机 MySQL 共享。

## 不支持

- 连接远程或云数据库。
- 在 Web 上运行 SQL。
- 使用交互式 `mysql` 或 `sqlite3` 命令行。
- 设置 SQL 断点或单步调试。

## 相关项目

- [QFLIStudio](https://github.com/azurekiln2333/qflistudio-next)
- [Rust 应用](https://github.com/azurekiln2333/qflistudio-rust)
- [笔记应用](https://github.com/azurekiln2333/qflistudio-note)
- [QFLIStudio Core](https://github.com/azurekiln2333/qflistudio-core)

## 许可证

QFLISQLab 使用 [GNU GPL v3.0](../LICENSE)。
内置原生组件保留各自的上游许可证和声明，详见[第三方组件说明](development.md#upstream)。

开发者文档：[docs/development.md](development.md)
