# Research: User README facts and migration

- Query: Establish the facts, names, paths and preservation plan for the three user READMEs requested by rollout section 5.
- Scope: Internal source and documentation inspection, plus read-only GitHub release metadata.
- Date: 2026-12-02.
- Output owner: Native Trellis research agent. This report is the only file written.

## Findings

### Product name and audience

Use **QFLISQLab** as the identical title in all three languages, without the package name.
All three required sources agree:

| Source | Evidence |
| --- | --- |
| OHOS application label | `ohos/AppScope/app.json5:8` resolves `app_name`; `ohos/AppScope/resources/base/element/string.json:5` is `QFLISQLab`. |
| Android label | `android/app/src/main/AndroidManifest.xml:3` is `QFLISQLab`. |
| Flutter title | `lib/main.dart:21` and `lib/sql_app.dart:49` use `StudioProductCatalog.sqlab`; the read-only sibling `../qflistudio-core/lib/services/studio_profile.dart:42` defines `QFLISQLab`. |

A suitable one-sentence introduction is: “QFLISQLab is an offline SQL editor and learning app for people who work with local databases.”
SQL can be explained once as the language used to query and change database data.

### Existing user capabilities

These are present in the inspected source. Do not copy the old README's implementation details into the new user text.

| User capability | Source anchors and limits |
| --- | --- |
| Create local databases and tables, browse data, and edit supported rows | `lib/sql_workbench_page.dart:509`, `:922`, `:1541`, `:1860`. SQLite grid editability depends on row identity. |
| Run SQL with local SQLite or bundled MySQL | `lib/main.dart:30` sets offline mode; `lib/sql_workbench_page.dart:1353` exposes the engine selector; `:1373` names SQLite and local MySQL. MySQL availability varies by platform. |
| Write and run SQL project files | `lib/sql_projects_page.dart:112` opens the shared editor; `:278` provides the create-project action; `lib/main.dart:26` configures SQL templates and `:35` restricts extensions to `.sql`. |
| Save queries and reopen query history | `lib/sql_query_library.dart:63` stores both independently of the engine; `:71` sets the history limit to 100; `lib/sql_workbench_page.dart:2158`, `:2265`, `:2294` expose them. The limit need not appear in the short README. |
| Inspect query plans, columns and indexes | `lib/sql_tools_tab.dart:183`, `:185`, `:375`, `:739`. SQL plan inspection does not run the worksheet statement. |
| Copy query results as CSV | `lib/sql_tools_tab.dart:573`, `:577`. This is result copying, not a claim that SQLite supports database export. |
| Learn with bundled tutorials and runnable examples | `lib/sql_content_repository.dart:19`, `:20`, `:51`; `lib/sql_home_shell.dart:214` and following inject the app-owned catalog. Use “bundled tutorials and examples” unless counts are rechecked from the actual JSON. |
| Use the built-in terminal for SQL files | `lib/main.dart:39` and `.trellis/spec/frontend/sql-terminal-offline.md:10`. Do not promise an interactive mysql/sqlite3 client or SQL cancellation. |

Use five to eight feature bullets. Prefer the eight capabilities above, combining CSV with query results if the text needs seven.

The navigation names are `数据库`, `项目`, `功能`, `教程`, `示例` (`lib/sql_home_shell.dart:50`).
The English/Taiwan readmes can explain these labels in their own language while retaining actual Chinese labels for the first-use steps.
The shell itself hard-codes those names. `lib/sql_app.dart:51` now resolves the system locale for shared controls, so do not repeat the old blanket claim that the entire UI is fixed to `zh-CN`.

### Stale README claims to avoid

- `README.md:65` and `README.en.md:34` say retained editors and named workspaces are pending. Current `lib/sql_app.dart:34`, `:46`, `:48` installs the retained editor. `lib/sql_projects_page.dart:125` and `:223` expose saved workspaces. Preserve old acceptance history in developer notes as dated history, not as the current user-facing feature status.
- `README.en.md:136` and `:140` use obsolete sibling folder names. Current project policy uses `../qflistudio-core`, with editor and terminal overrides under its `vendor/` folder.
- Old readmes mix platform source support, historical host tests, old package evidence, device acceptance and signing. Keep those distinctions in developer notes. Do not advertise a tested installer or store release from those records.
- SQLite schema/export restrictions remain real: `lib/sql_workspace_repository.dart:88` and `:89` return false. MySQL returns true at `lib/mysql_workspace_repository.dart:62` and `:65`. Do not generalize the MySQL structure/export buttons to SQLite.

