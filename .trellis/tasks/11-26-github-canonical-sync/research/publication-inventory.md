# Bounded source publication inventory

Recorded: 2026-11-27. Reviewer: Herdr `w62:p2`.
Active task: `.trellis/tasks/11-26-github-canonical-sync`.
Source HEAD: `77ccdd1913ea6992b482cb37726e24ad76d6ecec`.
Branch at inventory: `chore/sql-github-migration-20261126`.

## Authority, scope and method

Read `implement.jsonl`, `check.jsonl`, their referenced specifications/research, then the task PRD, design and execution plan. Read `D:/MyNewProjects/_orchestra/qfli-unified-migration.md` in full, including user approval of all plans on 2026-11-27 at 09:35, and the superseding continuation in `research/handoff-status.md`. The injected no-task breadcrumb does not require another task or consent gate for this assignment.

This worker writes **only this report**. Frozen application/native helper files are untouched. p1 verified their delivery hashes; this inventory does not repeat or supersede the p4 execution-contract review. p6 owns the unsigned OHOS profile, private-literal narrative redactions and signing disposition. p1 owns approved raw-file preservation moves and the eventual staging/publication decision.

Inspection used Git metadata, actual candidate paths and sizes, read-only PowerShell text searches, file reads, data-only JSON shape inspection and SHA-256 calculation. No repository Python source was executed or imported. No AST/compiler/product analyzer, local build/test/lint, dependency command, emulator, download, artifact retrieval, cleanup, commit, push or history rewrite ran. The portable no-local-execution policy overrides older commands found in historical specifications and research.

The candidate set was `git ls-files --cached` plus `git ls-files --others --exclude-standard`, deduplicated, with existence and size checked on disk. This includes tracked files despite ignore rules; it excludes ignored private backups, local properties, caches and runtime state. It is not a full-history, ignored-directory or forensic binary audit. No private identifier, credential, signing-path value or raw device payload is reproduced here.

## Initial candidate inventory

Initial read-only inventory, before the two additional p1 raw moves and peer follow-up notes:

| Measure | Count |
| --- | ---: |
| Cached tracked paths | 787 |
| Visible untracked paths | 138 |
| Unique candidate paths | 925 |
| Present regular files | 897 |
| Tracked paths already absent, pending deletion | 28 |
| Present candidate bytes | 17,348,484 |
| Present nonimage files scanned as text | 857 |
| Present PNG / ICO files | 39 / 1 |
| Symlink candidates found | 0 |

These are a timestamped working-tree inventory, not a final committed-tree count. Peer documents and redactions subsequently changed sizes/counts. The 28 initial missing paths became **30** after p1 preserved the additional test stdout and empty emulator capture. No missing path was silently counted as scanned content. No staged changes existed at the initial check.

| Initial present path group | Files | Bytes | Publication class |
| --- | ---: | ---: | --- |
| `.agents/` | 46 | 243,200 | Skill/reference Markdown |
| `.dsh/` | 4 | 11,865 | Selected project instructions |
| `.codex/`, `.opencode/`, `.trae/` | 116 | 732,921 | Existing tracked instructions, hooks and configuration |
| `.trellis/scripts/` | 28 | 408,784 | Newly visible Python source; bounded safety review below |
| `.trellis/spec/` | 32 | 151,437 | Specifications |
| `.trellis/tasks/` | 249 | 2,303,771 | Plans, metadata, source snapshots, curated reports and flagged captures |
| `.trellis/workspace/` | 3 | 16,664 | Durable journal/index Markdown |
| `.trellis/agents/`, config, workflow and ignore file | 5 | 51,685 | Portable authored tooling/configuration |
| `.github/` | 3 | 37,783 | Workflow source |
| `native/` | 114 | 10,320,467 | Native source, scripts, patches, headers and notices |
| `assets/` | 3 | 560,797 | Curriculum JSON and product icon |

