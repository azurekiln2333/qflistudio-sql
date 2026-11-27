# Research: shared toolchain bootstrap and sibling CI patterns

- **Query**: Flutter SDK choice, shared-core checkout/patching, OHOS command-line SDK, and evidence of what passed in sibling repos (qfli_lua strategy A, qfli_dart strategy B), applied to qfli_sql.
- **Scope**: mixed (sibling repositories read-only, qfli_sql sources, remote ref and URL probes)
- **Date**: 2026-11-17

Legend: **[read]** = taken from a file or command output in this session. **[probed]** = remote check run in this session. **[inferred]** = conclusion not directly read. No build was run. Nothing outside this research directory was modified.

---

## 0. Files read

| File | Role |
|---|---|
| `D:/MyNewProjects/qfli_lua/.github/workflows/apps.yml` | Strategy A workflow, one matrix, 8 jobs |
| `D:/MyNewProjects/qfli_lua/tools/ci_app_build.py` (707 lines) | Strategy A helper: init, setup-flutter, setup-ohos, build, finalize |
| `D:/MyNewProjects/qfli_lua/tools/inspect_lua_hap.py` | `elf_info`, `core_source_binding`, `CORE_ASSETS`, `REQUIRED_EXPORTS` imported by the helper |
| `D:/MyNewProjects/qfli_lua/tools/test_ci_app_build.py` | 22 helper regression tests |
| `D:/MyNewProjects/qfli_lua/docs/APP_CI.zh-CN.md` | Published artifact conventions |
| `D:/MyNewProjects/qfli_lua/.trellis/tasks/archive/2026-11/11-17-app-github-actions/{cloud-runs.md,verification.md,design.md,artifact-verification.json,research/sdk-fork.md,research/ohos-app.md,research/app-platforms.md}` | Run evidence for strategy A |
| `D:/MyNewProjects/qfli_lua/.trellis/tasks/archive/2026-11/11-17-native-github-actions/verification.md` | Runner label note (macos-26) |
| `D:/MyNewProjects/qfli_dart/.github/workflows/{application-build.yml,apple-build.yml,ohos-build.yml}` | Strategy B workflows |
| `D:/MyNewProjects/qfli_dart/tool/ci/{prepare_core.py,stock-flutter-core.patch,ohos_build.py,ohos-command-line-tools.lock.json,package_desktop_sdk.py,test_prepare_core.py}` | Strategy B helpers |
| `D:/MyNewProjects/qfli_dart/GITHUB_BUILD.zh-CN.md` | Published artifact conventions |
| `D:/MyNewProjects/qfli_dart/.trellis/tasks/archive/2026-11/11-17-native-github-actions/research/{ci-evidence-review.md,github-run-evidence.json,macos-ci-retrospective.md,ohos-toolchain-source-evidence.json}` | Run evidence for strategy B |
| `D:/MyNewProjects/qfli_dart/.trellis/workspace/lichengyu/journal-1.md` | Session 2 summary |
| `D:/MyNewProjects/qfli_dart/.trellis/tasks/11-17-installer-packages/{prd.md,design.md,implement.md}` | In-progress installer task (uncommitted, branch `ci/installer-packages`) |
| `D:/MyNewProjects/qfli_studio_core/pubspec.yaml`, `pubspec.lock`, `vendor/re_editor/pubspec.yaml` | Core dependencies |
| `D:/MyNewProjects/qfli_sql/{pubspec.yaml,pubspec.lock,native/pubspec.yaml,analysis_options.yaml,ohos/build-profile.json5,ohos/entry/build-profile.json5,ohos/hvigorfile.ts,ohos/entry/hvigorfile.ts,native/CMakeLists.txt,android/app/build.gradle.kts}` | qfli_sql inputs |
| `D:/MyNewProjects/qfli_sql/{.github/workflows/native-build.yml,.trellis/spec/backend/native-ci.md,native/CI.md,tool/ci/package_native.py}` | Existing qfli_sql native CI |

---

## 1. Fixed identities (verified today)

| Item | Value | Evidence |
|---|---|---|
| Shared core | `azurekiln2333/qflistudio-core` `main` = `573d1b6eecf1c2b392ad753264a5a09f62f8335e` | [probed] `git ls-remote https://github.com/azurekiln2333/qflistudio-core.git` returns this for `HEAD` and `refs/heads/main`; local `HEAD` and `github/main` equal it |
| Core local state | 46 modified/untracked paths; `pubspec.yaml`, `pubspec.lock`, `vendor/`, `android/` are unmodified | [read] `git status --short` |
| Flutter-OH tag | `3.41.9+ohos-1.0.2` = `62357a93d653bf844f730bb1f4b7cc9e2139d14e` | [probed] `git ls-remote` on both `gitcode.com/CPF-Flutter/flutter_flutter.git` and `gitcode.com/openharmony-tpc/flutter_flutter.git` return the same commit |
| Upstream Flutter | `3.41.9` = `00b0c91f06209d9e4a41f71b7a512d6eb3b9c694` | [probed] `git ls-remote https://github.com/flutter/flutter.git refs/tags/3.41.9*` |
| Flutter-OH tooling fork | `gitcode.com/openharmony-sig/fluttertpc_dart_native` branch `flutter_3.41.9_deps` = `9d2eaf45940e5042637b3387b18292ed39223a4a` | [probed] `git ls-remote`; branch head still equals the qfli_lua pin |
| Flutter-OH engines | upstream engine `42d3d75a56efe1a2e9902f52dc8006099c45d937`; OHOS engine and HAR `4cbeea6a36f7aea39a60f2c5d57b1ffd84bfd106` | [read] `ci_app_build.py:28-30`, `research/sdk-fork.md` |
| Dart | 3.11.5 in all four Flutter-OH host archives | [read] `research/sdk-fork.md:15`; `ci_app_build.py:194` enforces `dartSdkVersion.startswith("3.11.5")` |
| Local dev SDK | `D:/ProgramFiles/flutter_ohos`, remote `gitcode.com/openharmony-tpc/flutter_flutter.git`, HEAD `12587c79e88aacf3172a84e536f226457d037594` = tag `3.27.5-ohos-1.0.1`, 8506 changed paths in `git status`, `bin/internal/engine.version` = `42d3d75a...`, `engine.ohos.version` = `ab1841593ed352873a3d26cb41e942e90b813be0`, cached Dart 3.11.5 | [read] in this session. The working tree is not the content of its HEAD tag. It is not a reproducible CI input |

[inferred] The local SDK's upstream engine revision equals the engine of the pinned `3.41.9+ohos-1.0.2` tag. Its OHOS engine revision (`ab1841593e`) equals the one qfli_lua research attributes to tag `3.41.10-ohos-1.0.0` (`research/ohos-app.md:94-96`). The local SDK is therefore a 3.41-generation tree, not a 3.27 tree, despite its Git tag.

---

## 2. Question 1 — the two bootstrap strategies

### 2.1 Strategy A: Flutter-OH fork for every platform (qfli_lua)

Workflow: `qfli_lua/.github/workflows/apps.yml`. One matrix, `fail-fast: false`, `timeout-minutes: 90`, `permissions: contents: read`, `concurrency` group with `cancel-in-progress: true`.

Matrix [read] `apps.yml:57-64`:

```yaml
- {platform: windows, arch: x86_64, runner: windows-2025}
- {platform: linux, arch: x86_64, runner: ubuntu-24.04}
- {platform: macos, arch: arm64, runner: macos-26}
- {platform: macos, arch: x86_64, runner: macos-15-intel}
- {platform: android, arch: universal, runner: ubuntu-24.04}
- {platform: ios, arch: arm64, runner: macos-15-intel}
- {platform: ohos, arch: arm64-v8a, runner: ubuntu-24.04}
- {platform: web, arch: browser, runner: ubuntu-24.04}
```

Job environment [read] `apps.yml:69-76` (repeated inside the helper at `ci_app_build.py:117-126`):