### Platforms and release metadata

Source-level SQLite targets are Android, iOS, Windows, Linux and macOS (`lib/sqlite_ffi.dart:66`), plus the OHOS native channel (`.trellis/spec/frontend/sql-terminal-offline.md:27`). Web SQL is unsupported.

The compact user platform list can name Android, HarmonyOS/OHOS, Windows, Linux, macOS and iOS, with SQLite-only iOS behavior and the Android 64-bit restriction made explicit. Android `minSdk` is at least 28 (`android/app/build.gradle.kts:98`), corresponding to Android 9. The native Oracle port's 64-bit restriction is documented in `native/mysql/android/README.md:3`.

`gh release list --repo azurekiln2333/qflistudio-sql --limit 10 --json tagName,name,isDraft,isPrerelease,publishedAt` returned `[]` during this research.
There is no GitHub release to link as an existing download. The implementation owner should recheck release metadata immediately before publication. Getting-started steps should begin with opening the installed app, not inventing a download/install path.

### Privacy and permissions

- `lib/main.dart:30` sets `isOffline: true`.
- `lib/sql_engine_preference.dart:27`, `:33`, `:84` disable cloud MySQL and map an old cloud choice to SQLite without connecting.
- `ohos/entry/src/main/ets/entryability/EntryAbility.ets:65`, `:76`, `:113` reject agreement/browser/login requests.
- `ohos/entry/src/main/module.json5:36` requests exactly `INTERNET` and `READ_PASTEBOARD`. The clipboard rationale is `ohos/entry/src/main/resources/base/element/string.json:17`.
- `lib/mysql_sharing_controller.dart:49` binds sharing to `127.0.0.1`; `:71` limits the feature to OHOS. `.trellis/spec/frontend/sql-terminal-offline.md:38` explains that INTERNET permits user-requested same-device MySQL sharing, not remote connections.
- The Android main manifest declares no `uses-permission`. This source fact does not establish the final merged manifest, so avoid a universal “no network permission” claim.

Recommended scope for the two privacy sentences: local database processing requires no cloud account or remote database connection; HarmonyOS requests clipboard access for pasting and network permission for same-device MySQL sharing.

### Screenshots and licenses

The repository image inventory contains app icons and launch images, not a user screenshot. Omit the screenshot section. Keep user-owned `icon/` untouched.

`LICENSE:1` is GNU General Public License version 3. Use “GNU GPL v3.0” with the relative LICENSE link. Existing material identifies SQLite as public domain and requires MySQL/OpenSSL notices. `native/mysql/android/export-runtime.sh:26` copies MySQL's license, `:28` copies OpenSSL's license, and `:30` copies the NDK notice. `native/CI.md:40` and `native/mysql/README.md:109` describe accompanying notices and source materials.

For the short README, link one third-party notice sentence to a dedicated section of `docs/development.md`. That developer section should link existing native documentation and preserve the upstream notices/source obligation. Do not invent a repository NOTICE file or claim all components use GPL v3.

### File inventory and path migration

Current root files are `README.md` (Simplified Chinese), `README.en.md` (English), and `README.zh-TW.md` (Traditional Chinese). A `docs/` directory does not exist yet.

Required final readmes:

- `README.md`: English default.
- `docs/README.zh-CN.md`: Simplified Chinese.
- `docs/README.zh-TW.md`: Traditional Chinese with Taiwan terminology.

Use `git mv` for the old Traditional Chinese file during the implementation phase. Preserve the old English README's unique developer material before replacing its role; moving it to `docs/development.md` is a natural preservation option. The implementation owner controls all Git changes and one-file commits.

Current active old-path links occur in the three language-selector lines (`README.md:3`, `README.en.md:3`, `README.zh-TW.md:3`). No `.github` workflow references a README path or `ste-lint` today. Numerous Trellis history files mention the historical filenames and old lint commands; keep literal historical evidence accurate. Rewrite actual navigation links when necessary, and record the filename mapping in the new task instead of falsifying dated command evidence.

Language links must match rollout section 5.1 exactly. Files under `docs/` use `../LICENSE` and `../` for root images or source links. The final developer-documentation link in a translated README targets `development.md` from `docs/`.

### Developer material to preserve

`docs/development.md` needs a deliberate union of the three old readmes, retaining source languages and all unique facts. Avoid duplicating contracts already maintained under `.trellis/spec/`; use links for their full details.

