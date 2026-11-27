# Signing source disposition and frozen delivery

Recorded: 2026-11-27 14:24 +08:00. Owner: Herdr `w62:p6`.
Active task: `.trellis/tasks/11-26-github-canonical-sync`.
Source HEAD: `77ccdd1913ea6992b482cb37726e24ad76d6ecec`.
Disposition: **scoped current-source preservation complete; static evidence only**.

## Authority and boundary

Read both context JSONL manifests and their references, then the PRD, design,
execution plan, integration review and handoff. Read
`D:/MyNewProjects/_orchestra/qfli-unified-migration.md` in full, including the
2026-11-27 09:35 all-plan approval. Its steps 5 and 6 exclude credentials and
preserve private content outside the repository. P1 explicitly authorized this
current-source unsigned profile and then the seven preserved narratives below.
P1 confirmed that all-seven authorization supersedes earlier inventory-only
limits for the two signing-store directory locations.

This delivery changes the root OHOS profile, six narratives and this note.
The seventh narrative was inspected and retained unchanged. No other source,
helper, entry profile, workflow, inventory, integration review, journal or task
metadata was edited. P1 owns raw-record moves and publication. No task was
created or activated: the assigned existing task is already `in_progress`.

No local builds, tests, product analysis, signing, dependency commands, SDK
commands, downloads, artifact retrieval, commit, push, history rewrite, rotation,
worktree cleanup or deletion ran. Private originals were copied, not deleted.
No credential or actual device identifier is reproduced in this note.

## Private preservation

Private backup root:
`D:/MyNewProjects/_migration-backup/qflistudio-sql-20261127/signing/`.

- The pre-existing `build-profile.original.json5` was independently compared
  with the original source before editing. Both were 2,045 bytes with SHA-256
  `898090821e7387a494d9fb332ba04405296170fed09086ccfff1d2941f66e598`.
- All seven narrative originals were copied without overwriting to
  `narratives/<repo-relative path>` beneath that private root. All seven source
  and destination SHA-256 comparisons matched before narrative edits.
- Backup originals remain outside Git and were not changed by redaction.
  They are preservation copies, not published artifacts or a portable secret
  store. Access, retention, credential activity and any future rotation remain
  owner responsibilities.

| Preserved original, repository-relative path | Original SHA-256 |
| --- | --- |
| `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md` | `7e30df06486f289f4b04ba79edca29e67b351c263256d30c421cb7abd327be19` |
| `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md` | `b5ac02d6f8e055d210191b2d131a02524aeb9bfb1c76a5a1983b8faa8e7ca596` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-final-hap-audit.md` | `f258399cd128d6b14f291580723622e93378354a5cb4d46833eb6b352066c34f` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-native-rebuild-plan.md` | `0e439cd6d98553a6e91b6a77a51e0c9bc7e23aeee660e0bc04ae16b1b8f18138` |
| `.trellis/tasks/10-15-sql-release-readiness/research/platform-report.md` | `b06ceb9c7a0e3f47babb882a19d9ded85376629fcd57627bb09c46b1c3fff86a` |
| `.trellis/tasks/11-17-github-app-builds/research/mobile-app-build-inputs.md` | `b8d52743871346193ec82aa9760edb3102e7bb2e2af6b1decdb28c1a4690169f` |
| `.trellis/tasks/11-17-github-app-builds/research/apple-app-build-inputs.md` | `a1a1f6718e95b63c0974f6c1017dce83ad9becc2d8755f8a5b59b62301ef6c73` |

## Portable unsigned OHOS profile

Inspected the cloud generation contract before editing:

- `tool/ci/app_build.py:425-434`: `sanitize_ohos_profiles` copies its inputs,
  sets `app.signingConfigs` to an empty list, removes product `signingConfig`
  and `compileSdkVersion`, and narrows the generated entry ABI to arm64-v8a.
- `:437-450`: `unsigned_ohos_checkout` requires a GitHub-hosted runner and
  clean checkout profiles before generation. It does not copy original
  signing material into reports. Stage calls it at `:625`.
- `:722`: the OHOS build uses `--no-codesign`. Its signing classification at
  `:40` is unsigned and requires signing before device installation.