```yaml
QFLI_PLATFORM: ${{ matrix.platform }}
QFLI_ARCH: ${{ matrix.arch }}
FLUTTER_SUPPRESS_ANALYTICS: 'true'
FLUTTER_STORAGE_BASE_URL: https://storage.googleapis.com
FLUTTER_OHOS_STORAGE_BASE_URL: https://flutter-ohos.obs.cn-south-1.myhuaweicloud.com
PUB_HOSTED_URL: https://pub.dev
PYTHONUTF8: '1'
```

Step order [read] `apps.yml:78-153`:

1. `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1) into `qfli_lua`, `persist-credentials: false`.
2. Same action, `repository: azurekiln2333/qflistudio-core`, `ref: 573d1b6eecf1c2b392ad753264a5a09f62f8335e`, `path: qfli_studio_core`. The core is used **unpatched**.
3. `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (v7.1.0), Python 3.13.
4. `python tools/ci_app_build.py init`, then the helper unit tests.
5. Linux only: `sudo apt-get install -y clang cmake ninja-build pkg-config libgtk-3-dev libstdc++-12-dev`.
6. Android and OHOS: `actions/setup-java@de7274f081f381c8f8158605e0321c36c376e2e6` (v6.0.1), Temurin 17.
7. OHOS only: `python -m pip install --disable-pip-version-check json5==0.12.1`, then `python tools/ci_app_build.py setup-ohos`.
8. All platforms: `python tools/ci_app_build.py setup-flutter`.
9. `python tools/ci_app_build.py build`, then `finalize --job-status "$JOB_STATUS"` with `if: always()`.
10. `actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2), `if: always()`.

`setup_flutter` in commands [read] `ci_app_build.py:169-246`:

```text
git init <RUNNER_TEMP>/qfli-flutter-oh
git remote add origin https://gitcode.com/CPF-Flutter/flutter_flutter.git
git fetch --depth 1 origin refs/tags/3.41.9+ohos-1.0.2:refs/tags/3.41.9+ohos-1.0.2   # 3 attempts, 900 s each, 5 s pause
git rev-parse refs/tags/3.41.9+ohos-1.0.2^{commit}       # must equal 62357a93...
git checkout --detach refs/tags/3.41.9+ohos-1.0.2
# verify bin/internal/engine.version, engine.ohos.version, engine.ohos.har.version
# write packages/flutter_tools/pubspec_overrides.yaml (pins code_assets and hooks_runner)
flutter config --no-analytics --enable-ohos        # OHOS job
flutter config --no-analytics --no-enable-ohos     # every other job
flutter --version --machine                        # frameworkRevision, frameworkVersion, dartSdkVersion checked
flutter config --enable-windows-desktop | --enable-linux-desktop | --enable-macos-desktop | --enable-web
flutter config --list
flutter precache --<platform>
# verify both resolved lock files contain resolved-ref 9d2eaf45... for code_assets and hooks_runner
```

Three details came from real failures and are load-bearing:

- The tag ref must exist locally. Fetching only into `FETCH_HEAD` made Flutter report `0.0.0-unknown` (run 43945934915). Quoted comment at `ci_app_build.py:173-174`.
- `--no-enable-ohos` in non-OHOS jobs. Otherwise `flutter pub get` regenerates OHOS tooling and exits with `No Hmos SDK found. Try setting the HOS_SDK_HOME environment variable.` (run 43947518174; `research/sdk-fork.md:156-162`). Quoted at `ci_app_build.py:221-224`:

```python
    # Pub get regenerates every enabled platform. Do not require an OHOS SDK in
    # a non-OHOS job merely because this application contains an ohos directory.
    ohos_flag = "--enable-ohos" if args.platform == "ohos" else "--no-enable-ohos"
    run([flutter(args), "config", "--no-analytics", ohos_flag], reports / "flutter-config.log", env=sdk_env)
```

- The tooling override. The fork's `flutter_tools` pubspec points `code_assets` and `hooks_runner` at the mutable branch `flutter_3.41.9_deps`. The helper pins both to `9d2eaf45...` before the first Flutter invocation. Quoted at `ci_app_build.py:212-218`:

```python
    overrides = "dependency_overrides:\n"
    for package in ("code_assets", "hooks_runner"):
        overrides += (f"  {package}:\n    git:\n"
                      "      url: https://gitcode.com/openharmony-sig/fluttertpc_dart_native\n"
                      f"      path: pkgs/{package}\n      ref: {TOOLING_COMMIT}\n")
    (sdk / "packages/flutter_tools/pubspec_overrides.yaml").write_text(overrides, encoding="utf-8")
    (reports / "flutter-tool-pubspec-overrides.yaml").write_text(overrides, encoding="utf-8")
```

Artifact origins [read] `research/sdk-fork.md:22-34`: the Dart SDK, the host `artifacts.zip`, the Web SDK and OHOS engine come from the Huawei OBS bucket on **every** host. Android, iOS, macOS, Windows and Linux engine packages come from `storage.googleapis.com`. `FLUTTER_STORAGE_BASE_URL` must stay on Google storage.

Build commands [read] `ci_app_build.py:610-615`:

```python
    common = ["--release", "--target", "lib/main.dart", "--no-pub"]
    commands = {"android": [["apk", *common, "--split-per-abi"], ["appbundle", *common]],
                "ios": [["ios", *common, "--no-codesign"]],
                "ohos": [["hap", *common, "--no-codesign", "--target-platform", "ohos-arm64"]]}
    for command in commands.get(args.platform, [[args.platform, *common]]):
        run([flutter(args), "build", *command], reports / f"build-{command[0]}.log", env=build_env)
```

macOS build environment [read] `ci_app_build.py:591-594`:

```python
        build_env.update({"FLUTTER_XCODE_ARCHS": args.arch, "FLUTTER_XCODE_ONLY_ACTIVE_ARCH": "YES",
                          "FLUTTER_XCODE_CODE_SIGN_IDENTITY": "-", "FLUTTER_XCODE_CODE_SIGN_STYLE": "Manual",
                          "FLUTTER_XCODE_CODE_SIGNING_REQUIRED": "YES", "FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET": "11.0"})
```

`flutter pub get` runs once, in `build`, before the build commands (`ci_app_build.py:595`).

### 2.2 Strategy B: upstream Flutter plus core patch for non-OHOS, Flutter-OH for OHOS (qfli_dart)

Three workflows: `application-build.yml` (Windows, Linux, Android), `apple-build.yml` (macOS arm64/x64, iOS), `ohos-build.yml`.

Non-OHOS bootstrap [read] `application-build.yml:44-64`:

```yaml
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          repository: flutter/flutter
          ref: 00b0c91f06209d9e4a41f71b7a512d6eb3b9c694 # 3.41.9
          path: flutter
          persist-credentials: false
      - name: Bootstrap the pinned Flutter toolchain
        run: |
          git -C ../flutter tag 3.41.9 00b0c91f06209d9e4a41f71b7a512d6eb3b9c694
          echo "$GITHUB_WORKSPACE/flutter/bin" >> "$GITHUB_PATH"
          ../flutter/bin/flutter --version
```

The local `git tag` gives the shallow checkout a version. No `FLUTTER_STORAGE_BASE_URL`, `PUB_HOSTED_URL` or `FLUTTER_OHOS_STORAGE_BASE_URL` is set in any qfli_dart workflow. Defaults apply.

Then [read] `application-build.yml:81-103`:

```text
python tool/ci/prepare_core.py --core ../qfli_studio_core --flutter ../flutter
flutter pub get
flutter analyze --no-pub && flutter test --no-pub        # Linux job only
flutter build apk --release --no-pub --target-platform "android-$CI_ARCH"   # android
flutter build "$CI_PLATFORM" --release --no-pub                               # windows, linux
```

Android and Windows/Linux jobs run no `flutter config` and no explicit `precache`.

Apple bootstrap [read] `apple-build.yml:69-79, 228-237`:

```text
git -C ../flutter tag 3.41.9 00b0c91f06209d9e4a41f71b7a512d6eb3b9c694
flutter config --no-analytics --enable-macos-desktop ; flutter precache --macos     # macOS
flutter config --no-analytics ; flutter precache --ios                               # iOS
flutter --version --machine > "$RUNNER_TEMP/flutter-version.json"
python3 tool/ci/prepare_core.py --core ../qfli_studio_core --flutter ../flutter
flutter pub get
flutter build macos --release --no-pub
flutter build ipa --release --no-codesign --no-pub
```

macOS job environment [read] `apple-build.yml:42-48`: `FLUTTER_XCODE_ARCHS`, `FLUTTER_XCODE_ONLY_ACTIVE_ARCH: 'YES'`, `FLUTTER_XCODE_CODE_SIGN_IDENTITY: '-'`, `FLUTTER_XCODE_CODE_SIGN_STYLE: Manual`, `FLUTTER_XCODE_DEVELOPMENT_TEAM: ''`. The job asserts `test "$(uname -m)" = "$FLUTTER_XCODE_ARCHS"`.

OHOS bootstrap [read] `ohos-build.yml:38-97`:

```text
python3 tool/ci/ohos_build.py sanitize
python3 tool/ci/ohos_build.py bootstrap              # HarmonyOS command line tools; see section 6
JAVA_HOME=$JAVA_HOME_21_X64                           # runner's preinstalled Java 21
# core checked out at 573d1b6, unpatched
git clone --depth 1 --single-branch --branch 3.41.9+ohos-1.0.2 \
    https://gitcode.com/CPF-Flutter/flutter_flutter.git ../flutter_ohos