Other present candidates were the root documents/configuration, Flutter/Dart source/tests, platform scaffolding, tooling and product resources. The whole present text candidate set, not only new files or filenames, received the signature scans described below. Existing Linux/Windows generated registrants and plugin CMake files, plus macOS `GeneratedPluginRegistrant.swift`, are tracked source scaffolding, not executable build output. They were not deleted merely because they are generated source.

### Large-file and binary/resource disposition

Every initial present file of at least 100,000 bytes was inventoried:

| Path | Bytes | Disposition |
| --- | ---: | --- |
| `native/third_party/sqlite/sqlite3.c` | 9,278,257 | Vendored SQLite 3.50.0 amalgamation C source; exact size-gate allow required |
| `native/third_party/sqlite/sqlite3.h` | 661,913 | Upstream public header source |
| `assets/content/sql_tutorials.json` | 343,909 | Authored shipped curriculum |
| `ohos/entry/src/main/resources/base/media/icon.png` | 336,097 | Product artwork, visually inspected; not a device screenshot |
| `.trellis/tasks/10-22-offline-ide-completeness/research/curriculum-drafts/bundled-host-results.json` | 237,301 | Curated source/hash/case report, not raw database records |
| `.trellis/tasks/10-22-offline-ide-completeness/research/curriculum-drafts/cli-host-results.json` | 237,274 | Same bounded report class; historical host-only evidence |
| `assets/content/sql_examples.json` | 192,421 | Authored shipped examples |
| `macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_1024.png` | 102,994 | Platform icon, visually inspected; not a device screenshot |

No present candidate exceeded 20 MiB. No present path matched the unified directive's hard-forbidden binary/package, dependency-cache, root-build-directory or machine-local filename classes. No candidate archive, installer, SDK or database file was found. The 40 present image/icon paths are platform/product resource paths, not newly exposed Trellis screenshots. This is not a claim that every binary metadata field received forensic inspection.

The sole present size/extension/directory gate-allow candidate is:

```json
{"path":"native/third_party/sqlite/sqlite3.c","reason":"Reviewed vendored SQLite 3.50.0 amalgamation C source (9,278,257 bytes), required by the offline native runtime. This is an upstream source input with its existing notice, not a compiled binary, downloaded build artifact or local build output."}
```

Raw-byte SHA-256: `76d2bc5ce0038e5805f420f4ce6abde81ab880aac122b930923f4411dd84aaec`.
The source header identifies the SQLite amalgamation and upstream notice. No archive or build was generated to establish this classification. The allow entry is a recommendation for p1's reviewed gate request, not an authorization to bypass its checks.

## Content findings and dispositions

### Secret-pattern coverage

Read-only content searches covered the 857 initially present nonimage files, including large source/report files and existing tracked files. Searches included private-key blocks, GitHub PAT forms, AWS/Google key forms, Slack/Stripe/Linear token forms, credential-bearing URLs, literal Bearer/JWT forms, environment credential assignments and quoted password/key/token assignments. Additional searches covered signing fields, long encoded blobs, hardware identifiers, private-LAN transport references, user-home signing paths and raw-capture shapes. Search output was restricted to paths, line numbers, counts and finding classes.

- No private-key block, GitHub token, scanned cloud/service-key form, credential URL, literal Bearer/JWT or long base64 payload was detected in that bounded text set.
- The initial literal-password matches were the known populated fields in `ohos/build-profile.json5` and test fixtures in `integration_test/mysql_native_test.dart:160` and `test/mysql_sharing_controller_test.dart:107`. The latter two occur in synthetic/local test contexts; no operational credential was established. Their values are not reproduced.
- Broad token-name searches also matched SQLite parser token assignments, CLI terminology, environment-variable references and test/mock fields. Those names are not themselves credentials.
- `tool/ohos/sign_audit_hap.ps1` contains a public OpenHarmony SDK test-identity signing recipe. It is source, not private signing material. This does not authorize local signing or establish release/device trust.
- Email-shaped curriculum strings are authored fixtures. Historical Git-attribution context remains in `.trellis/tasks/10-15-sql-release-readiness/research/git-publication.md:20`; it is an attribution/identity reference, not a token finding. No email value is reproduced or newly approved for a different use here.