- Read the hosted-only sanitizer fixture at `tool/ci/test_app_build.py:125-133`.
  The fixture was not executed and the helper was not imported or run.

`ohos/build-profile.json5` now has `app.signingConfigs: []` and no product
`signingConfig`. Both populated signing material blocks and their machine-local
references are absent. No placeholder credential, substitute identity, runner
secret or new signing path was introduced.

The source retains the original default product, compatible SDK `5.1.0(18)`,
target SDK `6.1.1(24)`, HarmonyOS runtime, debug/profile/release modes, entry
module, relative source path, target and product mapping. Exact text comparison
against the preserved original, with only the signing array emptied and product
signing property removed in memory, matched the complete new file. Parsed
non-signing structures also matched. The original had no `compileSdkVersion`.

The entry profile and its two declared source ABIs remain unchanged. CI may
still narrow its generated checkout entry profile under the existing helper
contract. This migration changes the committed unsigned baseline, not that
runner-only generation contract. No SDK build has verified the new baseline.

## Narrative dispositions — paths and categories only

Line numbers refer to the preserved originals; narrative line counts and line
endings remain unchanged. Redactions replace only the identified literal spans.
Technical findings, error codes, missing-material conclusions, SDK examples,
source references, history and signing/device acceptance limits remain intact.

| Repository-relative path | Original lines | Disposition |
| --- | --- | --- |
| `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md` | 89, 121 | Replaced both occurrences of the same actual hardware UDID with `<redacted-device-udid>`. The second was a proposed profile field value, not an unrelated template ID. Public SDK identities, documented placeholder commands and technical feasibility limits remain unchanged. |
| `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md` | 26, 28 | Replaced the concrete user-home signing-store directory and its complete private signing-file stem with descriptive placeholders. The `.cer`, `.p7b` and `.p12` absence findings remain. This was a private signing location, not an illustrative SDK install path. |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-final-hap-audit.md` | 81 | Replaced the actual user-home certificate path with `<private-signing-directory>/application.p12`. Kept the signing error and missing-material result. |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-native-rebuild-plan.md` | 57 | Same private certificate-path redaction. Retained the product source path, build failure and unsigned rebuild findings. |
| `.trellis/tasks/10-15-sql-release-readiness/research/platform-report.md` | 113 | Same private certificate-path redaction. Retained historical platform results and blocked signing/device acceptance. |
| `.trellis/tasks/11-17-github-app-builds/research/mobile-app-build-inputs.md` | 351, 352, 399 | Replaced four concrete signing-material path/pattern spans and two private signing-store directories. Retained configuration field names, product/SDK settings and generic SDK/local-property examples. Line 399 describes private stores, not an SDK illustration. |
| `.trellis/tasks/11-17-github-app-builds/research/apple-app-build-inputs.md` | 357 | **Unchanged false positive.** The absolute candidate is a sibling product `tool/ci` source reference with a line range. It is neither a private signing-material path nor a user-home location. Preserved the unsigned archive/non-installability discussion. |

### Three originally requested signing narratives

- `.trellis/tasks/10-22-offline-ide-completeness/research/audit-signing-handoff.txt`:
  unchanged. It describes the public SDK test identity and historical package
  digest; bounded review found no actual credential, private signing path or
  hardware identifier requiring replacement. Its unchanged SHA-256 is
  `b62f22cfcdccad1417641787f22bae98aeb584c248a0bccc40fd384c806c9b29`.
- `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md`:
  private directory/stem redacted as above. No password value or private-key
  content was found. Existing public bundle labels and absence findings remain.
- `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md`:
  both actual device-ID occurrences redacted as above. SDK certificate aliases,
  expired template facts, illustrative SDK paths and password placeholders are
  not private credential values and remain unchanged.

These narrative statements describe their historical source state. They do not
claim the old populated signing profile still exists in this working tree.
No mass deletion or wholesale rewriting of historical Markdown was performed.

### CI documentation sentence disposition

