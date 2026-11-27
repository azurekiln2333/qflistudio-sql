# Frozen consumer xterm repair

## Scope and baseline

Frozen on 2026-11-27 from SQL `main` at `2bec36ea0c577ca02c6ce24acb99cd24b4815935`.
Implementation owner: Herdr `w62:p2`. Independent review: `w62:p4`. Integration/publication: `w62:p1`.
Owned paths are only `pubspec.yaml`, `pubspec.lock`, the existing package-root verification tuple in `tool/ci/app_build.py`, and this note. Peer changes remain untouched.

The coordinator reports that cloud run `45958672684`, Flutter suite job `140371148749`, compiled against `.pub-cache/hosted/pub.dev/xterm-4.0.0`. Reported symptoms include core `herdr.dart:908` num/int, missing `UnicodeV11`, and unhandled `TargetPlatform.ohos`. Those logs were not independently fetched by this implementation owner. Repair the consumer binding, not core casts, platform cases, or SDK settings. Core dependency overrides do not propagate to SQL.

## Immutable metadata and existing lock evidence

Read GitHub Contents API text at core revision `476a30acee21dc486ee2849dd8064a7be665e4d5`; no source archive or package bytes were downloaded. The canonical local sibling was absent, so no local core checkout was used or changed.

| Core path | Git blob SHA-1 | Raw text SHA-256 |
| --- | --- | --- |
| `vendor/xterm/pubspec.yaml` | `945265efdf167753bac5e0d84c89e59211fb39e0` | `bfbff9492cd6c1d9ff42ab80020005d892f0b85342d79b718b09fbf87fc95ece` |
| `pubspec.yaml` | `66fbd3089c1c915659782d84cb5f3eb979b25cba` | `ae1436bf879c551c50b06f2770f815f3b8a3fd6ec780db5b214ff1063206ae3f` |
| `pubspec.lock` | `54d498ab61eeb9e801e3f6c4ec9142d44007467e` | `344c297c144d70dc649a6be589eb0a5e57fb040bbf79df7053f1e5796deb96df` |

The vendored manifest declares `name: xterm`, `version: 4.0.0`, Dart `>=3.0.0 <4.0.0`, Flutter `>=3.19.0`, and runtime dependencies `convert`, `meta`, `quiver`, `equatable`, Flutter SDK, and `zmodem`. The pinned core manifest overrides xterm to `vendor/xterm`; its existing lock resolves that path at `4.0.0`.

SQL's published lock has 70 package records and no xterm record. Add the xterm path record with SQL-relative path and `direct overridden`, mirroring the existing re_editor convention. Add only the four missing runtime dependencies below. Their complete records, including hosted checksums, match the pinned core lock byte-for-byte after newline normalization. Existing `meta`, Flutter, typed_data, collection and async records already cover the shared dependencies; preserve them.

| Added hosted package | Existing core lock version | Existing core lock package SHA-256 |
| --- | --- | --- |
| `convert` | `3.1.2` | `b30acd5944035672bc15c6b7a8b47d773e41e2f17de064350988c5d02adb1c68` |
| `equatable` | `2.1.0` | `3bce007a596ff8b3119c45d68aaef631272537c03d30e5d4534dd24bf4c5eaa2` |
| `quiver` | `3.2.2` | `ea0b925899e64ecdfbf9c7becb60d5b50e706ade44a85b2363be2a22d88117d2` |
| `zmodem` | `0.0.6` | `3b7e5b29f3a7d8aee472029b05165a68438eff2f3f7766edf13daba1e297adbf` |

## Exact source delta

`git diff --stat` for the three source paths: **43 insertions, 1 deletion**. No existing lock record changes. The manifest adds two lines. The helper adds only the third tuple entry, retaining the existing missing-package, non-file URI and wrong-root failures.