Pattern absence is not a proof that no secret exists in any encoding, binary, ignored path or historical commit. The initial signing exposure proves that filename exclusions alone were insufficient. Whole-history and credential validity/rotation decisions remain outside this inventory.

### Delivered-path privacy follow-up

The initial content scan found actual signing/password fields and machine paths in `ohos/build-profile.json5`, and a hardware identifier in `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md`. Exact path/type/line candidates were sent to p1 and p6 without values. p6's bounded readback identified the duplicate hardware identifier and a private certificate filename component as well.

P6 reports that all seven narrative originals were privately copied without overwrite and SHA-256 verified before edits. p1 authorized private-literal-only redaction across that preserved set. Extra preservation did not authorize deletion of narrative content. The agreed final paths/locations are:

| Repo-relative path | Finding type / original location | Bounded disposition |
| --- | --- | --- |
| `ohos/build-profile.json5` | Populated signing passwords/configuration and machine paths | Current source now has empty `signingConfigs`, no product signing reference; product/module/build modes retained |
| `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md` | Hardware identifier at 89 and 121 | Replace only the repeated identifier |
| `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md` | Private signing-store directory at 26 and concrete certificate filename component at 28 | Replace only private path components |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-final-hap-audit.md` | Private signing-certificate path at 81 | Replace only path value |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-native-rebuild-plan.md` | Private signing-certificate path at 57 | Replace only path value |
| `.trellis/tasks/10-15-sql-release-readiness/research/platform-report.md` | Private signing-certificate path at 113 | Replace only path value |
| `.trellis/tasks/11-17-github-app-builds/research/mobile-app-build-inputs.md` | Four private material paths at 351–352; private signing-store directory at 399 | Replace only private path components |
| `.trellis/tasks/11-17-github-app-builds/research/apple-app-build-inputs.md` | Initial path-pattern match at 357 | False positive: sibling product source reference with line range; retain unchanged |

**Scoped privacy disposition: resolved in the delivered current-source bytes.** At 2026-11-27 14:32 +08:00, independently matched all eight profile/narrative hashes from p6's frozen delivery, with zero mismatches. Read the complete unsigned profile and the final disposition note. Rechecked only the delivered paths and flagged line locations: the original hardware-ID/private signing spans are placeholders, including both directory placeholders at mobile line 399; the Apple source reference is unchanged. No scanned private-key/token, actual hardware-ID, concrete user-home signing-path or populated signing-password match remains in those nine delivered files. No broader source scan was repeated.

The source profile has zero signing configurations, zero product signing references, three build modes, one entry module and no machine-absolute path. P6 reports exact original-minus-signing equality and zero unexpected narrative line changes; this worker did not read the preserved secret originals or independently reverify backup bytes. Credential revocation/rotation, existing published history/artifacts and device trust are not resolved by this current-source cleanup.

Independently verified delivered snapshot:

| Path | SHA-256 |
| --- | --- |
| `ohos/build-profile.json5` | `d12a0a3d18f477a27a87283a26e071aea350a0dfd8c92853ba3f6b8f09145568` |
| `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md` | `1e8ae86fc4e1f1f77039ee434bb4d01be6725af83547c36a4754d453fa29b867` |
| `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md` | `e3635fa7e01c58cc9aaf3ee70f832d2e7668e2305ed5a5669d6c26dae39aedc0` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-final-hap-audit.md` | `8beabc3edadd3c1e8224ec62093cafd63bb2c07a68256de8d9487b1202a08edc` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-native-rebuild-plan.md` | `04b0b8280375e75bc5c91fee7c7d549ae82c941657081c465698360f2ddcdaca` |
| `.trellis/tasks/10-15-sql-release-readiness/research/platform-report.md` | `8d426e87dd5be84eb9bde4f621807374e911ed09f88de10f72444356bf29c1c4` |
| `.trellis/tasks/11-17-github-app-builds/research/mobile-app-build-inputs.md` | `5b62866c7f20147047009da90c8b42cb778959d05b27a7360149f3618e1b010d` |
| `.trellis/tasks/11-17-github-app-builds/research/apple-app-build-inputs.md` (unchanged) | `a1a1f6718e95b63c0974f6c1017dce83ad9becc2d8755f8a5b59b62301ef6c73` |
| `research/signing-source-disposition.md` (this task) | `4316d475cf5ffc79ec8d86a246e68e46402b0a9342e49ea4822a4fa168c61a94` |

Private-LAN endpoints and emulator/transport target references also occur in historical technical narratives. They are not authentication material or unique hardware identifiers established by this scan. They were not reproduced here or treated as reasons for mass deletion. Repository/SDK paths and historical backup/build references likewise are not embedded copies of those outputs. Preserve the technical context; use a separate explicit owner decision if publication policy is extended to network-topology or author-attribution metadata.

## Raw captures: exact removal set, not extension-wide deletion

P1 reports private preservation with matching SHA-256 for **30** tracked capture paths. Their absence and pending deletions were observed in Git metadata; this worker did not open the 28 already-moved original raw payloads or inspect the private backup. P1's backup-byte verification is owner evidence, not independently rerun here. The additional test stdout was read while still present; the emulator error file was confirmed empty.

All paths below are relative to `.trellis/tasks/10-15-sql-release-readiness/research/`:

```text
android-curriculum-apk-build.log
android-curriculum-apk-x64-build.log
android-production-release-final.log
android-release-run.png
build-ohos-final-core8b33443.log
curriculum-native-analyze.log
curriculum-native-coverage.log
curriculum-native-host-tests.log
curriculum-packaged-exercise-validation.log
curriculum-short-socket-analyze.log
curriculum-source-exercise-validation.log
device-curriculum-run.log
device-mysql-native-run.log
device-production-final-check.log
device-sql-native-run.log
device-sql-workbench-run.log
device-window-request.txt
final-core8b33443-analyze.log
final-core8b33443-repository-analyze.log
final-core8b33443-tests.log
flutter-analyze-final.log
flutter-test-final.log
full-repository-analyze-final.log
mysql-host-curriculum-review.log
native-host-regressions.log
ohos-native-rebuild-final.log
terminal-offline-analyze.log
terminal-offline-tests.log
curriculum-flutter-tests.txt
emulator-5582.log.err
```

`curriculum-flutter-tests.txt` was actual raw local test stdout, not an authored report. `emulator-5582.log.err` was a zero-byte generated capture missed by a suffix-only `*.log` inventory. Both were exact action candidates sent to p1, not moved by this worker. Their preservation brings 26 log files plus the screenshot/window capture and these two outputs to 30.

Keep `.trellis/tasks/10-15-sql-release-readiness/research/raw-evidence-preservation.md` and the approved deletions together in the eventual reviewed commit. The exact-path ignore exception exposes the Markdown note without exposing neighboring raw paths. It records all 30, preservation limits, retained historical conclusions and current GitHub validation requirements. The paths remain in the index/history until p1 commits the removals; no history rewrite is authorized.

## TXT/JSON classification: retain authored and curated progress

The baseline index contains **24 research JSON/TXT paths**. At the final raw disposition, 22 remain: 15 TXT and seven JSON. The other two are the preserved `device-window-request.txt` and `curriculum-flutter-tests.txt`. Task metadata JSON and JSONL context manifests are separate durable source classes.

### Retain source/review snapshots and historical baseline inventories

