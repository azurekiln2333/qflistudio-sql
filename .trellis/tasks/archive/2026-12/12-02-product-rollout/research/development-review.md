# Developer documentation migration review

## Decision

APPROVE the revised development.md for its separate documentation commit.
p5 resolved all five findings. The previous findings remain below as review
history. This approval does not require waiting for the three user READMEs.

Reviewed destination:
`E:/MyNewProjects/Temp/qflistudio-sql-readme-20261202/docs/development.md`.
Compared all three original READMEs at
`1a11dea88914fb48ea173d407a719b20e3865c9c`, the task artifacts and linked specs.
The initial findings use the 330-line draft reviewed on 2026-12-02. Re-review
used the revised 332-line document.

## Re-review result

- Line 24 now distinguishes Chinese navigation labels from system-localized
  shared controls.
- Lines 103, 111-114 and 181-185 describe existing macOS helper/signing source
  while retaining the separate unverified packaging/runtime boundary.
- Line 37 restores the original Chinese 100-entry history limit and its source.
- Lines 170-174 restore the Chinese native README caveat and link the current
  five-method runtime/diagnostics contracts.
- Lines 70-73, 92-95 and 221-227 now use scoped spec links for the duplicate
  diagnostics, SQLite-budget and offline contracts. Additional MySQL budgets
  link the client contract, and original Chinese transaction cautions remain.
- Newly added local spec and license targets exist. Old English command
  examples, revision-labeled acceptance records and curriculum side-effect
  warning remain intact.

No unresolved developer-document finding remains in this bounded review.

## Initial findings, resolved by p5

1. **Current locale scope is overstated (line 24).** The draft says the interface
   language is Simplified Chinese. `lib/sql_app.dart:51-54` resolves the system
   locale for shared controls, while the five SQL navigation labels remain
   Chinese. State those scopes separately. The prior README research explicitly
   identified this stale blanket claim.
2. **macOS implementation is incorrectly described as absent (lines 108 and
   177-180).** `native/mysql/desktop/README.md:55-57` and
   `.trellis/spec/backend/mysql-desktop-runtime.md:78-95` document committed
   helper bundle and signing integration. Link that current source contract and
   keep runtime/device acceptance separate. The old claim may remain within
   the clearly dated historical record; it must not remain current platform
   status outside that record.
3. **A unique Chinese fact was lost.** Both original Chinese READMEs state the
   query-history limit is 100. It is absent from the destination and its linked
   workbench spec; `lib/sql_query_library.dart:71` still defines `historyLimit =
   100`. Preserve this short note, retaining the original Chinese language as
   required by rollout section 5.4.
4. **The native-documentation caveat was lost (lines 170 and 320-323).** The
   original Chinese notes warn that `native/README.md` still describes only two
   NAPI functions even though the bridge exposes five. That file still contains
   the obsolete claim at line 7. Preserve the warning beside its link or direct
   readers to the authoritative five-method runtime spec. Editing the native
   README itself is outside this review's ownership.
5. **Detailed contracts still duplicate linked specs.** Rollout R9/section 5.4
   asks for links where a spec already owns the content. The detailed diagnostics
   contract at lines 68-75, SQLite budget contract at 94-100, and offline entry
   contract at 216-227 repeat linked diagnostics/runtime/offline specs. Replace
   those repeated details with scoped links, retaining unique values, original
   language notes, historical evidence and command examples that lack another
   authoritative destination.

The reviewer did not edit the document because p5 owns it. Main should commit
the explicit moved-file paths, preserving the separately staged Traditional
Chinese move.

## Preservation and link results

- Existing English build, audit, native-test and curriculum command examples
  survive. The developer policy explicitly confines product execution to hosted
  runners before those examples.
- Old acceptance statements have a source-revision label, and the
  build_content.py `--help` mutation warning survives.
- Sibling paths now name qflistudio-core and include the xterm override.
- All 19 local Markdown link targets in the inspected destination exist.
  Public web links were not fetched as part of this local migration review.
- The detailed Chinese terminal sandbox, offline account channel, curriculum
  denominator and row-storage-error contracts are covered by the linked specs.
- The source/core acceptance records stay separate from real package/device
  acceptance. No local execution result is inferred from this review.

## Verification

- Static text, Git-base comparison and local link-target inspection: complete.
- Lint, TypeCheck, Tests: not run locally under the cloud-only policy.
- Git writes, source changes, build/dependency commands and downloads: none.
- Only this review report was written.

## Separate user README review

The development-document approval above stands independently. The current user
README drafts still need the following small alignment edits before approval:

- Simplified Chinese line 15 omits saved workspaces, which appear in English
  line 15 and Traditional Chinese line 14.
- Traditional Chinese omits the short SQL definition present in English and
  Simplified Chinese line 5.
- Traditional Chinese line 15 combines independent project storage and learning
  in one feature bullet, and drops the explicit runnable-example qualifier.
  Mirror the English project/workspace bullet and separate tutorial/example
  bullet while keeping the eight-bullet limit.
- English and Simplified Chinese privacy sections have three sentences; master
  section 5.3 asks for one or two. Combine the two permission statements into
  one natural sentence with the separate paste/sharing purposes intact.
- English feature line 14 introduces CSV without its earlier short explanation,
  and “Normalize leading SQL commands” is technical wording for ordinary users.
  State the concrete user operation and explain CSV as table text consistently.

Review positives: the three files are 63/63/62 lines, have the required paths,
title, language selectors, section order, eight features and five start steps.
All 15 local file links resolve, and development.md contains the upstream
anchor. Actual Chinese UI labels are preserved in all three step lists. The
platform/engine tables align, including Android 64-bit/API 28 and iOS SQLite.
No build/CI/signing commands appear in the user guides. No release or screenshot
was invented. This is source/text review, not hosted validation evidence.