test "$(git -C ../flutter_ohos rev-parse HEAD)" = 62357a93d653bf844f730bb1f4b7cc9e2139d14e
flutter config --no-analytics --ohos-sdk "$DEVECO_SDK_HOME"
flutter --version --machine > "$RUNNER_TEMP/ohos-flutter-version.json"
flutter pub get
JAVA_TOOL_OPTIONS="-Xms32m -Xmx1536m -XX:+UseSerialGC"
flutter build hap --release --no-pub --no-codesign --target-platform ohos-arm64
flutter build app --release --no-pub --no-codesign --target-platform ohos-arm64
python3 tool/ci/ohos_build.py package
```

Differences from strategy A in the OHOS job: a `git clone --branch` (no retry loop), no `pubspec_overrides.yaml` for the tooling Git dependencies (the mutable branch is used as-is), no storage-URL variables, `flutter config --ohos-sdk`, Java 21 instead of 17, and an additional `flutter build app`.

Runner labels [read]: `windows-2022`, `ubuntu-24.04`, `macos-15` (macOS arm64 and iOS), `macos-15-intel` (macOS x64).

---

## 3. Question 2 — `stock-flutter-core.patch` and qfli_sql's own sources

### 3.1 What the patch changes

[read] `qfli_dart/tool/ci/stock-flutter-core.patch` (261 lines, nine files, all inside the core checkout):

| File | Change |
|---|---|
| `lib/config/client_platform.dart` | `switch (target)` over `TargetPlatform.ohos`/… becomes `switch (target.name)` over strings, with a `_ => 'linux'` default |
| `lib/interop/interop_transport.dart` | `Set<TargetPlatform>{TargetPlatform.ohos}` becomes `Set<String>{'ohos'}`; lookup uses `defaultTargetPlatform.name` |
| `lib/pages/auth/agreement_page.dart` | `defaultTargetPlatform != TargetPlatform.ohos` becomes `.name != 'ohos'` |
| `lib/pages/auth/huawei_quick_login_view.dart` | The whole stateful widget is replaced by a stateless stub returning `Text('当前平台不支持华为一键登录')`. This removes `OhosView`, the per-view `MethodChannel` and the theme/agreement calls |
| `lib/pages/auth/login_page.dart` | `isOhos` computed from `.name == 'ohos'` |
| `lib/services/app_private_roots.dart` | `switch (defaultTargetPlatform)` becomes a string switch over `'android' \|\| 'ohos' \|\| 'iOS'` |
| `lib/terminal/shell/local_shell_io.dart` | Early return for `.name == 'ohos'`; `case TargetPlatform.ohos:` removed |
| `lib/terminal/widgets/terminal_input.dart` | `isOhosPlatform` uses `.name == 'ohos'` |
| `vendor/re_editor/lib/src/_consts.dart` | `kIsOhosMobileLike` uses `.name == 'ohos'` |

### 3.2 Why it is needed

Upstream Flutter 3.41.9 has no `TargetPlatform.ohos` enum member and no `OhosView` widget. The fork adds both. [read] local fork `packages/flutter/lib/src/foundation/platform.dart:85` contains `ohos,`. `prepare_core.py:46-51` detects the fork by exactly this line and refuses to patch it:

```python
    platform = flutter / "packages/flutter/lib/src/foundation/platform.dart"
    source = platform.read_text(encoding="utf-8")
    if re.search(r"^\s*ohos\s*,", source, flags=re.MULTILINE):
        raise RuntimeError("Do not apply the stock Flutter patch to an OHOS SDK.")
    if "enum TargetPlatform" not in source:
        raise RuntimeError(f"Flutter TargetPlatform enum not found: {platform}")
```

`prepare_core.py:52-59` also requires the core at exactly `573d1b6…`, a clean tree (`git status --porcelain --untracked-files=all` empty), and a successful `git apply --check` before `git apply`.

[read] Coverage check: `git grep` at `573d1b6` over `lib` and `vendor/re_editor/lib` for `TargetPlatform.ohos|OhosView` finds hits in exactly the nine files above (`client_platform.dart:54`, `interop_transport.dart:113`, `agreement_page.dart:48`, `huawei_quick_login_view.dart:117,120`, `login_page.dart:194`, `app_private_roots.dart:21`, `local_shell_io.dart:84`, `terminal_input.dart:54`, `_consts.dart:12`). The patch covers every hit. Core `test/` was not scanned; app builds do not compile it.

### 3.3 qfli_sql hits that would not compile on upstream Flutter 3.41.9

Search terms: `TargetPlatform.ohos`, `Platform.isOhos`, `OhosView`, `defaultTargetPlatform`, `ohos` (case-insensitive) over `lib`, `test`, `integration_test`, `native/lib`.

| Location | Code | Effect on upstream 3.41.9 |
|---|---|---|
| `lib/main.dart:49` | `final nativeStartup = !kIsWeb && defaultTargetPlatform == TargetPlatform.ohos;` | **Compile error in every application build** |
| `test/startup_test.dart:93` | `variant: TargetPlatformVariant({TargetPlatform.ohos}),` | Compile error in `flutter test` and an error in `flutter analyze`. Application builds do not compile this file |

Those are the only two. All other hits are strings or `dart:io` checks that compile on any SDK: `Platform.operatingSystem == 'ohos'` (`lib/mysql_sharing_controller.dart:71`, `test/mysql_sharing_card_test.dart:192`, `integration_test/mysql_ohos_probe.dart:193`, `integration_test/support/sql_curriculum_runtime.dart:171`, `integration_test/support/sql_curriculum_store.dart:19`), the string `'ohos'` in test fixtures, and comments. `Platform.isOhos` and `OhosView` have **no** hits. `native/lib` has no hits.

So strategy B needs two things for qfli_sql: the core patch, and a change to qfli_sql itself at the two lines above. qfli_dart made that change in its own source [read]: `qfli_dart/lib/main.dart:70` is `defaultTargetPlatform.name == 'ohos'`, and `qfli_dart/test/dart_startup_test.dart:18-20` builds the variant set from `TargetPlatform.values.where((platform) => platform.name == 'ohos')`. Its journal records "three OHOS-only tests skipped" on upstream Flutter (`journal-1.md:85`).

Strategy A needs neither. qfli_lua kept `TargetPlatform.ohos` in `lib/app_native.dart:71` and `test/startup_test.dart:50` and still built all platforms.

---

## 4. Question 3 — dependency sources

### 4.1 qfli_sql `pubspec.lock`

[read] 70 packages. 59 hosted, all with `url: "https://pub.dev"`. 8 `sdk: flutter` packages. 3 path packages: `qfli_sqlite_native` (`native`), `qfli_studio_core` (`../qfli_studio_core`), `re_editor` (`../qfli_studio_core/vendor/re_editor`, direct overridden). **No `source: git` entry. No gitcode URL.** `sdks:` is `dart: ">=3.11.5 <4.0.0"`, `flutter: ">=3.27.0"`.

The only `*_ohos` package is `path_provider_ohos` 2.2.1, transitive through the core, hosted on pub.dev.

[probed] `https://pub.dev/api/packages/path_provider_ohos`: 2.2.1 is the only published version; environment `sdk: '>=2.18.0 <4.0.0'`, `flutter: '>=3.3.0'`; dependencies are `flutter` and `path_provider_platform_interface ^2.0.1`; it declares a plugin for platform `ohos` only. It resolves on upstream Flutter.