- `.trellis/tasks/09-30-local-mysql-workbench/research/baseline/native__CMakeLists.txt`: source snapshot, not a CMake build directory.
- `.trellis/tasks/10-12-sql-lesson-curriculum/research/prose-review.txt`: rendered authored lesson/source review snapshot, including synthetic SQL/expected answers, not captured user data.
- `.trellis/tasks/10-15-sql-release-readiness/research/baseline-git-status.txt` and `.trellis/tasks/10-22-offline-ide-completeness/research/baseline-git-status.txt`: bounded historical ownership/preservation path inventories, not product execution logs.
- `.trellis/tasks/10-15-sql-release-readiness/baseline-status.txt`: additional baseline path inventory outside `research/`; retain for the same preservation purpose.

### Retain four small historical curriculum summaries

Under `.trellis/tasks/10-15-sql-release-readiness/research/`:

- `curriculum-asset-validation.txt`
- `curriculum-coverage.txt`
- `curriculum-drift-proof.txt`
- `curriculum-validation.txt`

These retain bounded counts, skip reasons and authored-source/asset comparison conclusions. They are curated historical progress, unlike the raw time-prefixed test stdout removed above. Their claims were not rerun and do not validate the current migration.

### Retain seven authored coordination notes

Under `.trellis/tasks/10-22-offline-ide-completeness/research/`:

- `audit-package-ready-1022.txt`
- `audit-ready-capfix.txt`
- `audit-signing-handoff.txt`
- `catalog-count-correction.txt`
- `coordination-brief.txt`
- `coordination-progress-1022.txt`
- `umbrella-owner-query.txt`

Read as authored handoff/readiness/queue/correction notes, not raw device captures. Old results, counts later corrected elsewhere and local artifact references are historical context, not current build permission or current acceptance evidence. The signing handoff describes public SDK test identity constraints, not embedded private keys.

### Retain seven curated JSON evidence records

Under `.trellis/tasks/10-22-offline-ide-completeness/research/`:

| Path suffix | Classification |
| --- | --- |
| `14u-unsigned-artifact-acceptance-20261026.json` | Authored bounded acceptance/disposition and provenance limits |
| `14u-unsigned-artifact-independent-review-20261026.json` | Structured resource/ELF/hash comparisons; preserves failed original results and separate verdict |
| `audit-package-inspection.json` | Structured artifact/library/asset hashes, counts and execution limitations |
| `audit-package-capfix-inspection.json` | Same structured evidence for the later bounded artifact |
| `curriculum-drafts/bundled-host-results.json` | Draft source hashes and per-case IDs/digests/results; host-only scope |
| `curriculum-drafts/cli-host-results.json` | Equivalent independent host-case report |
| `mysql-loopback-final-review-source-20261026.json` | Source paths/hashes, authored-test inventory and explicit unrun gates |

All seven were inspected as data; none was executed. The two 237 KB reports were not skipped because of size. Data-only shape checks found no raw `stdout`/`stderr`/device-ID fields or scanned token/private-key signatures. Their artifact/source/SDK path references are provenance, not embedded binaries or production database contents. These are intentionally retained curated reports even where generated by an inspector; do not infer that all generated JSON is disposable.

## Newly exposed Trellis Python source: publication safety only

All **28** visible Python files (408,784 bytes) received full-text secret/private-literal/encoded-blob marker searches plus import, definition, command and local-state reference inventory. Selected relevant boundaries were read directly, including `hooks/linear_sync.py`, `common/safe_commit.py`, `common/task_utils.py`, `common/paths.py`, `common/cli_adapter.py`, `common/session_context.py` and `add_session.py`. This is not a line-by-line execution/security-correctness review and no module was imported, compiled or run.

