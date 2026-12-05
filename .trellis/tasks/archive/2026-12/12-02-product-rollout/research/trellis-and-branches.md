# Trellis 与分支研究报告

> Initial research snapshot before the planning files were completed. The
> current PRD/design/implementation plan supersede the task-template gaps
> below. Main verified context manifests at 9/12 entries with exit code 0.
> The user-authorized rollout permits direct documentation pushes and green-PR
> code/workflow merges. Separate user permission for those actions is not needed.
> Main's follow-up read found only schema version, 61 relative template paths
> and SHA-256 values in .template-hashes.json. No private machine state appears.
> Its ignored status alone does not override the explicit metadata requirement.
> Preserve and track this verified metadata with scoped ignore exceptions in
> the implementation PR. Pi follow-up connection failures did not alter files.
> Git inventory also found all 61 referenced .claude/.pi files untracked. Do
> not stage those directories wholesale because the hash index mentions them.
> The tracked .codex/.agents assets remain the portable Codex context source.
> The later decision in metadata-review.md supersedes this snapshot's instruction
> to track .trellis/.template-hashes.json. Keep the generated index and its
> .claude/ and .pi/ inputs ignored as local update state. Publish the verified
> .trellis/.version with the reviewed ignore rules.

- 仓库：`E:/MyNewProjects/QFLIProjects/qflistudio-sql`
- 研究任务：`12-02-product-rollout`
- 研究范围：Trellis 产物、Git 分支、工作树、PR、发布证据
- 报告类型：只读研究
- 本报告作者只写入本文件

## 1. 已读材料

已读以下文件：

- `C:/Users/lichengyu/.codex/AGENTS.md`
- `AGENTS.md`
- `.trellis/workflow.md`
- `.trellis/tasks/12-02-product-rollout/prd.md`
- `E:/MyNewProjects/QFLIProjects/qflistudio-next/.trellis/tasks/12-02-product-rollout/prd.md`

源计划依据：`qflistudio-next` 的 `b0cd70cc0a6a08c437032249c9b1980d25a6b089`。
该提交标题是 `docs(trellis): move merged worktrees to the Temp recycle bin`。

### 1.1 b0cd70c 最新裁定

- 任务已经获得用户批准。
- 各主 agent 可直接创建本仓库任务。
- 代码和工作流改动必须先走分支和 PR。
- PR 检查全部成功后才能合入 `main`。
- 构建和测试必须在 GitHub Actions 运行。
- 临时路径必须位于 `E:/MyNewProjects/Temp/<repo>-<purpose>-20261202`。
- 合入后只能把临时工作树移入 `E:/MyNewProjects/Temp/ARecyclerBin/`。
- 回收动作使用 `git worktree move`。
- 不得自行删除回收目录中的内容。
- 仓库最终只保留 `main`。
- `icon/` 是用户图标源文件。
- `icon/` 不得删除或提交。
- 应用仓库必须产出一个未签名 OHOS `.hap`。
- 应用仓库必须产出一个未签名 OHOS `.app`。
- 应用仓库必须产出 release APK。
- 应新增 `.github/release-artifacts.json`。
- SQL 的 OHOS bundleName 是 `com.azurekiln.qfli.sql`。
- SQL 的 profile secret 是 `OHOS_PROFILE_SQLAB`。

## 2. SQL 工作区当前状态

### 2.1 HEAD、分支和远端

- 当前分支：`main`
- HEAD：`30ceefa05b9f171f9bfd2391e375cf8b54dee06f`
- `origin/main`：同一 SHA
- HEAD 标题：`ci: pin the second shared core release`
- Fetch URL：`https://github.com/azurekiln2333/qflistudio-sql.git`
- Push URL：`https://github.com/azurekiln2333/qflistudio-sql.git`
- 未执行 fetch。
- 未执行任何 Git 写操作。

当前本地分支只有 `main`。
当前远端引用只有 `origin/main` 和 `origin/HEAD`。

### 2.2 工作树

当前只登记一个工作树：

```text
E:/MyNewProjects/QFLIProjects/qflistudio-sql
HEAD 30ceefa05b9f171f9bfd2391e375cf8b54dee06f
branch refs/heads/main
```

没有 SQL 临时工作树。
没有 SQL 分支工作树。

### 2.3 PR 状态

`gh pr list --repo azurekiln2333/qflistudio-sql --state all` 返回空列表。
当前没有打开 PR。
当前没有已关闭或已合并 PR 记录可供清理。

首次使用错误的仓库标识 `QFLIProjects/qflistudio-sql` 查询。
该标识不是远端仓库名。
远端实际仓库是 `azurekiln2333/qflistudio-sql`。

## 3. 工作区脏状态与归属边界

研究开始时的状态如下：

```text
 M .gitignore
?? .trellis/.version
?? .trellis/tasks/12-02-product-rollout/
?? icon/
```

这些路径在研究开始前已经存在。
本 worker 不把它们改写为实现变更。
本 worker 只新增本报告文件。

### 3.1 `.gitignore` 差异

差异只有两行。