### 4.2 Core `pubspec.yaml` at 573d1b6

[read] Hosted dependencies only: `path_provider ^2.1.5`, `file_selector ^1.0.3`, `path ^1.9.1`, `path_provider_ohos ^2.2.1`, `re_editor ^0.10.0`, `archive ^4.0.7`, `http ^1.6.0`, `re_highlight ^0.0.3`, `intl ^0.20.2`, `fast_gbk ^1.0.0`, `xml ^6.6.1`. `dependency_overrides: re_editor: path: vendor/re_editor`. No Git dependency. Core `pubspec.lock` has no `git`, `gitcode` or `openharmony` match. `vendor/re_editor/pubspec.yaml` depends on `flutter` and `re_highlight ^0.0.3` only. The core declares an Android plugin class (`com.azurekiln.qfli.core.QfliPickerPlugin`) and no OHOS plugin.

[read] No file under core `lib/` imports `package:path_provider_ohos`. It is present for plugin registration only.

`qfli_sql/pubspec.yaml` repeats the `re_editor` override because overrides in a dependency's pubspec do not apply to the root package. Both paths require the core checked out as a sibling directory named `qfli_studio_core`.

### 4.3 Does `flutter pub get` need gitcode.com?

- Application dependency resolution: **no**. Every package comes from pub.dev or a local path. [read]
- Strategy A SDK bootstrap: **yes**, on every job. The SDK is fetched from gitcode. The first Flutter invocation resolves `flutter_tools` dependencies, which include two Git dependencies on `gitcode.com/openharmony-sig/fluttertpc_dart_native`. The Dart SDK and host artifacts come from `flutter-ohos.obs.cn-south-1.myhuaweicloud.com`. [read] `ci_app_build.py:25, 212-218`, `research/sdk-fork.md:32`
- Strategy B non-OHOS jobs: **no**. They use github.com, `storage.googleapis.com` and pub.dev. [inferred from the absence of any gitcode reference in `application-build.yml` and `apple-build.yml`]
- Strategy B OHOS job: **yes**, same as strategy A.

---

## 5. Question 4 — what actually passed on GitHub runners

### 5.1 Strategy A (repository `azurekiln2333/qflistudio-lua`, branch `ci/native-all-platforms`)

Final run **43954515357**, source `6cb5aa99ddef523678d7bd996a237347e40295ca`: **8/8 jobs passed** [read] `cloud-runs.md:8-27`, `journal-1.md:235`.

| Job | Runner | Artifact ID | Uploaded bytes | Note |
|---|---|---:|---:|---|
| windows x86_64 | windows-2025 | 14269159182 | 27066304 | unsigned |
| linux x86_64 | ubuntu-24.04 | 14271051428 | 30601463 | |
| macos arm64 | macos-26 | 14274457499 | 16268558 | ad hoc signature verified |
| macos x86_64 | macos-15-intel | 14271333403 | 17219312 | ad hoc signature verified |
| android universal | ubuntu-24.04 | 14271492382 | 147396821 | 3 APKs + AAB, debug key |
| ios arm64 | macos-15-intel | 14272474877 | 14537457 | unsigned `Runner.app` |
| ohos arm64-v8a | ubuntu-24.04 | 14272011720 | 52901095 | unsigned HAP, job 133605403645 |
| web browser | ubuntu-24.04 | 14272541093 | 16403350 | |

Earlier attempts [read] `cloud-runs.md:78-83`, `verification.md:63-112`:

| Run | Source | Result | Cause and fix |
|---|---|---|---|
| 43945934915 | `c95351a` | Cancelled | Tag fetched only into `FETCH_HEAD`; Flutter reported `0.0.0-unknown`; `pub get` failed. Fix: fetch `refs/tags/…:refs/tags/…` and verify the peeled commit |
| 43947518174 | `c81ef0f` | Failure | Linux, Web, Android, Windows and macOS x64: `No Hmos SDK found` during `pub get`. Fix: `flutter config --no-enable-ohos`. OHOS job 133581000456: 15 ArkTS errors in the Flutter HAR's `OhosAutoFillHelper.ets` against the API 24 SDK (ErBWs `6.1.1.280`). Fix: API 26 SDK `26.0.0.821` |
| 43950009629 | `3348b1b` | Failure | Android, Linux, Web, iOS, macOS arm64 succeeded. Windows: MSVC C2375 in the app's own UTF-8 wrapper header (application-specific). OHOS job 133589672672: Hvigor error 00303313 rejected explicit `compileSdkVersion: 26.0.0(26)`. Fix: omit the field. macOS x64: CodeSign rejected unsigned nested `App.framework` because CI set `CODE_SIGNING_REQUIRED=NO`. Fix: `FLUTTER_XCODE_CODE_SIGNING_REQUIRED=YES` with identity `-` |
| 43954515357 | `6cb5aa9` | Success 8/8 | |

Runner label note [read] `11-17-native-github-actions/verification.md:28`: "ARM macOS runner queues delayed Apple jobs. Current workflow uses macos-26 for ARM desktop tests and macos-15-intel for iOS cross-compilation."

Not found in the qfli_lua records: any failure attributed to gitcode clone reliability, to the Huawei OBS mirror, or to the Flutter-OH fork itself on Windows or macOS runners. The Flutter bootstrap step passed on all runners from run 43947518174 onward. The recorded TLS failures were from the developer's local network to Azure artifact storage (`cloud-runs.md:97-100`), not from a runner. No Xcode version is recorded.

### 5.2 Strategy B (repository `azurekiln2333/qflistudio-dart`, branch `ci/native-android-sdk`)

[read] `ci-evidence-review.md:7-12`, `github-run-evidence.json`.

| Run | Commit | Result | Jobs |
|---|---|---|---|
| 43937445780 | `11eba01a…` | Success | android-arm64-v8a (133545650064), windows-x64 (133545650408), linux-x64 (133545650528), android-x86_64 (133545650909) |
| 43943142540 | `2f9243a7…` | Success | OHOS ARM64 unsigned HAP and APP (133565653606) |
| 43999548702 | `a08421d` | Success | macOS x64 (133759901436), iOS ARM64 (133759901614), macOS arm64 (133759901791) |
| 43922631253 | `ac8dadd3…` | Success | Android native SDK staging only (not an application build) |

Failed or cancelled Apple attempts [read] `macos-ci-retrospective.md:13-32`, `github-run-evidence.json`:

| Run | Result | Cause |
|---|---|---|
| 43937445620 | Failure | `lipo` argument order (binary path taken as an architecture) |
| 43940734490 | Cancelled; iOS succeeded, macOS x64 failed | `sign_options[@]: unbound variable` under macOS Bash 3.2 |
| 43945574938 | Failure; iOS succeeded, both macOS failed | Outer signing rejected loose SDK data under `Contents/Helpers` |
| 43950204148 | Cancelled; macOS x64 failed | A dotted pure-data directory under `Helpers` was treated as an invalid code bundle |

All four macOS failures come from qfli_dart bundling a complete Dart SDK inside the `.app`. None concerns the Flutter bootstrap, the core patch or the runner image. The iOS job succeeded in every Apple run in which it was allowed to finish. [inferred] These failures do not transfer to a project that does not embed an SDK under `Helpers`.

Linux job evidence [read] `journal-1.md:85`: "Linux analysis passed; 221 host tests passed and three OHOS-only tests skipped."

Not found in the qfli_dart records: any gitcode or dbankcdn download failure. No Xcode version is recorded.

### 5.3 Summary by platform

