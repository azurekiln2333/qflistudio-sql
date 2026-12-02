# QFLISQLab
[English](../README.md) | [简体中文](README.zh-CN.md) | 繁體中文

QFLISQLab 是一款離線 SQL 編輯與學習應用，適合使用本機資料庫的使用者。
SQL 是用來查詢和修改資料庫資料的語言。

## 功能

- 建立本機資料庫和資料表，瀏覽並編輯支援的資料列。
- 在支援的平台選用 SQLite 或內建 Oracle MySQL 伺服器。
- 在工作表編寫並執行 SQL 指令碼，查看有序結果與錯誤。
- 儲存查詢並查看查詢記錄。
- 查看查詢計畫、資料表欄位與索引。
- 格式化 SQL 語句開頭的命令詞。將查詢結果複製為 CSV 文字（逗號分隔值）。
- 在內建編輯器開啟 SQL 專案和已儲存的工作區。每個專案使用獨立資料庫。
- 使用內建教學和可執行範例學習 SQL。

## 平台

QFLISQLab 支援 Android、HarmonyOS、Windows、Linux、macOS 和 iOS。

| 平台 | 資料庫引擎 |
| --- | --- |
| Android 9 以上（API 28+），64 位元 | SQLite、本機 MySQL |
| HarmonyOS / OHOS | SQLite、本機 MySQL |
| Windows | SQLite、本機 MySQL |
| Linux | SQLite、本機 MySQL |
| macOS | SQLite、本機 MySQL |
| iOS | 僅 SQLite |

## 快速上手

以下步驟保留應用中的實際中文標籤。

1. 開啟 **数据库**（資料庫），新增或選取本機資料庫。
2. 開啟 **SQL** 並輸入查詢。
3. 點選 **执行**（執行），查看查詢結果。
4. 儲存需要重複使用的查詢。
5. 開啟 **教程**（教學）或 **示例**（範例）學習 SQL。

## 隱私

應用離線使用本機資料庫，不使用雲端帳號，也不連線至雲端或遠端資料庫。HarmonyOS 會要求剪貼簿權限供貼上，並要求網路權限供同機 MySQL 共用。

## 不支援

- 連線至遠端或雲端資料庫。
- 在 Web 上執行 SQL。
- 使用互動式 `mysql` 或 `sqlite3` 命令列。
- 設定 SQL 中斷點或逐步除錯。

## 相關專案

- [QFLIStudio](https://github.com/azurekiln2333/qflistudio-next)
- [Rust 應用](https://github.com/azurekiln2333/qflistudio-rust)
- [筆記應用](https://github.com/azurekiln2333/qflistudio-note)
- [QFLIStudio Core](https://github.com/azurekiln2333/qflistudio-core)

## 授權

QFLISQLab 採用 [GNU GPL v3.0](../LICENSE)。內建原生元件保留各自的上游授權與聲明，詳見[開發者說明](development.md#upstream)。

開發者文件：[docs/development.md](development.md)
