# SQL rollout design

## Pipeline boundaries

Extend tool/ci/app_build.py and the existing app/native/cloud workflows.
Keep immutable inputs, same-run native provenance and candidate-lock checks.
Resolve fresh native inputs on hosted runners; expired historical lock entries
do not prove current package output.

The supported Android matrix is arm64-v8a and x86_64. Remove ARMv7 from emitted
app/native requirements and align resolver/fixture expectations. Retain existing
unsupported-target history and upstream pointer-size guards. Native fan-in must
require every supported producer. No continue-on-error or placeholder packages.

native-build.yml gains a literal pull_request trigger. app-build.yml retains its
reusable invocation so its resolver can authenticate current-run producers.
Direct PR native execution may repeat builds; provenance must remain intact.
Existing iOS, desktop, Android and OHOS package checks remain enabled.

## Package outputs and release contract

Retain release APK assembly and current native/asset/signature checks.
Bind APK identity to com.azurekiln.qfli.sqlab and reject integration variants.

For OHOS, use the selected pinned toolchain's Hvigor after Flutter HAP assembly.
Run assembleApp with unsigned profiles. Require one current non-empty APP.
Inspect archive structure, bundle identity and nested HAP contents, then record
both HAP and APP in manifest.json and SHA256SUMS. Reject missing, ambiguous,
malformed, foreign-ID or inconsistent output. Keep signingConfigs empty.

The release descriptor uses app-build.yml, app-android-* and app-ohos-arm64.
Patterns are packages/*.apk, packages/*.hap and packages/*.app. Android keeps
both supported ABI artifacts; no new single-ABI distribution choice is needed.
Rename log artifacts to logs-${{ matrix.artifact }} so app-android-* matches
only APK artifacts. A hosted selector fixture must cover packages and logs.
Do not add signing secrets or claim device acceptance.

SQL's Android applicationId and OHOS bundleName differ by design. Preserve both
IDs. The central owner reported the independent identity check merged in
qflistudio-release PR #1 at 90cc3fd6f40fe256c9bab926520148d30d086633, with
successful PR run 46787186705. Its distinct-ID regression and acquisition cases
cover the consumer change. SQL still owns source descriptor and real package
acceptance; central consumer success does not establish SQL artifact output.

## UI and documentation

Change the controller's caught status-read error to
"服务状态读取失败。请刷新状态。". This reports the actual failure while retaining
the unknown status and retry action. Keep parser and lifecycle uncertainty.

README titles use QFLISQLab. Order: title/languages/intro, existing screenshot
only if available, features, platforms, getting started, privacy, unsupported
features where needed, related projects, license and developer-doc link.
Write English first, then Simplified Chinese, then Taiwan Traditional Chinese.
Preserve developer material in development.md with source/spec links.
Move README.en.md to docs/development.md and preserve the unique technical
material from all three old readmes. Move README.zh-TW.md with git mv.
Only working navigation references change; historical evidence keeps its paths.
README facts come from main, including existing workspaces and editor behavior.
No release currently exists; do not invent a release download.

## Ownership and sequencing

Main owns planning/spec/AGENTS records, integration, all Git operations and CI
tracking. Pi p2 owns helper/contracts, p3 workflows and resolver coordination,
p4 independent metadata/branch/full-scope review, p5 manifest and bounded UI
copy. Explicitly reassign files before another agent edits an owned path.
Native research/check agents can perform independent read-only reviews.

README is an independently verifiable documentation deliverable within this
task. It follows the package/API decisions and may use an isolated Temp
worktree. Its source facts remain limited to features on main.
Main serializes commits, pushes and merges across all workers.

## Validation and recovery

Product checks run exclusively on GitHub-hosted Actions. Read status/logs/API
metadata locally with gh. Verify current source/core/run/attempt associations.
Repair concrete failures on the branch and require green PR checks before merge.
Documentation-only records may go directly to main.

Commit each completed logical unit. Preserve unrelated dirty paths. If a
published change needs correction, use a new reviewed commit, not destructive
reset/clean. Recycle merged temporary worktrees after detach, then remove
branch refs. Keep archived obsolete branch tips on GitHub.