- `.gitignore:107` 新增 `!/.trellis/.version`。
- `.gitignore:143` 新增 `!/.trellis/.version`。

这两行让版本标记通过 Trellis 的隐藏文件防护。
这属于可提交的持久规则候选。

当前未发现其他 `.gitignore` 差异。

### 3.2 `.trellis/.version`

- 路径：`.trellis/.version`
- 内容：`0.6.17`
- 当前状态：未跟踪
- 当前规则：已被 `.gitignore` 显式放行
- 对照仓库：`qflistudio-next` 已跟踪同名文件
- 对照内容：`0.6.17`

该文件符合 Trellis 0.6.17 的持久版本标记。
是否提交由主 agent 按逻辑变更单独决定。

### 3.3 `.trellis/.template-hashes.json`

- 路径：`.trellis/.template-hashes.json`
- 当前状态：被忽略
- 记录条目：61
- 当前文件匹配：61
- 当前文件不匹配：0

该文件记录平台模板哈希。
该文件属于 Trellis 管理状态。
该文件当前不是 durable tracked change。
不要把它与 `.trellis/.version` 混为一类。

### 3.4 `.codex/` 与 `.agents/`

`.codex/` 共 8 个已跟踪文件。
全部文件都存在。
没有未跟踪文件。

`.agents/` 共 46 个已跟踪文件。
全部文件都存在。
没有未跟踪文件。

已跟踪范围包括：

- `.codex/config.toml`
- `.codex/hooks.json`
- `.codex/agents/trellis-check.toml`
- `.codex/agents/trellis-implement.toml`
- `.codex/agents/trellis-research.toml`
- `.codex/hooks/`
- `.agents/skills/`

本次未发现 `.codex/` 或 `.agents/` 的 Git 跟踪缺口。
这些文件是仓库内的持久协作配置。

### 3.5 运行时与私有路径分类

`.trellis/.gitignore` 将下列内容归为本地状态：

- `.developer`
- `.current-task`
- `.runtime/`
- `.ralph-state.json`
- `.agents/`
- `.agent-log`
- `.session-id`
- `.plan-log`
- `*.tmp`
- `*.new`
- `__pycache__/`

仓库根 `.gitignore` 还忽略 Trellis 的 runtime、cache、logs、sessions、raw、build、dist、out、downloads、artifacts、backups、credentials 和 secrets 路径。
这些路径不能作为产品证据提交。

当前实际确认的管理状态文件是 `.trellis/.template-hashes.json`。
当前实际确认的用户源文件目录是 `icon/`。
`icon/` 不属于 Trellis 产物。

## 4. 现有产品流水线证据

### 4.1 PR 触发器

`.github/workflows/app-build.yml:6-7` 已声明 `pull_request`。
`.github/workflows/cloud-validation.yml:6-7` 已声明 `pull_request`。
`native-build.yml` 没有独立的 `pull_request` 触发器。
`native-build.yml` 由 `app-build.yml` 的 reusable workflow 调用。

### 4.2 Android

`tool/ci/app_build.py:722` 调用 Flutter Android APK 构建。
`tool/ci/app_build.py:866` 检查 `app-release.apk`。
`tool/ci/app_build.py:1117-1121` 将包命名为 Android `.apk`。
`.github/workflows/app-build.yml:272-280` 上传应用包 artifact。

Android 已有 release APK 构建路径。
`android/app/build.gradle.kts:118-122` 使用 debug signing config。
当前证据支持未签名或 debug 签名交付。
当前缺少中央签名仓接入证据。

### 4.3 OHOS

`tool/ci/app_build.py:723` 调用 `flutter build hap --release --no-codesign`。
`tool/ci/app_build.py:870` 检查 `entry-default-unsigned.hap`。
`tool/ci/app_build.py:1117-1121` 只生成 `.hap` 包名。
`.github/workflows/app-build.yml:272-280` 上传应用包 artifact。

`ohos/build-profile.json5` 的 `signingConfigs` 为空。
`ohos/AppScope/app.json5:2` 的 bundleName 是 `com.azurekiln.qfli.sql`。

当前未发现 `.app` 构建步骤。
当前未发现 `assembleApp` 调用。
当前未发现 `.app` artifact 上传路径。
OHOS `.app` 是当前产品要求的证据缺口。

### 4.4 发布契约

仓库没有 `.github/release-artifacts.json`。
中央签名仓无法读取 SQL 的包工作流契约。
该文件必须在产品编辑授权后补齐。

建议契约字段使用以下已确认值：

- `schema`: `1`
- `branch`: `main`
- Android workflow：`.github/workflows/app-build.yml`
- OHOS workflow：`.github/workflows/app-build.yml`
- OHOS bundleName：`com.azurekiln.qfli.sql`
- Android applicationId：`com.azurekiln.qfli.sqlab`
- OHOS profile secret：`OHOS_PROFILE_SQLAB`

artifact 名称和 `.app` 文件路径仍需主 agent 根据实现确认。

## 5. 现有云端证据

SQL `main` 的 HEAD 是 `30ceefa`。
该 HEAD 的应用包运行失败。