- No matching embedded secret, owner absolute user-home/workspace literal, private-LAN literal, email literal or long encoded payload was found in the 28-file source set.
- The two HTTP URL references are public issue references in `common/cli_adapter.py`, not embedded authenticated endpoints.
- References to `.developer`, `.runtime`, session identifiers and config files are generic source paths/names, not checked-in session contents. Representative ignore inspection keeps `.trellis/.developer`, `.current-task`, `hooks.local.json`, `.template-hashes.json`, `.runtime/` and Python caches excluded.
- `hooks/linear_sync.py` is executable integration **source**, not a capture or credential file. It reads local ignored configuration and invokes `linearis`; its sync path can transmit PRD text if deliberately invoked/configured. No such invocation occurred. The inspected portable config has commented hook examples, not active Linear commands or credentials. Do not describe publication review as authorization to enable the integration.
- Task/session/developer/Git helpers can write state, stage/commit or run configured hooks when executed. Publication-safe source is not permission to invoke them during a frozen read-only audit. `safe_commit.py` explicitly documents avoiding forced inclusion of ignored runtime/backups. Correctness of that mechanism, hook containment, auto-commit behavior and CLI options is outside this assignment.

Raw-byte source snapshot; path suffixes below are relative to `.trellis/scripts/`:

| Path suffix | Bytes | SHA-256 |
| --- | ---: | --- |
| `__init__.py` | 105 | `1242be5b972094c2e141aecbe81a4efd478f6534e3d5e28306374e6a18fcf46c` |
| `add_session.py` | 57,453 | `e2f46af58a6c8f651d45347467182bf622f0fd8c6cac9e0f36744393055ebb96` |
| `common/__init__.py` | 2,810 | `f258cd873681dc5a4d71db0dd71d10fd78656de55bec96418d6702503c16e87d` |
| `common/active_task.py` | 31,824 | `63d5bc308ac4939fde8923775ced2a76125a4dbbd868b23b6c2857bfbace3bbf` |
| `common/cli_adapter.py` | 33,397 | `5d6bd9d6f5c631e7e792db7dd343351317f9643bc87b73a9a98abd51cefb4307` |
| `common/config.py` | 15,702 | `9a042d6f0e25a33a567510760e87c1e389af14a41faf1daeb1190a00f3df7f5e` |
| `common/developer.py` | 5,230 | `be6c0a37e80684441607f39bab0e8acbbd1e18da5f0849cf7e49beca309adc57` |
| `common/git.py` | 7,308 | `5605b71662e524b47632030d9db9245121a5cba85b5521eeb524ed464d840ff5` |
| `common/git_context.py` | 3,074 | `fa30ced454f1a91ffc9f8b2abeb32225e3447cbdc90bad783797374eba07265d` |
| `common/io.py` | 5,650 | `041f5f05d6af020a910995d027bcaa14cded1e465957e29aed0e457ca19da837` |
| `common/log.py` | 1,119 | `471df6895cfac80f995edebbf9974f6b7440634b7a688f28b8331c868bc0f3cf` |
| `common/packages_context.py` | 7,868 | `efe158d7c99c2268851d0216fbb08de22836e418a8dbeb73575b8cc249eed7b7` |
| `common/paths.py` | 16,415 | `d8586d4d3f9bb2dd46b7f11b0f038b5340d283f41b6fa2c76bb8235c13bbb0b7` |
| `common/safe_commit.py` | 11,841 | `262ad740552279fe6ec6a2a9865b2965ce2448577cf973a4d702dfe2f5f91f04` |
| `common/session_context.py` | 28,217 | `a6550aa11cb543f7195f66a1ab1f09572d1cf94be5505cfb23edd928ff2ba836` |
| `common/task_context.py` | 16,752 | `9a2c9f81a2c57b0bb6bb15065a44970a33a18f55411a32dc6a7634b83ad46e56` |
| `common/task_queue.py` | 5,009 | `0be61f713462b1fe4574927c82fc4704e678afe72dcb9813543aedf2f9e9e0c5` |
| `common/task_store.py` | 76,058 | `ef33b6326afb146543538420d1e7b714becc7a21f6e74e562c19618c7eda4230` |
| `common/task_utils.py` | 18,507 | `35f544317a95e98d05fe089794071482175739e8c1f3b3b0228dae48602ffe90` |
| `common/tasks.py` | 3,814 | `87aca6b73ec4524450cfff8e2ae561b1f2e53bd62a185f036a7a2d484d90c8a2` |
| `common/trellis_config.py` | 8,322 | `f1fc705ec463b0b9c163672dc9e50f10d29da967775a1900429205f7c4fcb51c` |
| `common/types.py` | 2,951 | `9962081cc2608fb9d1deb32c6880e336f62cdca6b338e7ae813304701e155ee9` |
| `common/workflow_phase.py` | 8,113 | `146b69c1ec0e628aeb720d3e34d8333f16050225037fe4233da9bbc4d4ac99c1` |
| `get_context.py` | 318 | `af3ea7cd563a453227cf2cb4ab04d667390046b7febfac2217348d0892781f4b` |
| `get_developer.py` | 446 | `84c27076323c3e0f2c9c8ed16e8aa865e225d902a187c37e20ee1a46e7142d8f` |
| `hooks/linear_sync.py` | 7,676 | `cfc270b7ff775caa5b2434823c45414a3b37f9ba2aa1e293a26daef9fd2e577a` |
| `init_developer.py` | 1,054 | `0943f1c240993649ab89b91a2c5b379e84daa8c53b35f0490774bff05a552873` |
| `task.py` | 31,751 | `7c2aa32f74fd645ed29b6c53d197fb512ba9f2e219f73c85ff6c368498d447f9` |