| Platform | Strategy A proof | Strategy B proof |
|---|---|---|
| Android | 43954515357 (3 split APKs + AAB, ubuntu-24.04) | 43937445780 (one APK per ABI job, arm64 and x86_64) |
| iOS | 43954515357 (`flutter build ios --no-codesign`, macos-15-intel) | 43999548702 (`flutter build ipa --no-codesign`, macos-15) |
| OHOS | 43954515357 (HAP) | 43943142540 (HAP and APP) |
| Linux | 43954515357 | 43937445780 |
| Windows | 43954515357 (windows-2025) | 43937445780 (windows-2022) |
| macOS arm64 | 43954515357 (macos-26) | 43999548702 (macos-15) |
| macOS x64 | 43954515357 (macos-15-intel) | 43999548702 (macos-15-intel) |
| Web | 43954515357 | not built |

Both strategies have exactly one fully green run per platform. Neither record contains repeated runs that would measure flakiness.

---

## 6. Question 5 — OHOS toolchain

### 6.1 (i) qfli_lua `setup-ohos`: ErBWs/ohos-sdk release

[read] `ci_app_build.py:31-36, 255-294`:

- Release tag `26.0.0.821`, URL prefix `https://github.com/ErBWs/ohos-sdk/releases/download/26.0.0.821/`.
- Two parts, concatenated: `ohos-sdk-linux-amd64.tar.gz.aa` (1,572,864,000 bytes, SHA-256 `4321eb32…e6adbc`) and `.ab` (700,317,187 bytes, SHA-256 `26e9ae25…1ad592`). Total 2,273,181,187 bytes.
- Combined SHA-256 `0cbdf7ac5c1be1e42694d448ffaee0c0be0ba9a948197e2bc5b61ca5bdc481f2`.
- Each part: `curl --fail --location --retry 3 --max-time 1800`. Part hash checked, then appended, then the part is deleted. Combined hash checked. `tarfile.extractall(..., filter="data")`. Archive deleted.
- Contents used: `command-line-tools/bin/ohpm`, `command-line-tools/bin/hvigorw`, `command-line-tools/tool/node`, `command-line-tools/sdk/default/sdk-pkg.json`. hvigor and ohpm come **from the archive**; nothing is installed through npm.
- API check: `sdk-pkg.json` → `data.apiVersion` must be `"26"` (`validate_ohos_sdk_metadata`, lines 249-252).
- Environment (lines 283-285):

```python
    publish_environment({"HOS_SDK_HOME": tools / "sdk", "DEVECO_SDK_HOME": tools / "sdk",
                         "DEVECO_NODE_HOME": tools / "tool/node"},
                        [tools / "bin", tools / "tool/node/bin"])
```

- Smoke checks: `ohpm --version`, `hvigorw --version`.
- No `flutter config --ohos-sdk`. The OHOS job uses `flutter config --enable-ohos` and the environment variables. `OHOS_BASE_SDK_HOME` is **not set** anywhere in either sibling (grep: no hits for `OHOS_BASE_SDK_HOME` or `OHOS_SDK_HOME`).
- Java: Temurin 17 through `actions/setup-java`.
- Provenance recorded in the manifest as `"provenance": "third_party_repackaged_mirror"`.

[probed today] `https://api.github.com/repos/ErBWs/ohos-sdk/releases/tags/26.0.0.821`: published `2026-09-02T03:01:18Z`; asset sizes and `digest` values for `.aa` and `.ab` equal the pins. The `.sha256` asset returns `0cbdf7ac…481f2  ohos-sdk-linux-amd64.tar.gz`. `HEAD` on part `.aa` returns 200 with `Content-Length: 1572864000`. The same release also has `mac-amd64`, `mac-arm64` and `windows-amd64` archives.

### 6.2 (ii) qfli_dart `ohos_build.py bootstrap`: HarmonyOS command line tools ZIP

[read] `ohos-command-line-tools.lock.json`: version `26.0.0.821`, host `contentcenter-vali-drcn.dbankcdn.cn`, file `commandline-tools-linux-x64-26.0.0.821.zip`, `sizeBytes: 2347882285`, SHA-256 `58da7359019e9360a8bb82da0cd1d3b3b26fedc338379f257849f2162e3ac1fc`, `expectedApiVersion: 26`. The URL carries a signed query string with `HW-CC-Date=20260911T194309Z` and `HW-CC-Expire=315360000`. The complete URL is in the lock file only; it is not copied here.

Where the URL comes from [read] `ohos_build.py:127-144`, `ohos-build.yml:5-13, 39-40, 53-62`:

1. Default: the committed lock file.
2. Override: repository variables `vars.OHOS_COMMAND_LINE_TOOLS_URL` and `vars.OHOS_COMMAND_LINE_TOOLS_SHA256`.
3. Override: `workflow_dispatch` inputs `command_line_tools_url` and `command_line_tools_sha256`.

An override must supply both values. The URL must be HTTPS without embedded credentials. The digest must be 64 hex digits.

`sourceReference` in the lock file is a third-party repository's workflow file (`github.com/apap6628114/lnga_harmony/.../build-hap.yml`). The lock URL was taken from there, not from a Huawei download page [read] `ohos-toolchain-source-evidence.json:11`.

Download [read] `ohos_build.py:154-161`: one `urllib.request.urlopen(request, timeout=120)` with `User-Agent: qfli-dart-github-actions`, streamed to disk, **no retry**. Full-file SHA-256 is then compared.

Toolchain discovery [read] `ohos_build.py:91-124`: finds `sdk-pkg.json` whose directory has `openharmony/toolchains/hdc`, requires API ≥ 24, accepts `tool/` or `tools/`, requires `node/bin/node`, `ohpm`, `hvigorw` (root `bin/` wrappers preferred), and requires exactly one candidate.

Environment [read] `ohos_build.py:173-179`:

```python
    with Path(os.environ["GITHUB_ENV"]).open("a", encoding="utf-8") as env:
        env.write(f"DEVECO_SDK_HOME={sdk}\n")
        env.write(f"HOS_SDK_HOME={sdk}\n")
        env.write(f"DEVECO_NODE_HOME={executables['node'].parents[1]}\n")
    with Path(os.environ["GITHUB_PATH"]).open("a", encoding="utf-8") as paths:
        for directory in dict.fromkeys(path.parent for path in executables.values()):
            paths.write(f"{directory}\n")
```

`sdk` is the directory that contains `default/` (same meaning as `command-line-tools/sdk` in 6.1). The workflow then runs `flutter config --no-analytics --ohos-sdk "$DEVECO_SDK_HOME"`. Java is the runner's `JAVA_HOME_21_X64`.

Is the URL still expected to work?

- [probed today] `GET` with `Range: bytes=0-0` returned `206 Partial Content`, `Content-Range: bytes 0-0/2347882285`, `x-amz-content-sha256: 58da7359…ac1fc`. Size and digest equal the lock file.
- [inferred] `HW-CC-Expire=315360000` is 3650 days in seconds. If the parameter is a validity period counted from `HW-CC-Date`, the signature lasts until about September 2036. The parameter's meaning was not confirmed from Huawei documentation. The CDN can also withdraw the object independently of the signature.

### 6.3 Which did real runs prove?

Both, once each, both with API 26, both with `compatibleSdkVersion 5.1.0(18)` and `targetSdkVersion 6.1.1(24)` unchanged.

| | (i) ErBWs mirror | (ii) dbankcdn ZIP |
|---|---|---|
| Proving run | qfli_lua 43954515357, job 133605403645 | qfli_dart 43943142540, job 133565653606 |
| Output | `entry-default-unsigned.hap`, 52,698,046 bytes | `entry-default-unsigned.hap` 45,678,274 bytes and `ohos-default-unsigned.app` 18,016,445 bytes |
| Command line tools | 26.0.0.821 | 26.0.0.821 |
| SDK API | 26 | 26 (SDK 26.0.0.105) |
| Download size | 2.27 GB in two parts | 2.35 GB single file |
| Host | github.com release assets | Huawei CDN |
| Integrity | per-part SHA-256 + combined SHA-256, pinned in the script | full-file SHA-256 from the lock file |
| Retry | `curl --retry 3` per part | none |
| Provenance | third-party repackaging; original Huawei URL not published by the mirror | official Huawei host; URL obtained from a third-party workflow file |
| Java used | Temurin 17 | runner Java 21 |