```diff
diff --git a/pubspec.yaml b/pubspec.yaml
--- a/pubspec.yaml
+++ b/pubspec.yaml
@@ -26,3 +26,5 @@ dependencies:
 dependency_overrides:
   re_editor:
     path: ../qflistudio-core/vendor/re_editor
+  xterm:
+    path: ../qflistudio-core/vendor/xterm
diff --git a/pubspec.lock b/pubspec.lock
--- a/pubspec.lock
+++ b/pubspec.lock
@@ -49,6 +49,14 @@ packages:
       url: "https://pub.dev"
     source: hosted
     version: "1.19.1"
+  convert:
+    dependency: transitive
+    description:
+      name: convert
+      sha256: b30acd5944035672bc15c6b7a8b47d773e41e2f17de064350988c5d02adb1c68
+      url: "https://pub.dev"
+    source: hosted
+    version: "3.1.2"
   cross_file:
     dependency: transitive
     description:
@@ -65,6 +73,14 @@ packages:
       url: "https://pub.dev"
     source: hosted
     version: "1.0.9"
+  equatable:
+    dependency: transitive
+    description:
+      name: equatable
+      sha256: "3bce007a596ff8b3119c45d68aaef631272537c03d30e5d4534dd24bf4c5eaa2"
+      url: "https://pub.dev"
+    source: hosted
+    version: "2.1.0"
   fake_async:
     dependency: transitive
     description:
@@ -402,6 +418,14 @@ packages:
       relative: true
     source: path
     version: "1.0.0+1"
+  quiver:
+    dependency: transitive
+    description:
+      name: quiver
+      sha256: ea0b925899e64ecdfbf9c7becb60d5b50e706ade44a85b2363be2a22d88117d2
+      url: "https://pub.dev"
+    source: hosted
+    version: "3.2.2"
   re_editor:
     dependency: "direct overridden"
     description:
@@ -534,6 +558,21 @@ packages:
       url: "https://pub.dev"
     source: hosted
     version: "6.6.1"
+  xterm:
+    dependency: "direct overridden"
+    description:
+      path: "../qflistudio-core/vendor/xterm"
+      relative: true
+    source: path
+    version: "4.0.0"
+  zmodem:
+    dependency: transitive
+    description:
+      name: zmodem
+      sha256: "3b7e5b29f3a7d8aee472029b05165a68438eff2f3f7766edf13daba1e297adbf"
+      url: "https://pub.dev"
+    source: hosted
+    version: "0.0.6"
 sdks:
   dart: ">=3.11.5 <4.0.0"
   flutter: ">=3.27.0"
diff --git a/tool/ci/app_build.py b/tool/ci/app_build.py
--- a/tool/ci/app_build.py
+++ b/tool/ci/app_build.py
@@ -704,7 +704,8 @@ def build(context):
     package_config = json.loads(required_file(package_file).read_text(encoding="utf-8"))
     packages = {entry["name"]: entry for entry in package_config.get("packages", [])}
     for name, expected in (("qfli_studio_core", ROOT.parent / "qflistudio-core"),
-                           ("re_editor", ROOT.parent / "qflistudio-core/vendor/re_editor")):
+                           ("re_editor", ROOT.parent / "qflistudio-core/vendor/re_editor"),
+                           ("xterm", ROOT.parent / "qflistudio-core/vendor/xterm")):
         entry = packages.get(name)
         if not entry:
             raise RuntimeError(f"Resolved Dart package is missing: {name}")
```

## Frozen source identities

Raw SHA-256 values identify working-tree bytes. Git blob IDs identify clean-filtered repository content. Git reports LF-to-CRLF normalization warnings for the lock and helper; these are not product validation results.

| SQL path | Baseline Git blob SHA-1 | Frozen Git blob SHA-1 | Frozen raw SHA-256 |
| --- | --- | --- | --- |
| `pubspec.yaml` | `b54ed907e1b85f9a4f3871e637426ba6069c5e6b` | `9127b1fed7c43fb53dfea02fa8873f2039471326` | `7cb269c7c98045723afc7d793ca12add69d7945c84605d5603a37903b4109ae6` |
| `pubspec.lock` | `596243ce2cebb454ff78a5c2c88cea29461ad088` | `82ffd693ac3a911a24bd3f82627b8e20ae7e8864` | `55403a603e415f40e7d073f1766008260bf28e157097e9ab5c9e475f408af655` |
| `tool/ci/app_build.py` | `d261c42fe42de524dd593caecf57f774a2043b93` | `b7776888b3c527d5fce63830aa7f44a475958e9a` | `5ca8566b6b0e70c3aeaa4bfe010fb233fd011b607c6eef3ffe24628adda0ec29` |

## Static verification and delivery limits

- Scoped `git diff --check -- pubspec.yaml pubspec.lock tool/ci/app_build.py`: **exit 0**.
- The first note whitespace check found one trailing space in embedded diff context. That context line was removed. The repeated `git diff --no-index --check -- NUL <note>` returned exit 1 with no whitespace diagnostics: the note differs from NUL, as expected for a new file.
- Read-back/text comparison: all 70 baseline lock records remain unchanged; exactly `convert`, `equatable`, `quiver`, `xterm`, and `zmodem` are added. No duplicate package key was found.
- All four copied hosted package records match the immutable core lock. This is existing resolved-lock evidence, not a newly executed dependency resolution.
- `git diff --exit-code -- tool/ci/app_inputs.lock.json`: **exit 0**. Core baseline, migrationFinal and SDK input pins remain unchanged.
- No local product command, test, import, analyzer, dependency restore, pub get, build, package download, SDK change, or artifact generation ran. No core source was edited. No commit or push was made.
- P4 reviews the frozen four paths. P1 owns task/spec updates, commit, publication gate, hosted retry and target refresh. The repair has no hosted result yet. Core final migration SHA and six-platform acceptance remain pending.

The note's own raw SHA-256 is sent in the Herdr delivery rather than embedded in this file.
