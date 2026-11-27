<!-- TRELLIS:START -->
# Trellis Instructions

These instructions are for AI assistants working in this project.

This project is managed by Trellis. The working knowledge you need lives under `.trellis/`:

- `.trellis/workflow.md` — development phases, when to create tasks, skill routing
- `.trellis/spec/` — package- and layer-scoped coding guidelines (read before writing code in a given layer)
- `.trellis/workspace/` — per-developer journals and session traces
- `.trellis/tasks/` — active and archived tasks (PRDs, research, jsonl context)

If a Trellis command is available on your platform (e.g. `/trellis:finish-work`, `/trellis:continue`), prefer it over manual steps. Not every platform exposes every command.

If you're using Codex or another agent-capable tool, additional project-scoped helpers may live in:
- `.agents/skills/` — reusable Trellis skills
- `.codex/agents/` — optional custom subagents

Managed by Trellis. Edits outside this block are preserved; edits inside may be overwritten by a future `trellis update`.

<!-- TRELLIS:END -->

## Portable cloud-only workspace policy

These portable bullets are copied verbatim from the product workspace policy.
They apply to every agent and sub-agent working in this repository.

- Do not run local builds, tests, benchmarks, emulators, or native compilation.
- Do not run dependency installation, SDK installation, or dependency restore.
- Do not download build artifacts, installers, SDKs, or build caches to this workspace.
- Do not run Flutter, Dart, Gradle, CMake, Ninja, Xcode, Hvigor, or package-manager commands that generate output.
- Read and edit source locally. Inspect Git metadata and text without creating build or test outputs.
- Run validation through the repository's GitHub Actions workflows. Read results through GitHub API or log output.
- Keep artifacts on GitHub. Record immutable source revisions, run IDs, job conclusions, checksums, and signing limitations in Trellis.
- Keep durable Trellis tasks, specs, research, journals, and project instructions in version control. Keep local runtime/session state and secrets ignored.
- Use GitHub as the sole remote for migrated clones. Check both fetch and push URLs.
- Preserve another agent's work. Coordinate repository ownership and handoff through Herdr.
- Do not delete shared WSL distributions or old source workspaces without the owning coordinators' preservation decision.
- Folder names follow GitHub repository names. Shared core is `qflistudio-core`; its Dart package name remains `qfli_studio_core`.

## SQL-specific preservation and validation rules

- Resolve `qfli_studio_core` through `../qflistudio-core`; the editor path is `../qflistudio-core/vendor/re_editor` and the terminal path is `../qflistudio-core/vendor/xterm`. Declare both vendor dependency overrides in the consuming application. Do not modify the shared core from this repository.
- Core revision `8e031313ffc8d531c5a6b4d131f721f35da04c86` is the published migration pin authorized by the CORE_REF wave. Record the actual immutable revision used by each cloud run; core publication does not establish SQL validation success.
- Do not download build inputs or run local dependency resolution, product analysis, curriculum validation, resource generation, packaging, or signing. Use GitHub-hosted Actions runners.
- Only explicitly approved lightweight text lint may run locally. It is not product test evidence. Report the exact exit code and any baseline findings.
- Distinguish successful jobs from failed or skipped jobs. Packaging does not prove installation or device acceptance. Historical evidence does not validate the current source.
- Preserve existing tracked content, dirty owner changes, detached worktrees, and `build/mysql-port` pending owner review. An ignored directory is not permission to delete it.
- Keep local properties, signing material, credentials, backups, raw device data, logs, runtime/session state, dependency caches, and build outputs out of new commits. Existing tracked signing fields require a separate owner decision; ignore rules do not remove tracked content.
- The application's offline SQL policy is separate from development CI. Cloud-only validation does not authorize cloud database connections in the product.


改写中文技术文本时套用受控中文规则：一句一动作、主动语态、一词一义（同一概念全篇同一个词）、不用分号连接动作、句长（指令 ≤ 25 字、说明 ≤ 40 字）、去掉虚动词（进行 / 加以 + 名词）、套话（需要注意的是、在一定程度上）、营销形容词（无缝、强大、赋能、闭环）与含糊词（若干、一些、相关）； 不得改动情态（可能 / 也许）：置信度是内容。机械首查用 python <repo>/scripts/ste-lint-zh.py <文件>。
改写中文技术文本时套用受控中文规则：一句一动作、主动语态、一词一义（同一概念全篇同一个词）、不用分号连接动作、句长（指令 ≤ 25 字、说明 ≤ 40 字）、去掉虚动词（进行 / 加以 + 名词）、套话（需要注意的是、在一定程度上）、营销形容词（无缝、强大、赋能、闭环）与含糊词（若干、一些、相关）； 不得改动情态（可能 / 也许）：置信度是内容。机械首查用 python <repo>/scripts/ste-lint-zh.py <文件>。