API 24 does **not** work with the pinned Flutter-OH tag. [read] `research/ohos-app.md:9-29`: run 43947518174 failed with 15 ArkTS errors because the HAR's `OhosAutoFillHelper.ets` uses `autoFillManager` members marked `@since 26.0.0`.

### 6.4 Comparison with qfli_sql's profile

[read] `qfli_sql/ohos/build-profile.json5:31-38`: one product `default`, `signingConfig: "releaseKey"`, `compatibleSdkVersion: "5.1.0(18)"`, `runtimeOS: "HarmonyOS"`, `targetSdkVersion: "6.1.1(24)"`. No `compileSdkVersion`. `modelVersion` is `5.1.0` in `ohos/oh-package.json5` and `ohos/hvigor/hvigor-config.json5`.

[read] These three values are **identical** in `qfli_lua/ohos/build-profile.json5:35-37` and `qfli_dart/ohos/build-profile.json5:35-37`, and both siblings use `modelVersion 5.1.0`. Both toolchains therefore proved this exact combination: compile with the bundled API 26 SDK, target 24, compatible 18, HarmonyOS runtime.

qfli_sql's profile has two `signingConfigs` (`default`, `releaseKey`) whose `material` entries point at `C:\Users\…` and `D:/Keystore/…` paths. Those paths do not exist on a runner. Both sibling functions below remove them.

The file content read in this session has double-quoted keys, no comments and no trailing commas. [inferred] It parses as strict JSON, so `json.loads` (qfli_dart) would work without the `json5` package. A parse was not executed in this session.

### 6.5 Functions that produce an unsigned build profile

qfli_lua [read] `tools/ci_app_build.py:297-318` (needs `pip install json5==0.12.1`):

```python
def unsigned_ohos_profile():
    """Change only a clean ephemeral Actions checkout, never a developer profile."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Unsigned OHOS profile generation requires a GitHub Actions checkout")
    status = subprocess.check_output(["git", "status", "--porcelain", "--", "ohos/build-profile.json5"],
                                     cwd=ROOT, text=True)
    if status.strip():
        raise RuntimeError("Refusing to overwrite a modified OHOS build profile")
    import json5
    path = ROOT / "ohos/build-profile.json5"
    profile = json5.loads(path.read_text(encoding="utf-8"))
    app = profile["app"]
    app["signingConfigs"] = []
    for product in app["products"]:
        product.pop("signingConfig", None)
        if (product.get("targetSdkVersion") != "6.1.1(24)"
                or product.get("compatibleSdkVersion") != "5.1.0(18)"):
            raise RuntimeError("Unexpected OHOS SDK targets; review instead of silently changing them")
        # Hvigor selects the verified API26 SDK bundled with the command-line
        # tools. An explicit numeric API conflicts with its DevEco version check.
        product.pop("compileSdkVersion", None)
    path.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
```

qfli_dart [read] `tool/ci/ohos_build.py:34-54` (standard library only):

```python
def require_ci() -> Path:
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Use this helper only in the disposable GitHub Actions checkout.")
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve()
    if not PROJECT.is_relative_to(workspace):
        raise RuntimeError("Project is outside GITHUB_WORKSPACE.")
    return Path(os.environ["RUNNER_TEMP"])


def sanitize_profile(profile: Path) -> None:
    document = json.loads(profile.read_text(encoding="utf-8"))
    document["app"]["signingConfigs"] = []
    for product in document["app"]["products"]:
        product.pop("signingConfig", None)
    profile.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def sanitize() -> None:
    require_ci()
    sanitize_profile(PROJECT / "ohos/build-profile.json5")
    print("Removed signing configuration from the disposable CI project copy.")
```

Differences: qfli_lua refuses a modified profile, asserts the two SDK version strings and removes `compileSdkVersion`. qfli_dart checks that the project lies under `GITHUB_WORKSPACE` and does neither of the other checks. Both refuse to run outside GitHub Actions. Both rewrite the file as strict JSON.

---

## 7. Question 6 — inspection and packaging conventions

### 7.1 qfli_lua (one helper, one artifact layout for every platform)

Artifact name: `app-<platform>-<arch>` (`apps.yml:149`). `retention-days: 14`, `compression-level: 0`, `if-no-files-found: warn`, upload runs with `if: always()`.

Layout [read] `docs/APP_CI.zh-CN.md:56-62`:

```text
packages/        application outputs that passed inspection
reports/         every command log, resolved lock files, package-inspection.json
manifest.json    source, toolchain and verification state
licenses/        project and third-party licences
SHA256SUMS       every file in the artifact except itself
```

`manifest.json` fields [read] `ci_app_build.py:150-166` plus later stages: `platform`, `architecture`, `source_commit`, `core_commit`, `entrypoint`, `build_mode`, `github_run_id`, `github_run_attempt`, `status` (`pending`/`passed`/`failed`), `stage`, `application_package`, `verification`, `runtime_tests`, `device_tests`, `browser_tests`, `release_bundle_browser_tests`, `signing`, `flutter{repository, tag, commit, engine, ohos_engine, tooling_dependency_override, version, tooling_overrides_verified_in_lock}`, `packages[{path, bytes, sha256}]`, `ohos_sdk{release, source, provenance, sha256, metadata, effective_compile_api, compile_sdk_selection, target_sdk_version, compatible_sdk_version}`, `error`.

Signing vocabulary [read] `ci_app_build.py:38-46`:

```python
SIGNING = {
    "android": "debug_key_for_testing_not_store_release",
    "ios": "unsigned_requires_signing_before_device_installation",
    "ohos": "unsigned_requires_signing_before_device_installation",
    "macos": "ad_hoc_not_notarized",
    "linux": "not_applicable",
    "windows": "unsigned_executable",
    "web": "not_applicable",
}
```

Inspection [read]:

- Android (`collect`, lines 521-535; `inspect_mobile`, lines 400-431): three split APKs `app-{arm64-v8a,armeabi-v7a,x86_64}-release.apk` and `app-release.aab`. The ABI set under `lib/` (APK) or `base/lib/` (AAB) must equal the expected set. Required libraries per ABI. Each `.so` is parsed as ELF: machine matches the ABI, type is shared object, 64-bit LOAD alignment ≥ 16384. `zipalign -c -P 16 -v 4` on each APK. `AndroidManifest.xml` must exist.
- OHOS (lines 536-543): `build/ohos/hap/entry-default-unsigned.hap` or `ohos/entry/build/default/outputs/default/entry-default-unsigned.hap`. ABI set under `libs/` must be exactly `arm64-v8a`. Required libraries, ELF machine 183, `module.json` present.
- Assets (`inspect_assets`, lines 334-346): every expected `flutter_assets/<key>` appears exactly once and its SHA-256 equals the source file.
- Windows and Linux (`inspect_desktop`, lines 440-467): required files (`<exe>`, `flutter_windows.dll`, `data/app.so`, `data/icudtl.dat`; or `<exe>`, `lib/libflutter_linux_gtk.so`, `lib/libapp.so`, `data/icudtl.dat`), PE x64 check, ELF check, native bridge libraries loaded or export-checked.
- macOS and iOS (lines 468-502): `Info.plist` → executable; `lipo -archs` on Runner, `App.framework`, `Flutter(MacOS).framework`; `nm -gU` export check; macOS adds `codesign --verify --deep --strict --verbose=2` and `codesign --display --verbose=4`.
- Core binding (`core_source_binding` in `inspect_lua_hap.py:45-104`): `.dart_tool/package_config.json` must resolve `qfli_studio_core` to the sibling checkout.

Packaging [read] `ci_app_build.py:508-579`: directories (desktop bundles, `.app`, web) become `packages/<product>-<platform>-<arch>.tar.gz` with `dereference=False` so Apple symlinks and Unix modes survive `upload-artifact`. Windows is also a `.tar.gz`. Files (APK, AAB, HAP) are copied unchanged. Everything is staged in a temporary directory and moved to `packages/` only after every inspection passed.