| Current material | Destination treatment |
| --- | --- |
| Agent/cloud-only rules (`README.md:12`) | Link AGENTS and cloud-execution spec; keep the prohibition on local product execution visible before historical command examples. |
| Product internals, application IDs, versions, entry points (`README.md:42`) | Developer overview. Correct current folder names without erasing dated versions in evidence. |
| SQL grid identity, engine budgets, diagnostics, transaction semantics, terminal flags (`README.md:51`, `:85`, `:97`, `:111`) | Link workbench/native/diagnostics/terminal specs; preserve distinct numerical bounds and transaction cautions not stated in the linked contract. |
| Native platform/runtime and historical host/device records (`README.md:125`, `:234`; `README.en.md:226`) | Dated validation/history section. Keep run/source limitations and unsupported features explicit. |
| Sibling setup, build/check/audit commands (`README.md:157`, `:173`, `:183`; `README.en.md:129`, `:148`, `:186`) | Developer setup and hosted-validation sections. English contains unique commands absent from the Chinese versions. All execution remains hosted under current policy. |
| Native source and port links (`README.md:192`) | Relative links to `../native/` documents. |
| Offline policy and OHOS sharing details (`README.md:204`; `README.en.md:209`) | Link terminal/offline and Oracle OHOS specs; preserve the same-device-only permission rationale. |
| Curriculum creation, counts, denominator and build_content --help side effect (`README.md:217`; `README.en.md:271`) | Curriculum development section and content spec link. Preserve the warning that --help still rewrites assets. |
| License/source distribution requirements (`README.md:263`; `README.en.md:290`) | Third-party components section, linked from each user README. |

Do not silently retain old statements as current status when source now contradicts them. Label old acceptance observations with their historical date/context, and keep the current rollout result separate.

### Proposed shared outline (about 60–75 lines per README)

1. Title `QFLISQLab`, exact language selector, one-sentence introduction (5–7 lines).
2. Features: seven or eight source-backed user actions (10–14 lines).
3. Platforms: six native platforms, Android minimum/64-bit condition, iOS SQLite constraint (8–12 lines).
4. Getting started: open the app; create/select a database from 数据库; open SQL and enter a query; choose 执行 and inspect results; save the query or open 教程/示例 (8–12 lines).
5. Privacy: the two sentences described above (4–6 lines).
6. Not supported: remote/cloud databases, Web, SQL breakpoint/step debugging, interactive mysql/sqlite3 shell; at most four bullets (6 lines).
7. Related projects: link QFLIStudio family repository `qflistudio-next`, a small selection of sibling applications, and `qflistudio-core` labelled **QFLIStudio Core** (5–7 lines).
8. License: GNU GPL v3.0 link plus third-party notice link (4–5 lines).
9. Final developer-documentation link (1 line).

Write English first, Simplified Chinese second, Traditional Chinese third. All three must carry the same facts and section sequence. Use the requested `中文-顺` mode: natural sentences, active voice, no action-joining semicolons, explanation sentences at most 40 Chinese characters, and no space after Chinese sentence punctuation. Use Taiwan terms such as 程式、檔案、設定、軟體、資料庫、資料表、資料列、查詢、剪貼簿.

## Related specs and external references

- `.trellis/spec/frontend/sql-workbench.md`: actual navigation, database UI and saved-workspace behavior.
- `.trellis/spec/frontend/sql-content-repository.md`: app-owned bundled content.
- `.trellis/spec/frontend/sql-terminal-offline.md`: terminal and offline policy.
- `.trellis/spec/backend/sqlite-native-runtime.md`: engine constraints and native targets.
- `.trellis/spec/backend/mysql-ohos-runtime.md`: same-device sharing contract.
- `.trellis/spec/backend/sql-diagnostics.md`: diagnostic limits.
- `E:/MyNewProjects/Skill/asd-ste100-skill-zh/SKILL.md` and `references/writing-rules.md`: requested writing mode; read during research.
- Master rollout section 5 is the governing README structure and style reference; its supplied Standard Readme/GitHub guideline references were not fetched because the required structure is fully stated in the plan.

## Caveats / Not Found

- No source/product code, README, workflow, Git state or sibling-core file was changed. No local validation, dependency command, build, artifact download or CI dispatch ran.
- No release, user screenshot, dedicated third-party NOTICE file, or existing Chinese README CI step was found.
- This research inspected current text under the parent's acknowledged base. The parent owns exact main-revision verification and final hosted evidence.
- README rewriting must follow the rollout implementation; implementation remains a separate assignment.