The 46 newly visible `.agents` Markdown files, four selected `.dsh` documents, two Trellis agent instructions, portable config/workflow, new specifications, task plans/manifests and journals are durable source candidates. Their actual bytes received the bounded publication scans, rather than inheriting a pass solely from their extension. This does not assert their every instruction is current, their hooks work, or they override repository cloud-only rules.

## Bounded conclusion and remaining gates

- **Publication inventory:** candidate classes, large-file gate exception, 30 exact raw removals and 22 retained research JSON/TXT records are explicitly dispositioned. No blanket deletion, force-add, ignored-directory cleanup or peer-source edit is requested. The newly exposed 28 Trellis Python sources have no detected prohibited payload in this bounded review; execution correctness is unverified.
- **Current-source privacy: bounded static PASS at the delivered snapshot above.** Known profile/narrative findings were narrowly remediated and the nine final hashes independently matched. No additional concrete prohibited payload was established in the reviewed candidate set. This is a bounded source-publication safety result, not an exhaustive security certification or authorization to publish an old index/history copy. Existing history/artifact exposure and credential rotation remain separate owner matters.
- **Publication procedure:** p1 must include the curated preservation note, approved removals/redactions and durable source in the reviewed commit, keep runtime/private material excluded, and include the SQLite source reason in the orchestra allow request. Final staged/committed tree, clean `main`, remote/push gate and source/target equality are not established by a working-tree inventory.
- **Product acceptance: NOT MET.** Truthful partial source publication is distinct from six-platform acceptance. Oracle ARMv7 remains blocked by the upstream 64-bit requirement; the v7 lock is unresolved; core `476a30acee21dc486ee2849dd8064a7be665e4d5` is a tested baseline, not the final migration SHA. Current-source hosted native/app/installer/source-member/candidate/intermediate execution is unproven. Signing/install/device/store acceptance, full Linux dependency closure and non-Android intermediate limitations remain explicit. Historical native/bootstrap/host reports do not validate these uncommitted bytes.

Frozen after the delivered-path follow-up on 2026-11-27 at 14:32 +08:00. Final path/hash/scope is sent through Herdr to p4 and p1. Only this report was written by the inventory worker. No source execution or cloud-pass claim accompanies this delivery.