Failure handling [read] `ci_app_build.py:620-648`: `invalidate_packages` sets `status: failed`, empties `packages`, deletes `SHA256SUMS` and the `packages/` directory. A failed job still uploads `reports/` and the failed manifest. `annotate_command_failure` (lines 59-83) emits a bounded, redacted `::error::` annotation.

Licences: copied in `finalize` (lines 639-648).

### 7.2 qfli_dart (inline YAML steps, per-workflow layouts)

Artifact names: `app-<name>` where name is `windows-x64`, `linux-x64`, `android-arm64-v8a`, `android-x86_64`, `macos-arm64`, `macos-x64`; `app-ios-arm64-unsigned-xcarchive`; `app-ohos-arm64-unsigned`; plus `native-*` artifacts. `retention-days: 30`, `if-no-files-found: error`, default compression. Each job appends a download link to `$GITHUB_STEP_SUMMARY` from `steps.<id>.outputs.artifact-url`.

File names [read] `application-build.yml:119-142`, `apple-build.yml:136, 251`:

| Platform | File | Format |
|---|---|---|
| Android | `qfli-dart-<name>-test-signed.apk` | APK copied from `build/app/outputs/flutter-apk/app-release.apk` |
| Windows | `qfli-dart-windows-x64.zip` | ZIP_DEFLATED of `build/windows/x64/runner/Release`, entries prefixed with the name |
| Linux | `qfli-dart-linux-x64.tar.gz` | tar.gz of `build/linux/x64/release/bundle` |
| macOS | `QFLIDartWing-macos-<arch>.tar.gz` | `tar -czf` of the `.app` |
| iOS | `QFLIDartWing-ios-arm64-unsigned.xcarchive.zip` | `ditto -c -k --sequesterRsrc --keepParent` of `build/ios/archive/Runner.xcarchive` |
| OHOS | `entry-default-unsigned.hap`, `ohos-default-unsigned.app` | copied unchanged |

Each artifact directory holds the package, `SHA256SUMS`, `provenance.json`; Apple artifacts add `SIGNING.txt` and `flutter-version.json`; OHOS adds `hap-inspection.json` and `app-hap-<n>-inspection.json`.

`provenance.json` fields [read]:

- Android/Windows/Linux (`application-build.yml:146-151`): `commit`, `runId`, `coreCommit`, `flutterCommit`, `platform`, `architecture`, `signing` (`'ephemeral debug key'` or `'unsigned'`), `uiRuntimeVerified: false`.
- macOS (`apple-build.yml:165-175`): `applicationCommit`, `repository`, `runId`, `coreCommit`, `flutterCommit`, `platform`, `architecture`, `signing: 'ad hoc'`, `notarized: false`, `applicationRuntimeVerified: false`, `validation: [...]`.
- iOS (`apple-build.yml:262-272`): same base plus `signing: 'unsigned'`, `deviceRuntimeVerified: false`, `validation: [...]`.
- OHOS (`ohos_build.py:233-244`): `applicationCommit`, `coreCommit`, `flutterCommit`, `flutterTag`, `runUrl`, `platform: "HarmonyOS"`, `architecture: "arm64-v8a"`, `signing: "unsigned"`, `nativeLibrarySourceHapSha256`, `deviceRuntimeVerified: false`, `toolchain{archiveSha256, archiveSize, archiveSource (query removed), archiveVersion, sourceReference, sdk}`, `flutter` (the `--version --machine` JSON).

Inspection [read]:

- Android APK ABI check, `application-build.yml:123-129`:

```python
              with zipfile.ZipFile(target) as package:
                  names = package.namelist()
                  abi = os.environ['CI_ABI']
                  actual_abis = {n.split('/')[1] for n in names if n.startswith('lib/')}
                  assert actual_abis == {abi}, f'Unexpected APK ABIs: {actual_abis}'
                  for lib in ['libflutter.so', 'libapp.so', 'libqfli_dartvm.so']:
                      assert f'lib/{abi}/{lib}' in names, f'Missing {lib}'
```

- macOS (`apple-build.yml:130-140`): `lipo <binary> -verify_arch <arch>` (binary first), `codesign --verify --deep --strict --verbose=2` on the built app **and again after extracting the tar.gz**.
- iOS (`apple-build.yml:243-249`): `lipo … -verify_arch arm64` on `Runner`, `App.framework/App`, `Flutter.framework/Flutter`.
- OHOS (`ohos_build.py:197-253`): `tool/ohos/inspect_dart_hap.py <hap> --abi arm64-v8a --project … --report …` for the HAP and for every HAP nested in the APP; native libraries under `libs/arm64-v8a/` extracted into a second artifact.

### 7.3 Conventions shared by both siblings

- Every third-party action pinned to a full commit SHA with a version comment: `actions/checkout@3d3c42e5…` v7.0.1, `actions/upload-artifact@cf430e03…` v7.0.2. qfli_sql's existing `native-build.yml` already uses these two SHAs.
- `permissions: contents: read`; `persist-credentials: false`; `fail-fast: false`.
- App checked out into a named subdirectory, core beside it at `573d1b6…`, `defaults.run.working-directory` set to the app directory, `shell: bash` on every runner including Windows.
- Unix bundles archived as tar.gz to keep modes and symlinks.
- SHA-256 file named `SHA256SUMS`, format `<digest>  <relative path>`.
- A JSON record that binds the package to the app commit, core commit, Flutter commit and run ID, and states signing and "runtime not verified" explicitly.
- Android release signed with the debug key; iOS and OHOS unsigned; macOS ad hoc; Windows unsigned.
- OHOS: only `arm64-v8a`, `--target-platform ohos-arm64`, `--no-codesign`, signing config removed from the CI copy only.
- No GitHub Release is created. Artifacts only.

qfli_sql's own existing convention [read] `.trellis/spec/backend/native-ci.md`, `native-build.yml`: `native-<platform>-<abi>` artifact names, separate `native-*-logs` artifacts uploaded with `if: always()`, `retention-days: 14`, `compression-level: 0`, `manifest.json` + `SHA256SUMS` written by `tool/ci/package_native.py`, repository `LICENSE` included in each package, download hint in `$GITHUB_STEP_SUMMARY`. The 14-day retention and `compression-level: 0` match qfli_lua, not qfli_dart.

---

## 8. Question 7 — recommendation for qfli_sql

**Recommendation: strategy A (pinned Flutter-OH `3.41.9+ohos-1.0.2` for all six platforms), with the ErBWs `26.0.0.821` archive for the OHOS job.** This is a recommendation derived from the evidence below; the trade-offs are stated after it.

Evidence for A:

1. **No source change and no core patch.** qfli_sql compiles `TargetPlatform.ohos` at `lib/main.dart:49` and `test/startup_test.dart:93`. The unpatched core at `573d1b6` uses it in nine files and uses `OhosView`. On the fork all of this compiles as written. Strategy B requires editing qfli_sql's own `lib/main.dart` and test (section 3.3) in addition to carrying the core patch, and the patch must be re-validated whenever the core pin moves (`prepare_core.py` hard-codes the revision).
2. **Same SDK family as local development.** The app is developed against a Flutter-OH tree with Dart 3.11.5 and upstream engine `42d3d75a…`. The pinned tag has the same Dart version and the same upstream engine revision. qfli_sql's lock requires `dart >=3.11.5`; the helper enforces `3.11.5`.
3. **One run proved every required target with the same inputs.** qfli_lua run 43954515357 passed Android, iOS, OHOS, Linux, Windows and both macOS architectures with the same core pin and an OHOS profile whose `compatibleSdkVersion`, `targetSdkVersion`, `runtimeOS` and `modelVersion` equal qfli_sql's.
4. **The known pitfalls are already encoded in one helper**: tag-ref fetch with retry, `--no-enable-ohos`, pinned tooling overrides, API 26 SDK, `compileSdkVersion` removal, `CODE_SIGNING_REQUIRED=YES`, staged packaging with invalidation on failure.
5. **Dependency resolution is identical under both strategies** (section 4), so A adds no pub-side risk.

Trade-offs of A, stated as facts:

- Every job, including Windows and macOS, depends on gitcode.com (SDK fetch and two tooling Git dependencies) and on the Huawei OBS bucket (Dart SDK, host artifacts). Under B only the OHOS job has these dependencies.
- The proof for A is one fully green run plus bootstrap passes in two earlier runs. Reliability over many runs is unmeasured.
- The ErBWs archive is a third-party repackaging. The dbankcdn ZIP is on an official host but its URL was found in a third-party workflow and carries a signed query.

Fallback, also proven: strategy B for the five non-OHOS platforms if gitcode or OBS proves unreliable from Windows or macOS runners. It costs a two-line source change in qfli_sql (to the `.name == 'ohos'` idiom used by qfli_dart) plus `prepare_core.py` and the patch.

### 8.1 Smallest helper set under `tool/ci/`

For strategy A:

| New file | Source to adapt | Purpose |
|---|---|---|
| `tool/ci/app_build.py` | `qfli_lua/tools/ci_app_build.py` | `init`, `setup-flutter`, `setup-ohos`, `build`, `finalize`. Pins, environment, unsigned profile, inspection, staging, manifest, checksums |
| `tool/ci/test_app_build.py` | `qfli_lua/tools/test_ci_app_build.py` | Regression tests the workflow runs before building (sibling convention; the build works without it) |

`ci_app_build.py` imports four names from `inspect_lua_hap.py` (`CORE_ASSETS`, `REQUIRED_EXPORTS`, `core_source_binding`, `elf_info`). qfli_sql has no equivalent module: `tool/ohos/inspect_audit_hap.py` is specific to the audit HAP and needs a local DevEco SDK and JDK (`--sdk`, `--jdk` defaults point at `D:/ProgramFiles/Huawei/DevEco Studio`). `elf_info` is 25 lines (`inspect_lua_hap.py:135-159`) and `core_source_binding` is 60 lines (`:45-104`). [inferred] Inlining both into `app_build.py` keeps the set at one script plus its test. The existing `tool/ci/package_native.py` already holds a `digest` helper and a manifest/SHA256SUMS writer for native packages; it does not cover application packages.

Parts of `ci_app_build.py` that are qfli_lua-specific and must be replaced, not copied: `REQUIRED_EXPORTS` and the `libqfli_lua.so`/`libqfli_script.so` names (lines 386-389, 410, 453), executable and bundle names `qfli_lua.exe`, `qfli_lua`, `QFLIScript.app` (lines 442-443, 557), archive prefix `qfliscript-` (line 568), `expected_assets` folders `assets/content` and `assets/runtime` (lines 326-331), the licence list (lines 641-646), the Web branch and Web tests (lines 603-609), `FLUTTER_XCODE_MACOSX_DEPLOYMENT_TARGET: "11.0"` (qfli_sql's Xcode project sets `MACOSX_DEPLOYMENT_TARGET = 10.15`, `macos/Runner.xcodeproj/project.pbxproj:477`), and the Windows MSYS2 prerequisite step in `apps.yml:118-137`.

For strategy B the minimum would be four files (`prepare_core.py`, `stock-flutter-core.patch`, `ohos_build.py`, `ohos-command-line-tools.lock.json`), an OHOS HAP inspector, and inline packaging steps in three workflows.

---

## 9. Unknowns / must be proven by a real run

1. **Native prerequisites of the qfli_sql application build.** This is outside the toolchain topic but blocks it. [read] `native/CMakeLists.txt:46-56` stops with `FATAL_ERROR "Oracle MySQL runtime resources are missing; build native/mysql first"` when `build/mysql-port/package/rawfile/mysql/runtime.json` or any of four `libqfli_mysql*.so` files is absent. [read] `android/app/build.gradle.kts:133-143` checks for staged files under `native/build/mysql-android` and names `native/mysql/android/stage.ps1`. Neither sibling has such a prerequisite. The existing `native-build.yml` produces `native-ohos-arm64` and `native-android-<abi>` artifacts that contain these inputs. How the application workflow obtains and stages them is not answered by any sibling pattern.
2. **OHOS ABI list.** [read] `ohos/entry/build-profile.json5` has `abiFilters: ["arm64-v8a", "x86_64"]`. The native CI builds only OHOS arm64 (`native/CI.md:65`). Whether `flutter build hap --target-platform ohos-arm64` restricts the CMake configuration to arm64, or whether Hvigor also configures x86_64 and hits the `FATAL_ERROR`, is unknown.
3. **Android ABI set.** [read] `android/app/build.gradle.kts:67` maps only `android-arm64` and `android-x64`. qfli_lua builds `--split-per-abi` including `armeabi-v7a`. Whether qfli_sql's Gradle script accepts a default three-ABI build is unknown; qfli_dart's per-ABI `--target-platform android-<arch>` form matches the Gradle mapping.
4. **Desktop and Apple native inputs.** [read] `macos/Runner.xcodeproj/project.pbxproj:305` runs `native/mysql/macos/bundle.py` as a build phase. Its inputs on a clean runner were not examined. Linux and Windows CMake files had no `mysql` match in the search used here; they were not read in full.
5. **Flutter-OH on `windows-2025` and `macos-26` for this app.** Proven once for qfli_lua. qfli_sql has a different plugin (`qfli_sqlite_native`, an FFI plugin for android, windows, linux, ios, macos) and different native code.
6. **`flutter precache --ohos` plus `flutter build hap` with the OHOS native CMake project.** qfli_lua's HAP also builds native code through Hvigor, so the path is exercised, but qfli_sql's `ohos/entry/hvigorfile.ts` stages the MySQL runtime before the build.
7. **gitcode and Huawei OBS reliability.** No failure is recorded in either sibling. No repeated-run data exists.
8. **Xcode versions.** Neither sibling records the Xcode version on `macos-15`, `macos-15-intel` or `macos-26`, and neither selects one explicitly. qfli_sql's own spec mentions Xcode 16.4 for the iOS SQLite job on `macos-15` (`.trellis/spec/backend/native-ci.md:49`).
9. **iOS deployment target.** qfli_sql sets `IPHONEOS_DEPLOYMENT_TARGET = 13.0` (`ios/Runner.xcodeproj/project.pbxproj:353`). Whether the pinned Flutter accepts 13.0 for this project was proven for qfli_lua (iOS 13) but not for qfli_sql.
10. **Runner disk space on the OHOS job.** The SDK archive is 2.27 GB compressed (ErBWs) and is extracted on the runner alongside the Flutter SDK, the engine cache and the MySQL native inputs. Both siblings passed without freeing disk space; qfli_sql's extra inputs change the total.
11. **`HW-CC-Expire` semantics** for the dbankcdn URL (section 6.2).
12. **Strict-JSON parse of `ohos/build-profile.json5`** was judged by reading, not by executing a parser (section 6.4).
13. **`flutter analyze` / `flutter test` in CI.** Under strategy A these compile `TargetPlatform.ohos` in `test/startup_test.dart`. qfli_lua's app workflow runs no analysis or host tests except Web tests. Many qfli_sql host tests load `native/build/<os>/qfli_sqlite.dll|libqfli_sqlite.so` (for example `test/sqlite_ffi_test.dart:12-20`), which a clean runner does not have.

## Caveats / Not Found

- The shell tool became unavailable near the end of the session. Three planned checks were not executed: the strict-JSON parse of the qfli_sql profile, a listing of `qfli_lua/build/app-ci`, and a field dump of `artifact-verification.json` beyond its first 90 lines.
- `qfli_python`, `qfli_web`, `qfli_go`, `qfli_rust`, `qfli_c` and `qfli_java-native-ci` have **native-library** workflows only. None builds a Flutter application, none checks out Flutter. They obtain an OpenHarmony **native** SDK from `repo.huaweicloud.com/openharmony/os/<5.0.0|5.1.0|6.1>-Release/ohos-sdk-windows_linux-public.tar.gz` or their own scripts. They provide no evidence for either Flutter strategy. `qfli_json` and `qfli_note` have no workflows.
- qfli_dart's installer task (`.trellis/tasks/11-17-installer-packages`, branch `ci/installer-packages`) is uncommitted work in progress with every acceptance item unchecked. Its `package_installer.py` and `windows_installer.iss` have **no** real-run evidence yet.
- Job logs of the sibling runs were not downloaded. All run outcomes above are taken from the siblings' own recorded evidence files.