`native/CI.md` is outside this delivery's write ownership and was not edited by
p6. At final readback, `native/CI.md:267-271` already states that p6 sanitized the
tracked source after private preservation and separates that baseline change
from hosted-runner generation. The former sentence claiming the tracked profile
is unchanged is no longer present in that section. The current wording matches
this delivery; documentation-owner provenance and review remain with p1/p3/p4.
P1 has also updated `.trellis/spec/backend/native-ci.md`. Current readback
requires credential-free source and separates runner profile generation from
historical signing remediation. It no longer claims the tracked profile is
unchanged. Both documentation statements now match this delivery; p6 did not
edit either document.

## Frozen source manifest

These are SHA-256 values of the delivered working-tree bytes, not Git object
IDs or evidence of a cloud build. Seven approved narratives were reviewed;
six were edited and the Apple narrative stayed byte-for-byte unchanged.

| Repository-relative path | Frozen SHA-256 |
| --- | --- |
| `ohos/build-profile.json5` | `d12a0a3d18f477a27a87283a26e071aea350a0dfd8c92853ba3f6b8f09145568` |
| `.trellis/tasks/10-22-offline-ide-completeness/research/sql-debug-signing-feasibility.md` | `1e8ae86fc4e1f1f77039ee434bb4d01be6725af83547c36a4754d453fa29b867` |
| `.trellis/tasks/10-22-offline-ide-completeness/research/14u-signing-readiness-20261026.md` | `e3635fa7e01c58cc9aaf3ee70f832d2e7668e2305ed5a5669d6c26dae39aedc0` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-final-hap-audit.md` | `8beabc3edadd3c1e8224ec62093cafd63bb2c07a68256de8d9487b1202a08edc` |
| `.trellis/tasks/10-15-sql-release-readiness/research/ohos-native-rebuild-plan.md` | `04b0b8280375e75bc5c91fee7c7d549ae82c941657081c465698360f2ddcdaca` |
| `.trellis/tasks/10-15-sql-release-readiness/research/platform-report.md` | `8d426e87dd5be84eb9bde4f621807374e911ed09f88de10f72444356bf29c1c4` |
| `.trellis/tasks/11-17-github-app-builds/research/mobile-app-build-inputs.md` | `5b62866c7f20147047009da90c8b42cb778959d05b27a7360149f3618e1b010d` |
| `.trellis/tasks/11-17-github-app-builds/research/apple-app-build-inputs.md` (unchanged) | `a1a1f6718e95b63c0974f6c1017dce83ad9becc2d8755f8a5b59b62301ef6c73` |

This note's final hash is sent separately through Herdr to avoid a self-hash.

## Bounded readback and limitations

- Scoped original/current text comparisons returned zero unexpected changed
  lines across all seven narratives. Counts and line endings were preserved.
  The hardware replacement covers both matching occurrences. All other literal
  replacements are confined to the spans described above.
- Root profile comparison returned exact equality to original-minus-signing.
  It has no populated signing configuration or product signing selector.
- Scoped `git diff --check` exited **0**. Git emitted existing LF-to-CRLF
  conversion notices; no whitespace finding was reported. This is Git/text
  inspection, not a product test or cloud validation result.
- Only English literal placeholders changed in narratives. No Chinese technical
  text was rewritten, so controlled-Chinese lint was not run or claimed.
- Unedited dependency/profile hashes remained unchanged on final readback:
  `ohos/entry/build-profile.json5` =
  `b847ef9d4fa0ba1910d1219cd23888d78684b53f3b805bc483272efd62658e1b`;
  `tool/ci/app_build.py` =
  `eb2be8f26f4b6f5d4dadd2ccfc5d1cf6de4faea21060ace3710ac8608ae4fb8b`;
  `tool/ci/test_app_build.py` =
  `a9c4785724ff5f18e6eaa9f4331095b39dee2363a0c4820ce987d89d1f804528`.
- No new cloud run exists for this delivery. This does not establish successful
  packaging, signing, installation, device execution or six-platform acceptance.
- Current-tree sanitization does not remove index/history copies or previously
  published artifacts. Credential activity is unknown. Rotation/revocation,
  history removal and artifact disposition require separate owner decisions.
  No history rewrite, secret reuse or revocation was attempted.
- The scope is now frozen for p1, p2 and p4. They own publication inventory,
  independent integration review and any next dispatch. No broader scan or
  release/publication approval is implied.
