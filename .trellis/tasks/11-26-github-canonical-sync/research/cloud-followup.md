# Cloud follow-up and consumer dependency repair

## Published parser repair

The gate published `2bec36ea0c577ca02c6ce24acb99cd24b4815935` at 2026-11-27 15:28:18 +08:00, with `ok=true`, `push_rc=0` and no warnings/problems. Its tree is `02d8bf97dc52f7f657e26680874537f3de78ad2d`.

Target owner w6B:p1 terminated only its verified timed-out pull tree and retried with noninteractive Git and a 25-second deadline. The pull exited 0 in 3.09 seconds. It reported target HEAD/main/origin/main equal to the published SHA, matching tree, clean index/worktree including untracked files, and only GitHub fetch/push URLs. P1 independently confirmed the target metadata. This is checkpoint equality, not full migration acceptance.

## Hosted result at that SHA

Cloud run `45958672684`, contracts job `140371038882`, succeeded: Python CI tests, Python/shell syntax, actionlint and whitespace. This validates the parser repair. Flutter job `140371148749` completed SDK bootstrap, dependency resolution and analysis, then failed the complete unit/widget suite. The separate application run is `45958672629`; six-platform installer acceptance is not established.

P3 read the completed Flutter job log through GitHub text output. Representative failed load: `test/sql_named_workspace_test.dart`. Core `lib/remote_control/models/herdr.dart` reports num-to-int errors at 742, 746 and 908, plus missing `UnicodeV11` at 753. The decisive dependency path is `.pub-cache/hosted/pub.dev/xterm-4.0.0/lib/src/ui/shortcut/shortcuts.dart:6`, whose TargetPlatform switch does not handle OHOS. The suite exits 1. These are compilation failures, not executed SQL assertion failures.

Core owner w63:p1 confirmed the consumer omitted its xterm override. The pinned core supplies the required terminal implementation under `vendor/xterm`, but dependency overrides are not inherited by applications. P2 owns the minimal SQL manifest/lock repair and adds xterm to the existing resolved-root guard. P4 owns independent static review. Core source, casts and SDK inputs remain unchanged.

## Input attribution and limits

The job log confirms core checkout `476a30acee21dc486ee2849dd8064a7be665e4d5` and calls `app_build.py setup-flutter`. Retrieved log lines do not print an independently verified executed SDK revision. The committed lock declares Flutter repository `https://gitcode.com/CPF-Flutter/flutter_flutter.git`, tag `3.41.9+ohos-1.0.2`, commit `62357a93d653bf844f730bb1f4b7cc9e2139d14e` and Dart prefix `3.11.5`. These are declared inputs, not a substitute for observed execution identity.

The final core migration SHA remains pending. Required Oracle ARMv7 is blocked by the real hosted upstream 64-bit guard; non-Android intermediates, signing/installability and full six-platform evidence remain open. No local product tests, builds, imports, installs or artifact downloads ran. Source repairs require a new gate, hosted execution and target refresh.