- Application packages
- Run ID：`46063488490`
- URL：`https://github.com/azurekiln2333/qflistudio-sql/actions/runs/46063488490`
- 结论：`failure`
- 失败 job：`Android native (armeabi-v7a)`
- 失败 job：`Native provenance handoff`
- 其余部分 job 成功或跳过

SQL `main` 的云验证运行成功。

- Cloud validation and input resolution
- Run ID：`46063488350`
- URL：`https://github.com/azurekiln2333/qflistudio-sql/actions/runs/46063488350`
- 结论：`success`
- `Workflow lint and Python contracts`：`success`
- `Flutter analysis and tests (hosted Linux)`：`success`
- `Resolve missing input hashes (cloud only)`：`skipped`

因此当前 main 不能报告为全工作流成功。
应用包失败证据阻塞产品 rollout 验收。

## 6. Trellis 任务证据缺口

SQL 任务文件仍是初始模板。

- `.trellis/tasks/12-02-product-rollout/task.json` 状态是 `planning`。
- `branch` 为空。
- `worktree_path` 为空。
- `scope` 为空。
- `relatedFiles` 为空。
- SQL 本地 `prd.md` 的 Requirements 是 `TBD`。
- SQL 本地 `prd.md` 的 Acceptance Criteria 是 `TBD`。
- `design.md` 不存在。
- `implement.md` 不存在。
- `implement.jsonl` 没有真实上下文条目。
- `check.jsonl` 没有真实上下文条目。

该任务尚未达到复杂任务的 implementation-ready 状态。
本研究不启动任务。
本研究不修改任务状态。

## 7. 授权后的分支清理计划

以下计划只描述后续动作。
本次研究没有执行清理。

### 7.1 先登记状态

1. 读取 `git status --short`。
2. 读取 `git branch -a`。
3. 读取 `git worktree list --porcelain`。
4. 读取 `gh pr list`。
5. 读取远端最新引用。

主 agent 先保存所有 dirty path。
主 agent 先确认每个 dirty path 的 owner。
主 agent 不把其他 agent 的修改加入清理提交。

### 7.2 处理已合入分支

1. 用 merge-base 或 cherry 证明分支已合入。
2. 先确认分支工作树没有未交接修改。
3. 在对应工作树执行 detached checkout。
4. 仅对 `E:/MyNewProjects/Temp/` 内的工作树执行 `git worktree move`。
5. 目标目录使用 `E:/MyNewProjects/Temp/ARecyclerBin/`。
6. 移动后再删除本地分支和远端分支。
7. 记录原路径、回收路径、分支名和最终 SHA。

工作树位于 `E:/MyNewProjects/Temp/` 之外时，只报告路径。
不得移动仓库外的工作树。
不得删除仓库外的工作树。
不得删除回收目录内容。

### 7.3 处理未合入分支

仍需工作的分支必须保留。
仍需工作的分支必须先开 PR。
PR 检查全部成功后才能合入 `main`。
已过时的分支先创建 `archive/<branch>` 标签。
标签 SHA 必须写入 Trellis 记录。
标签推送和分支删除需要主 agent 单独授权。

### 7.4 SQL 当前清理结论

SQL 当前没有非 `main` 分支。
SQL 当前没有分支工作树。
SQL 当前没有 PR。
SQL 当前没有需要清理的分支对象。
当前只需保留 `main` 和 `origin/main`。

## 8. 阻塞项与下一步

### 阻塞项

- 应用包云端运行失败。
- OHOS `.app` 产出尚未实现。
- `.github/release-artifacts.json` 尚未创建。
- 本地 SQL 任务 PRD 仍为 `TBD`。
- 复杂任务缺少 `design.md` 和 `implement.md`。
- 任务上下文清单为空。
- 当前工作区有其他 agent 或用户的未提交路径。

### 产品编辑授权后的最小顺序

1. 主 agent 确认并接管任务规划。
2. 主 agent 补齐 SQL 任务 PRD。
3. 主 agent 建立设计和实现计划。
4. 主 agent 单独处理 Trellis 0.6.17 持久产物。
5. 主 agent 修复 Android native producer 失败。
6. 主 agent 增加 OHOS `.app` 产出和 artifact。
7. 主 agent 增加 `.github/release-artifacts.json`。
8. 主 agent 在分支上开 PR。
9. GitHub Actions 全部成功后再合入 `main`。
10. 主 agent 重新读取 main 的全部 run 结果。
11. 主 agent 按授权计划处理分支和工作树。

## 9. 研究结论

SQL 当前只有 `main` 分支和一个主工作树。
SQL 当前没有 PR 或分支清理对象。
Trellis 0.6.17 的版本标记已生成但未跟踪。
模板哈希文件存在且 61 项全部匹配。
`.codex/` 和 `.agents/` 文件全部已跟踪。
`.gitignore` 有两行版本标记放行差异。
现有流水线已支持 PR 触发和 Android APK 路径。
现有流水线未证明 OHOS `.app` 和发布契约。
最近应用包 run 失败。
产品编辑和 rollout 验收仍被上述证据缺口阻塞。
