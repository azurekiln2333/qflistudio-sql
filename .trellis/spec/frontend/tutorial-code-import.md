# Tutorial and Example Imports

## 1. Scope / Trigger

The offline content UI lives in `../qfli_studio_core`. Changes to code import
cross page state, filesystem writes, project registration, and editor history.
Use `CodeSnippet` and `CodeImportService` for both lesson and example details.
Outer pages use MD3 list tiles with titles and summaries; source belongs in detail.

## 2. Signatures

```dart
typedef CodeImportResult = ({Project project, String path});

CodeImportService.openInEditor({
  required ExampleCode example, required String fileName, String? location,
}); // Future<CodeImportResult>
CodeImportService.importIntoProject({
  required Project project, required ExampleCode example,
  required String fileName, bool overwrite = false,
}); // Future<CodeImportResult>
ProjectStore.createProjectFromExample({
  required String name, required ExampleCode example,
  String? location, String? fileName,
}); // Future<ProjectResult>
```

## 3. Contracts

- HomePage passes ProjectStore, AuthStore, and SettingsStore to both content tabs.
- CodeSnippet imports `controller.text` when editable, otherwise `example.code`.
- Direct editor import creates a registered snippet project under app storage.
- New project import writes the selected code and custom entryFile before
  registration. Remove the generated default entry; preserve companion resources.
- Existing project import follows its template directory and preserves its entry.
- Success opens EditorPage with the absolute imported path as initialOpenPath.
  Restore old tabs first, then activate that path. Without a requested path,
  restore the previous active tab.

## 4. Validation & Error Matrix

| Condition | Required behavior |
| --- | --- |
| Invalid filename, traversal, controls, reserved name | Keep dialog open; write nothing |
| Cancel or rejected replacement | Preserve inputs, files, and navigation |
| Existing file | Require explicit confirmation and a successful backup |
| Failed backup | Preserve original file and remove staging files |
| Failed new source/config/registry write | No success; remove this import's new directory |
| Missing or cloud target | Reject import into that project |
| Saved example read fails | Retain bundled catalog and show localized error; do not overwrite unread saved data |

## 5. Good / Base / Bad Cases

- Good: edited example imported as `exercise.sql` opens that exact source file,
  even if the destination previously had another active tab.
- Base: omitted filename uses the template basename and selected example code.
- Bad: returning a success after only creating the project, or importing the
  bundled source when the displayed controller contains edits.

## 6. Tests Required

Run `flutter test --no-pub test/content_code_import_test.dart
test/studio_profile_test.dart` from the shared package. Assert exact file content,
entry metadata, automatic navigation, imported-file activation, cancellation,
collision backup/rejection/failure, rollback, and persistence of saved examples.
Exercise 320px and 1280px layouts with 2x text scaling.

Asset and AppPaths caches must resolve outside each widget test's fake clock.
Install asset mocks for each test and evict/reload mocked asset cache entries.
Real filesystem work and isolate work need tester.runAsync; route animations
need a mount frame followed by elapsed animation time.

## 7. Wrong vs Correct

Wrong: restore history and return immediately whenever old tabs exist.

Correct: restore the tabs, open and activate an explicit initialOpenPath, then
fall back to history.activeFile only when no path was requested.

Wrong: replace a destination directly after confirmation.

Correct: stage the complete source, back up the original, then rename the staged
file into place; abort and preserve the original if backup fails.
