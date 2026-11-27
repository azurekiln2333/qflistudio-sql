# Research: Windows x64 and Linux x64 desktop application build inputs

- **Query**: What does `flutter build windows|linux --release` need in order to produce a complete QFLISQLab bundle that contains the real Oracle MySQL runtime, on GitHub-hosted runners (windows-2022/2025, ubuntu-24.04)?
- **Scope**: mixed (repository read + external URL/package verification)
- **Date**: 2026-11-17

Legend used below:

- **[read]** — taken directly from a file in the repository or a sibling repository (file:line given).
- **[verified]** — fetched over HTTP on 2026-11-17 (status, size, checksum file or index content).
- **[inferred]** — a conclusion drawn from what was read. No build or run confirmed it.
- **[not verified]** — general knowledge or expectation. Nothing in this session confirmed it.

No build was run. No large archive was downloaded. The last verification step
(downloading the Oracle `.deb` files and the minimal tarball to list their
contents and compute SHA-256) could not run because the shell tool was
unavailable at the end of the session. The affected items are marked.

---

## Files Found

| File Path | Description |
|---|---|
| `windows/CMakeLists.txt` | Flutter Windows app project, install rules, generator-expression install prefix |
| `linux/CMakeLists.txt` | Flutter Linux app project, `bundle/` install rules |
| `windows/flutter/generated_plugins.cmake`, `linux/flutter/generated_plugins.cmake` | Pull the FFI plugin `qfli_sqlite_native` into the app build |
| `native/pubspec.yaml` | Declares `qfli_sqlite_native` as `ffiPlugin: true` for windows/linux |
| `native/windows/CMakeLists.txt`, `native/linux/CMakeLists.txt` | Plugin entry: SQLite runtime + default `QFLI_ORACLE_HOME` + MySQL desktop subdirectory |
| `native/runtime/CMakeLists.txt` | Builds `qfli_sqlite` shared library |
| `native/mysql/desktop/CMakeLists.txt` | Builds `qfli_mysql_bridge` + `qfli_mysql_launcher`, installs the Oracle distribution |
| `native/mysql/desktop/stage-windows.ps1` | Verifies and extracts the official Windows ZIP |
| `native/mysql/desktop/stage-linux.sh`, `stage-linux-dependencies.cmake` | Copies an installed system Oracle server + dependency closure |
| `native/mysql/desktop/README.md` | Documented build/package flow and verification status |
| `native/mysql/desktop/launcher.cpp` | Owner-bound launcher (Job Object / PDEATHSIG) |
| `native/mysql/desktop/runtime_test.dart` | Real-engine lifecycle script (plain Dart) |
| `test/mysql_desktop_database_test.dart` | Adapter test gated by `QFLI_MYSQL_TEST_BUNDLE` |
| `lib/local_mysql_runtime.dart` | Runtime discovery, version check, server arguments |
| `native/mysql/prepare-source.sh`, `native/mysql/patches/0001-ohos-platform.patch` | Source tarball verification + OHOS patch |
| `.github/workflows/native-build.yml` | Only existing workflow (mobile native runtimes) |
| `.trellis/spec/backend/mysql-desktop-runtime.md` | Spec for the desktop runtime |
| `native/build/mysql-client-windows/{CMakeCache.txt,install_manifest.txt}` | Earlier local MinGW standalone build + install (237 files) |
| `native/build/mysql-client-linux/{CMakeCache.txt,install_manifest.txt}` | Earlier local WSL standalone build + install (118 files) |
| `../qfli_dart/.github/workflows/application-build.yml` | Sibling desktop CI (zip / tar.gz) |
| `../qfli_dart/tool/ci/package_installer.py`, `../qfli_dart/tool/ci/windows_installer.iss` | Sibling installer tooling (untracked there) |
| `../qfli_lua/.github/workflows/apps.yml`, `../qfli_lua/tools/ci_app_build.py` | Sibling desktop CI (tar.gz of runner directory) |

---

## Findings

### 1. Build chain from `flutter build <platform> --release` to the MySQL runtime

**Chain [read]**

1. App project: `windows/CMakeLists.txt:58` and `linux/CMakeLists.txt:75` run
   `include(flutter/generated_plugins.cmake)`.
2. `windows/flutter/generated_plugins.cmake` / `linux/flutter/generated_plugins.cmake`
   list `FLUTTER_FFI_PLUGIN_LIST qfli_sqlite_native`. They call
   `add_subdirectory(flutter/ephemeral/.plugin_symlinks/qfli_sqlite_native/<windows|linux> plugins/qfli_sqlite_native)`
   and append `${qfli_sqlite_native_bundled_libraries}` to `PLUGIN_BUNDLED_LIBRARIES`.
   The plugin is the path package `native/` (`pubspec.yaml`: `qfli_sqlite_native: path: native`;
   `native/pubspec.yaml`: `ffiPlugin: true` for windows and linux).
3. `native/windows/CMakeLists.txt:3` and `native/linux/CMakeLists.txt:3`:
   `add_subdirectory(../runtime ...)` builds `qfli_sqlite` (SQLite + `qfli_sql_bridge.c`).
   Line 4-5 exports `$<TARGET_FILE:qfli_sqlite>` as the plugin's bundled library.
4. `native/{windows,linux}/CMakeLists.txt:6-8` set the default `QFLI_ORACLE_HOME`.
5. `native/{windows,linux}/CMakeLists.txt:9`: `add_subdirectory(../mysql/desktop ...)`.
6. `native/mysql/desktop/CMakeLists.txt` builds `qfli_mysql_bridge` (line 21) and
   `qfli_mysql_launcher` (line 35) and installs them plus the Oracle distribution
   under the relative destination `qfli_mysql/` (lines 53-75).

There is no opt-out switch. A desktop Flutter build always configures the MySQL
subdirectory.

**Variables [read]**

| Variable | Kind | Default | Where |
|---|---|---|---|
| `QFLI_MYSQL_SOURCE` | env, CMake cache | `<repo>/build/mysql-port/mysql-8.4.6` | `native/mysql/desktop/CMakeLists.txt:4-7` |
| `QFLI_ORACLE_HOME` (Windows) | env, CMake cache | `<repo>/native/build/mysql/windows/mysql-8.4.6-winx64` | `native/windows/CMakeLists.txt:6-8` |
| `QFLI_ORACLE_HOME` (Linux) | env, CMake cache | `<repo>/native/build/mysql/linux` | `native/linux/CMakeLists.txt:6-8` |
| `RAPIDJSON_INCLUDE_DIR` | CMake cache (find_path result) | `${QFLI_MYSQL_SOURCE}/extra/rapidjson/include` as HINT | `native/mysql/desktop/CMakeLists.txt:9-10` |
| `ORACLE_INCLUDE`, `ORACLE_LIBRARY` (Windows) | CMake cache | `${QFLI_ORACLE_HOME}/include`, `${QFLI_ORACLE_HOME}/lib` (`libmysql` first, then `mysqlclient`) | `native/mysql/desktop/CMakeLists.txt:11-14` |
| `mysqlclient` pkg-config module (Linux) | pkg-config (`PKG_CONFIG_PATH`) | system search path | `native/mysql/desktop/CMakeLists.txt:16-18` |
| `QFLI_MYSQL_SYSTEM_SERVER` | env for `stage-linux.sh` | `/usr/sbin/mysqld` | `native/mysql/desktop/stage-linux.sh:6` |
| `QFLI_MYSQL_SYSTEM_SHARE` | env for `stage-linux.sh` | `/usr/share/mysql` | `native/mysql/desktop/stage-linux.sh:7` |
| `QFLI_MYSQL_SYSTEM_PLUGIN` | env for `stage-linux.sh` | `/usr/lib/mysql/plugin` | `native/mysql/desktop/stage-linux.sh:8` |
| `QFLI_MYSQL_BUNDLE` | runtime env | `<dir of executable>/qfli_mysql` | `lib/local_mysql_runtime.dart:430-448` |

Notes on precedence [read + inferred]:

- `native/{windows,linux}/CMakeLists.txt:6` sets the default only when the
  CMake variable is unset **and** the environment variable is not defined.
  `native/mysql/desktop/CMakeLists.txt:8` then runs
  `set(QFLI_ORACLE_HOME "$ENV{QFLI_ORACLE_HOME}" CACHE PATH ...)`. A plain
  `set(... CACHE ...)` does not replace an existing cache entry, so the default
  from step 4 survives. [inferred from CMake cache semantics]
- If the environment defines `QFLI_ORACLE_HOME`, that value is used.
- Flutter passes no `-D` for these variables. On CI the only practical inputs
  are the environment variables or the default paths. [inferred]

**Failure modes [read]**

| Condition | Result | Where |
|---|---|---|
| `rapidjson/document.h` not found | Configure error (`find_path ... REQUIRED`) | `CMakeLists.txt:9-10` |
| Windows: `${QFLI_ORACLE_HOME}/include/mysql.h` missing | Configure error (`NO_DEFAULT_PATH REQUIRED`) | `CMakeLists.txt:12` |
| Windows: no `libmysql`/`mysqlclient` library in `${QFLI_ORACLE_HOME}/lib` | Configure error | `CMakeLists.txt:13-14` |
| Linux: `pkg-config` missing or `mysqlclient.pc` not found | Configure error (`pkg_check_modules ... REQUIRED`) | `CMakeLists.txt:16-17` |
| `QFLI_ORACLE_HOME` non-empty and `bin/mysqld[.exe]` missing | `FATAL_ERROR "Stage the full Oracle server distribution before packaging: <path>"` | `CMakeLists.txt:55-58` |
| `QFLI_ORACLE_HOME` evaluates empty | The whole server install block is skipped without a message | `CMakeLists.txt:55` |
| CMake older than 3.20 | Configure error | `CMakeLists.txt:1` |

Observations [read + inferred]:

- The RapidJSON lookup uses `HINTS` without `NO_DEFAULT_PATH`
  (`CMakeLists.txt:9-10`). A system RapidJSON (for example Ubuntu `rapidjson-dev`)
  could satisfy it. The spec states "CMake requires verified Oracle source
  RapidJSON headers" (`.trellis/spec/backend/mysql-desktop-runtime.md`, Packaging section). [inferred]
- The empty-`QFLI_ORACLE_HOME` skip can only happen when the environment
  variable is defined but empty. On Windows the `find_path` at line 12 then
  fails first. On Linux the build would succeed with bridge + launcher only. [inferred]
- On Linux the bridge links against whatever `pkg-config mysqlclient` returns.
  It does not use `QFLI_ORACLE_HOME` for headers or libraries (`CMakeLists.txt:15-19`).

### 2. Windows inputs

**Oracle ZIP [read + verified]**

- URL: `https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-winx64.zip`
  (`native/mysql/desktop/README.md:13`). HTTP 200, 260,772,595 bytes. [verified]
- SHA-256 pinned in the repo: `b6c152f9f3aaa7294eb47db698e47974d37b261bf3cab4f90dc1243bb5ecd204`
  (`native/mysql/desktop/stage-windows.ps1:6`, `README.md:14`). Not recomputed in this session.
- Oracle publishes MD5 `73022866eb641b8ea8b22b81f8be1694` and a detached `.asc`
  signature for this file. [verified] Oracle publishes no SHA-256 for archive files.
- `stage-windows.ps1 -Archive <zip>` checks the SHA-256, refuses an existing
  `<Destination>/mysql-8.4.6-winx64`, runs `Expand-Archive`, requires
  `bin/mysqld.exe`, `lib/libmysql.dll`, `include/mysql.h`,
  `share/english/errmsg.sys`, `LICENSE`, and writes `runtime.json`
  (`stage-windows.ps1:1-20`).
- Default destination `native/build/mysql/windows` (`stage-windows.ps1:3`)
  produces `native/build/mysql/windows/mysql-8.4.6-winx64`. This equals the
  default `QFLI_ORACLE_HOME` (`native/windows/CMakeLists.txt:7`). No environment
  variable is needed when the default destination is used.

**Source tree for RapidJSON [read + verified]**

- URL: `https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6.tar.gz`. HTTP 200,
  479,211,975 bytes, MD5 `33a1d8f60875f1f28cc7551015082c63`. [verified]
- SHA-256 pinned in the repo: `a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7`
  (`.github/workflows/native-build.yml:28`). Not recomputed in this session.
- The desktop build reads only `extra/rapidjson/include` from that tree
  (`native/mysql/desktop/CMakeLists.txt:9-10`; `native/src/qfli_mysql_ffi.cpp:4-6`
  include `rapidjson/document.h`, `stringbuffer.h`, `writer.h`).
- `native/mysql/prepare-source.sh` verifies the tarball, extracts it and applies
  `native/mysql/patches/*.patch`. The only patch is `0001-ohos-platform.patch`.
  It touches no file under `extra/rapidjson`. A plain extraction of the verified
  tarball gives the same RapidJSON headers. `prepare-source.sh` is not required
  for the desktop build. [inferred from the patch file list]
- Default location without `QFLI_MYSQL_SOURCE`: `<repo>/build/mysql-port/mysql-8.4.6`
  (`CMakeLists.txt:5-7`, `README.md:25-26`).

**Compiler [read + inferred + verified]**

- `flutter build windows` uses the Visual Studio generator with MSVC. [not verified in this repo]
- Runner images list Visual Studio Enterprise 2022 17.14 with
  `Microsoft.VisualStudio.Component.VC.Tools.x86.x64`, Windows SDKs and CMake 3.31.6
  on both windows-2022 (image 20261112.366.7) and windows-2025 (image 20261111.331.1). [verified from `actions/runner-images` READMEs]
- The bridge and the launcher get `/W4 /EHsc` under MSVC, without `/WX`
  (`native/mysql/desktop/CMakeLists.txt:46-48`). The runner target uses
  `/W4 /WX /wd4100` through `APPLY_STANDARD_SETTINGS` (`windows/CMakeLists.txt:40-46`);
  the plugin does not call that function.
- `add_definitions(-DUNICODE -D_UNICODE)` at `windows/CMakeLists.txt:33` precedes
  the plugin include, so it applies to the bridge and the launcher. [inferred]
- The launcher has a Windows `wmain` entry (`launcher.cpp:27`). MinGW needs
  `-municode` (`CMakeLists.txt:44`). MSVC needs no flag. [inferred]
- Exports: `qfli_mysql_bridge` exports through `__declspec(dllexport)`
  (`native/src/qfli_mysql_ffi.h:6-18`). `qfli_sqlite` uses
  `WINDOWS_EXPORT_ALL_SYMBOLS ON` (`native/runtime/CMakeLists.txt:13-15`).
- `ORACLE_LIBRARY` resolved to `.../mysql-8.4.6-winx64/lib/libmysql.lib` in the
  earlier MinGW build (`native/build/mysql-client-windows/CMakeCache.txt`).
- Every earlier Windows native build in this repo used MinGW
  (`native/build/mysql-client-windows/CMakeCache.txt`: `/usr/bin/x86_64-w64-mingw32-g++`;
  `native/build/windows/CMakeCache.txt`: `D:/ProgramFiles/Dev-Cpp/MinGW64/bin/gcc.exe`).
  README: "Full Windows Flutter GUI build remains unverified without MSVC"
  (`native/mysql/desktop/README.md:90-91`).

**`qfli_mysql/` tree on Windows [read from `native/build/mysql-client-windows/install_manifest.txt`, 237 files]**

That manifest comes from `cmake --install --prefix <dir>` of the standalone
project, not from a Flutter build.

```
qfli_mysql/
  bin/   qfli_mysql_bridge.dll, qfli_mysql_launcher.exe, mysqld.exe, libmysql.dll (copy),
         mysql.exe, mysqladmin.exe, mysqldump.exe, mysqlbinlog.exe, ... (all Oracle tools),
         libcrypto-3-x64.dll, libssl-3-x64.dll, abseil_dll.dll, libprotobuf.dll,
         libprotobuf-lite.dll, jemalloc.dll, fido2.dll, libsasl.dll, libmecab.dll,
         krb5_64.dll, gssapi64.dll, comerr64.dll, k5sprt64.dll, krbcc64.dll, *.pl
  lib/   libmysql.dll, plugin/ (62 files), private/ (42), mecab/ (28)
  share/ <language>/errmsg.sys, charsets/ (26), ...
  docs/  INFO_BIN, INFO_SRC
  LICENSE
  README
```

- Install rules: `bin lib share docs licenses` directories, excluding `*.pdb`,
  `*-debug.*`, `*.a`, `*.lib`; then `LICENSE README runtime.json`; then
  `lib/libmysql.dll` again into `bin` (`CMakeLists.txt:59-74`).
- `runtime.json` is absent from that manifest. `stage-windows.ps1:18-19` writes
  it, so a tree staged by the script adds `qfli_mysql/runtime.json`. [inferred]
- The runtime needs at least: `bin/mysqld.exe` (`local_mysql_runtime.dart:96-107`),
  `bin/qfli_mysql_launcher.exe`, `bin/qfli_mysql_bridge.dll`
  (`local_mysql_runtime.dart:472-489`), `lib/plugin` and `share`
  (`local_mysql_runtime.dart:213-214`).

**VC++ redistributable [read + inferred]**

- "The official Microsoft Visual C++ runtime required by Oracle must be installed
  on the target Windows host." (`native/mysql/desktop/README.md:26-27`)
- The 237-file manifest contains no `vcruntime*`, `msvcp*`, `concrt*` or
  `ucrtbase*` file. The install rule copies the whole ZIP `bin` and `lib`, so the
  Oracle ZIP does not ship those DLLs in `bin` or `lib`. [inferred from the manifest]
- Nothing in this repo or in the sibling installer tooling bundles or installs
  the VC++ runtime.
- A Flutter MSVC build links the app, the bridge and the launcher against the
  dynamic CRT. [not verified]
- GitHub Windows runners carry Visual Studio, so the runtime is present on the
  build machine. A smoke test on the runner does not show whether a clean
  target host works. [inferred]

### 3. Linux inputs

**What `stage-linux.sh` reads [read: `native/mysql/desktop/stage-linux.sh:1-28`]**

| Input | Default | Used for |
|---|---|---|
| `$1` | `native/build/mysql/linux` | Destination. Must not exist (line 11) |
| `QFLI_MYSQL_SYSTEM_SERVER` | `/usr/sbin/mysqld` | Version check (line 9-10), copied to `bin/mysqld` (line 14) |
| `QFLI_MYSQL_SYSTEM_SHARE` | `/usr/share/mysql` | `cp -aL` to `share/` (line 15) |
| `QFLI_MYSQL_SYSTEM_PLUGIN` | `/usr/lib/mysql/plugin` | `cp -aL` to `lib/plugin` (line 16) |
| `pkg-config mysqlclient` | system | Must exist (line 12); `libdir` gives `libmysqlclient.so` (line 17) |
| `cmake` (>= 3.20) | system | Runs `stage-linux-dependencies.cmake` (line 18) |
| `/usr/share/doc/mysql-server-*/copyright`, `/usr/share/doc/mysql-client-*/copyright`, `/usr/share/doc/libmysqlclient*/copyright` | system | Copied to `licenses/<package>.txt` when present (lines 19-24) |
| `/usr/share/common-licenses/GPL-2` | system | Copied to `LICENSE` when present (line 25) |

- Version gate: the output of `mysqld --no-defaults --version` must contain
  `Ver 8.` and must not contain `MariaDB` (line 10). The script does not pin 8.4.6.
- The script writes `server-version.txt` (line 26). It writes no `runtime.json`.
- `stage-linux-dependencies.cmake:2-11` runs `file(GET_RUNTIME_DEPENDENCIES)` for
  the server executable and for `libmysqlclient.so`, excludes
  `libc|libm|libpthread|libdl|librt` and `ld-linux`, fails on an unresolved
  dependency and copies each dependency to `lib/` with `FOLLOW_SYMLINK_CHAIN`.
- The client library is passed as an input (`LIBRARIES`), so only its
  dependencies are copied. The earlier Linux manifest contains no
  `libmysqlclient.so*` (`native/build/mysql-client-linux/install_manifest.txt`). [read]
  The bridge links dynamically (`CMakeCache.txt`:
  `pkgcfg_lib_ORACLE_mysqlclient=/usr/lib/x86_64-linux-gnu/libmysqlclient.so`)
  and has RPATH `$ORIGIN` (`CMakeLists.txt:33`). On a host without a system
  `libmysqlclient`, loading the bridge would fail. [inferred]

**Packages that provide these inputs**

| Input | Ubuntu noble package | Oracle package |
|---|---|---|
| `/usr/sbin/mysqld`, `/usr/lib/mysql/plugin`, `/usr/share/mysql` | `mysql-server-core-8.0` [inferred from `licenses/mysql-server-core-8.0.txt` in the earlier manifest] | `mysql-community-server-core` [paths not verified] |
| `mysqlclient.pc`, `mysql.h`, `libmysqlclient.so` | `libmysqlclient-dev` (+ `libmysqlclient21`) [inferred from the earlier manifest] | `libmysqlclient-dev` (+ `libmysqlclient24`) |

**How ubuntu-24.04 can get Oracle MySQL**

Runner image fact [verified]: the ubuntu-24.04 image (20261111.370.1) ships
`MySQL 8.0.46-0ubuntu0.24.04.4` with the service disabled. The README does not
list `libmysqlclient-dev`. Whether the image has it is [not verified].

Option (a) — official generic Linux tarball

| File (under `https://cdn.mysql.com/archives/mysql-8.4/`) | Size | MD5 |
|---|---|---|
| `mysql-8.4.6-linux-glibc2.28-x86_64.tar.xz` | 919,559,404 | `3fd28aa10ce889a1778308c89120e55f` |
| `mysql-8.4.6-linux-glibc2.28-x86_64-minimal.tar.xz` | 66,009,936 | `bd553c0fb9bc3e990a584d02be910f70` |
| `mysql-8.4.6-linux-glibc2.17-x86_64.tar.xz` | 911,882,512 | `51b6576dedc974e255461cbefa246785` |
| `mysql-8.4.6-linux-glibc2.17-x86_64-minimal.tar.xz` | 61,503,884 | `a02644e50bd395dc8b6b3174ed060e98` |

All four returned HTTP 200. [verified] The full glibc2.28 tarball has a `.asc`.
`https://dev.mysql.com/get/Downloads/MySQL-8.4/<file>` redirects to the same
CDN URL. [verified]

- Version: exactly 8.4.6, fixed by the file name.
- Expected layout: `bin/mysqld`, `lib/libmysqlclient.so.24`, `lib/plugin/`,
  `lib/private/`, `lib/pkgconfig/mysqlclient.pc`, `include/mysql.h`, `share/`,
  `docs/`, `LICENSE`, `README`. [not verified: the archive was not downloaded]
- This layout would match `QFLI_ORACLE_HOME` directly (`bin lib share docs`,
  `LICENSE`, `README`; `CMakeLists.txt:59-71`), without `stage-linux.sh`. The
  bridge RPATH `$ORIGIN` would then find `libmysqlclient.so.24` in `qfli_mysql/lib`. [inferred]
- Risks: `mysqlclient.pc` inside the tarball probably has a fixed `prefix`
  (`/usr/local/mysql`), so `pkg_check_modules` needs a prefix override or a link
  at that path [not verified]. The `*-debug.*` exclusion does not match a file
  named `mysqld-debug`, so the full tarball would also install the debug server [inferred].
  The minimal tarball content (headers, `.pc` file) is [not verified]. No
  SHA-256 is pinned anywhere. This path has no evidence in the repo.

Option (b) — Oracle packages for Ubuntu 24.04

| File | Size | MD5 |
|---|---|---|
| `mysql-server_8.4.6-1ubuntu24.04_amd64.deb-bundle.tar` | 512,102,400 | `4c5f14b165621bf5b8d8e6f1dc10122c` |
| `mysql-community-server-core_8.4.6-1ubuntu24.04_amd64.deb` | 30,905,336 | `3b272159bbb2eef9dfa83c6d2e49d293` |
| `libmysqlclient-dev_8.4.6-1ubuntu24.04_amd64.deb` | 30,411,608 | `799133e12960b16b4814c2714136df92` |
| `libmysqlclient24_8.4.6-1ubuntu24.04_amd64.deb` | 1,483,288 | `26c14ddaf9141eb9a8490c78fbfa603e` |
| `mysql-common_8.4.6-1ubuntu24.04_amd64.deb` | 59,530 | `53b0e0a7a33a07a89fcb81b2473db77d` |
| `mysql-community-client-plugins_8.4.6-1ubuntu24.04_amd64.deb` | 1,434,630 | not fetched |

All under `https://cdn.mysql.com/archives/mysql-8.4/`, HTTP 200. [verified]

- The live APT index
  `https://repo.mysql.com/apt/ubuntu/dists/noble/mysql-8.4-lts/binary-amd64/Packages`
  lists only **8.4.13-1ubuntu24.04**. `apt-get install` from the repository
  yields 8.4.13, not 8.4.6. [verified]
- The 8.4.6 files are still reachable by direct pool URL, for example
  `https://repo.mysql.com/apt/ubuntu/pool/mysql-8.4-lts/m/mysql-community/mysql-community-server-core_8.4.6-1ubuntu24.04_amd64.deb`. [verified]
- Dependencies from the index (8.4.13 entries; same package set): [verified]
  - `libmysqlclient-dev` -> `libmysqlclient24 (= version)`
  - `libmysqlclient24` -> `mysql-common`, `mysql-community-client-plugins (= version)`, `libc6 (>= 2.38)`, `libgcc-s1`, `libssl3t64`, `libstdc++6 (>= 13.1)`, `zlib1g`
  - `mysql-community-server-core` -> `libaio1t64`, `libc6 (>= 2.38)`, `libgcc-s1`, `libmecab2`, `libnuma1`, `libssl3t64`, `libstdc++6 (>= 13.1)`, `libtirpc3t64`, `zlib1g`
- Version: exactly 8.4.6 when the five files are installed by path.
- Risks: the runner image already has Ubuntu MySQL 8.0.46 installed, so the
  Oracle packages may conflict with `mysql-server-core-8.0` / `libmysqlclient-dev` [inferred].
  The installed paths of the Oracle packages (share directory, plugin directory,
  `mysqlclient.pc` location) are [not verified]. The copyright globs in
  `stage-linux.sh:19` match `mysql-server-*` and `mysql-client-*`; a package
  named `mysql-community-server-core` would not match, so `licenses/` may hold
  only the client files [inferred]. `libmysqlclient.so.24` is not copied into
  the bundle (see above). No SHA-256 is pinned.

Option (c) — Ubuntu `mysql-server-core-8.0` + `libmysqlclient-dev`

- Version: 8.0.x (8.0.46 on the current image). It is not 8.4.6.
- This is the only Linux path with evidence: README "Linux Oracle 8.0.46 have
  real-engine evidence" (`native/mysql/desktop/README.md:90`); the earlier
  manifest lists `licenses/{libmysqlclient-dev,libmysqlclient21,mysql-client-core-8.0,mysql-server-core-8.0}.txt`
  and ICU 74 libraries.
- `stage-linux.sh` accepts it (`Ver 8.`). The runtime accepts any `8.x`
  (`lib/local_mysql_runtime.dart:131-139`).
- Risks: the version changes with Ubuntu updates and image updates. It cannot
  be pinned by SHA-256 (PRD R7). It is the Ubuntu build of Oracle MySQL, not an
  Oracle binary. `integration_test/mysql_native_test.dart:81` and
  `integration_test/support/sql_curriculum_runtime.dart:245-246` expect `8.4.6`.

**Verifiability summary**

- Oracle publishes MD5 and detached GPG `.asc` per archive file. It publishes
  no SHA-256 for archive files. [verified]
- `https://repo.mysql.com/RPM-GPG-KEY-mysql-2023` and `-2025` return HTTP 200. [verified]
- The repo pins SHA-256 only for the Windows ZIP and the source tarball. It pins
  nothing for a Linux binary input.
- No Linux input was downloaded in this session. A SHA-256 pin for PRD R7 must
  be computed from a download whose MD5 and `.asc` are checked.

**Recommendation (requested by the query)**

Option (a) with the `glibc2.28-x86_64-minimal` tarball looks the most reliable
for CI: the version is fixed by file name, it does not touch the MySQL packages
preinstalled on the runner, and its `lib/` would carry `libmysqlclient.so.24`
into the bundle. This recommendation rests on a layout that is [not verified].
Its risks are the `mysqlclient.pc` prefix, unknown minimal-tarball content, no
existing evidence, and the missing SHA-256 pin. Option (c) is the fallback with
real evidence, at the cost of version 8.0.x and no pin. PRD R5 asks for "an
Oracle MySQL runtime" without a version (`prd.md:49`).

### 4. System packages

**Flutter Linux desktop build**

- `linux/CMakeLists.txt:54-55` requires `gtk+-3.0` through pkg-config. The app
  compiles with `-Wall -Werror` (`linux/CMakeLists.txt:44`).
- Sibling workflows install:
  `sudo apt-get install -y clang cmake ninja-build pkg-config libgtk-3-dev libstdc++-12-dev`
  (`../qfli_dart/.github/workflows/application-build.yml`,
  `../qfli_lua/.github/workflows/apps.yml:99-103`).
- Runner image ubuntu-24.04 already lists Clang 16/17/18, CMake 3.31.6,
  Ninja 1.13.2, pkg-config 1.8.1, g++ 13.2, `libssl-dev`, `patchelf`, `xvfb`,
  `dpkg-dev`, `fakeroot`. It does not list `libgtk-3-dev`. [verified]

**MySQL bridge and launcher**

- CMake >= 3.20 (`native/mysql/desktop/CMakeLists.txt:1`,
  `stage-linux-dependencies.cmake:1`).
- `pkg-config` plus a `mysqlclient.pc` with headers and `libmysqlclient.so`
  (`CMakeLists.txt:16-17`).
- C++17 compiler (`CMakeLists.txt:28`, `36`). Flags `-Wall -Wextra -Werror`
  (`CMakeLists.txt:50`). The earlier Linux build used `/usr/bin/c++`
  (`native/build/mysql-client-linux/CMakeCache.txt`). Flutter uses clang. A
  clang build of these two targets has no evidence. [inferred]
- RapidJSON headers from the Oracle source tree (`CMakeLists.txt:9-10`).
- The launcher uses libc only (`launcher.cpp:78-98`).
- `qfli_sqlite` needs Threads and `libm` (`native/runtime/CMakeLists.txt:19-22`).
- The apt list in `.github/workflows/native-build.yml:77-78` (`bison`,
  `libtirpc-dev`, `rpcsvc-proto`, ...) serves the from-source MySQL builds for
  Android/OHOS. The desktop bridge does not need it.

### 5. Bundle layouts and files to assert

**Windows — `build/windows/x64/runner/Release/`** [Flutter layout: read from `windows/CMakeLists.txt:65-108`; `qfli_mysql` part inferred]

```
qfli_sql.exe                      windows/CMakeLists.txt:7, 75
flutter_windows.dll               :81
qfli_sqlite.dll                   :84-88 (plugin bundled library; PREFIX "" in native/runtime/CMakeLists.txt:16-18)
file_selector_windows_plugin.dll  [inferred: federated plugin in generated_plugins.cmake]
data/icudtl.dat                   :78
data/app.so                       :106-108
data/flutter_assets/              :102-103
qfli_mysql/bin/qfli_mysql_bridge.dll
qfli_mysql/bin/qfli_mysql_launcher.exe
qfli_mysql/bin/mysqld.exe
qfli_mysql/bin/libmysql.dll
qfli_mysql/bin/libssl-3-x64.dll
qfli_mysql/bin/libcrypto-3-x64.dll
qfli_mysql/lib/plugin/
qfli_mysql/share/english/errmsg.sys
qfli_mysql/share/charsets/
qfli_mysql/docs/INFO_BIN, INFO_SRC
qfli_mysql/LICENSE, README, runtime.json
```

**Linux — `build/linux/x64/release/bundle/`** [Flutter layout: read from `linux/CMakeLists.txt:81-128`; `qfli_mysql` part from the earlier manifest]

```
qfli_sql                          linux/CMakeLists.txt:7, 94
lib/libflutter_linux_gtk.so       :100
lib/libapp.so                     :125-128
lib/libqfli_sqlite.so             :103-107
lib/libfile_selector_linux_plugin.so  [inferred]
data/icudtl.dat                   :97
data/flutter_assets/              :121-122
qfli_mysql/bin/mysqld
qfli_mysql/bin/qfli_mysql_launcher
qfli_mysql/lib/libqfli_mysql_bridge.so
qfli_mysql/lib/plugin/            (30 files in the 8.0.46 manifest)
qfli_mysql/lib/lib{aio,crypto,ssl,icu*,lz4,numa,protobuf-lite,zstd,z,stdc++,gcc_s,event_*,resolv}.so.*   (option b/c staging)
qfli_mysql/share/english/errmsg.sys
qfli_mysql/share/charsets/
qfli_mysql/licenses/*.txt         (option b/c staging)
qfli_mysql/LICENSE
```

`server-version.txt` from `stage-linux.sh:26` is not in the install list
(`CMakeLists.txt:67`: only `LICENSE README runtime.json`), so it does not reach
the bundle. [read]

Runtime-required subset (both platforms) [read: `lib/local_mysql_runtime.dart:96-107, 209-234, 429-491`]:
`qfli_mysql/bin/mysqld[.exe]`, `qfli_mysql/bin/qfli_mysql_launcher[.exe]`,
`qfli_mysql/bin/qfli_mysql_bridge.dll` or `qfli_mysql/lib/libqfli_mysql_bridge.so`,
`qfli_mysql/lib/plugin`, `qfli_mysql/share`.

Sibling inspection lists for comparison: `qfli_lua` asserts
`<app>.exe`, `flutter_windows.dll`, `data/app.so`, `data/icudtl.dat` on Windows
and `<app>`, `lib/libflutter_linux_gtk.so`, `lib/libapp.so`, `data/icudtl.dat`
on Linux (`../qfli_lua/tools/ci_app_build.py`).

### 6. Headless tests

**`native/mysql/desktop/runtime_test.dart`** [read]

- Plain Dart program: `main(List<String> arguments)` (line 19). Arguments:
  `<bundle> <bridge library> <launcher>` (lines 22-35).
- Imports `package:qfli_sql/local_mysql_runtime.dart`, `mysql_ffi.dart`,
  `package:path` (lines 6-9). It needs the app package config, so it runs after
  `flutter pub get`.
- Optional env: `QFLI_MYSQL_TEST_SERVER`, `QFLI_MYSQL_TEST_USER`,
  `QFLI_MYSQL_TEST_PLUGIN_DIRECTORY` (lines 31-34).
- It re-spawns itself with `Platform.resolvedExecutable --packages=<package config> <script> --parent-server ...`
  (lines 272-276). It must run from a script file with the `dart` executable.
- Success line: `<n>/<n> Oracle lifecycle checks passed on <os>.` (line 326),
  then `Fixture: <path>` (line 331). The fixture directory is kept.
- The exact command is not documented (README lines 83-86 name only the three
  paths). `dart run native/mysql/desktop/runtime_test.dart <bundle> <bridge> <launcher>`
  from the repo root is [inferred].
- `local_mysql_runtime.dart` uses `dart:*`, `path` and FFI. No display is
  needed. Whether the import chain pulls a Flutter-only library is [not verified].

**`test/mysql_desktop_database_test.dart`** [read]

- Runs under `flutter test`. `TestWidgetsFlutterBinding.ensureInitialized()` (line 9).
- The real-engine group needs `QFLI_MYSQL_TEST_BUNDLE` (line 10). Without it the
  group is skipped with "Set QFLI_MYSQL_TEST_BUNDLE to a built Oracle bundle."
- It derives `bundle/{bin|lib}/<bridge>` and `bundle/bin/<launcher>` (lines 22-35).
- One more test always runs (missing bundle, exit code 127).

**What a smoke test on the runner proves** [inferred]

- Bundle path: `build/windows/x64/runner/Release/qfli_mysql` or
  `build/linux/x64/release/bundle/qfli_mysql`.
- Both tests start the real `mysqld` through the launcher and query through the
  bridge. Neither starts the Flutter GUI executable.
- No display server is needed. GitHub runners use a non-root user, so
  `QFLI_MYSQL_TEST_USER` should not be needed.
- The runner has the VC++ runtime (Windows) and system MySQL client libraries
  (Linux). A pass does not prove that the bundle is self-contained.
- The server data directory is under the system temp directory. Unix socket
  path length on the runner is [not verified].

### 7. Installer tooling

- `qfli_sql`: none. No `.iss`, `.nsi`, `.wxs`, MSIX, AppImage, `.deb` or
  `.desktop` file exists. [read: repository search]
- `qfli_dart` CI (`../qfli_dart/.github/workflows/application-build.yml`):
  matrix `windows-2022` / `ubuntu-24.04`; archives
  `build/windows/x64/runner/Release` as `.zip` and
  `build/linux/x64/release/bundle` as `.tar.gz`, with `SHA256SUMS` and
  `provenance.json`; retention 30 days.
- `qfli_dart` installer tooling (`../qfli_dart/tool/ci/package_installer.py`,
  `../qfli_dart/tool/ci/windows_installer.iss`). Both files are untracked in
  that repository and no workflow calls them.
  - Windows: Inno Setup 6 `ISCC.exe` (`package_installer.py:101-128`);
    `PrivilegesRequired=lowest`, `ArchitecturesAllowed=x64compatible`,
    `MinVersion=10.0`, copies `{#BundleDir}\*` recursively
    (`windows_installer.iss:26-60`); verification by silent install, file-list
    comparison and silent uninstall (`package_installer.py:135-175`).
  - Linux: `.deb` with `dpkg-deb --root-owner-group -Zxz --build`, app under
    `/opt/<package>`, link in `/usr/bin`, `.desktop` entry, icon, `Depends`
    from `dpkg-shlibdeps` over the app binary and `lib/*.so`
    (`package_installer.py:178-259`); verification through `apt-get install` /
    `remove` (`:262-297`).
  - It contains no VC++ redistributable handling.
- `qfli_lua` (`../qfli_lua/.github/workflows/apps.yml:57-58`,
  `../qfli_lua/tools/ci_app_build.py`): `windows-2025` / `ubuntu-24.04`;
  uploads `tar.gz` of the runner/bundle directory. No installer.
- `qflistudio`: no `.github/workflows` directory and no installer script.
- Runner images list InnoSetup 6.7.1 and WiX 3.14.1 on windows-2022 and
  windows-2025. NSIS 3.10 is listed on windows-2022 only. ubuntu-24.04 lists
  `dpkg-dev` and `fakeroot`. [verified]

---

## CI step sketch

This is a sketch assembled from the files above. No step was executed.
Flutter SDK setup and the `qfli_studio_core` checkout are outside this topic;
the siblings pin core `573d1b6eecf1c2b392ad753264a5a09f62f8335e`.

### Windows (PowerShell)

```powershell
$ErrorActionPreference = 'Stop'
$inputs = Join-Path $env:RUNNER_TEMP 'mysql-inputs'
New-Item -ItemType Directory -Force $inputs | Out-Null

# 1. Official Windows ZIP. stage-windows.ps1 checks the SHA-256 and writes runtime.json.
$zip = Join-Path $inputs 'mysql-8.4.6-winx64.zip'
curl.exe --fail --location --retry 3 -o $zip https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6-winx64.zip
./native/mysql/desktop/stage-windows.ps1 -Archive $zip
# Result: native/build/mysql/windows/mysql-8.4.6-winx64 (the default QFLI_ORACLE_HOME)

# 2. Source tarball for RapidJSON headers.
$src = Join-Path $inputs 'mysql-8.4.6.tar.gz'
curl.exe --fail --location --retry 3 -o $src https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6.tar.gz
$hash = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant()
if ($hash -ne 'a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7') { throw 'MySQL source hash mismatch' }
$tree = Join-Path $env:RUNNER_TEMP 'mysql-source'
New-Item -ItemType Directory -Force $tree | Out-Null
tar -xzf $src -C $tree mysql-8.4.6/extra/rapidjson
"QFLI_MYSQL_SOURCE=$tree\mysql-8.4.6" | Out-File -FilePath $env:GITHUB_ENV -Append -Encoding utf8

# 3. Build (next step, so GITHUB_ENV applies).
flutter pub get
flutter build windows --release

# 4. Inspect.
$bundle = 'build/windows/x64/runner/Release'
$required = @(
  'qfli_sql.exe', 'flutter_windows.dll', 'qfli_sqlite.dll',
  'data/app.so', 'data/icudtl.dat',
  'qfli_mysql/bin/mysqld.exe', 'qfli_mysql/bin/qfli_mysql_launcher.exe',
  'qfli_mysql/bin/qfli_mysql_bridge.dll', 'qfli_mysql/bin/libmysql.dll',
  'qfli_mysql/bin/libssl-3-x64.dll', 'qfli_mysql/bin/libcrypto-3-x64.dll',
  'qfli_mysql/share/english/errmsg.sys',
  'qfli_mysql/LICENSE', 'qfli_mysql/README', 'qfli_mysql/runtime.json'
)
foreach ($file in $required) {
  if (-not (Test-Path -LiteralPath (Join-Path $bundle $file) -PathType Leaf)) { throw "Missing $file" }
}
if (-not (Test-Path -LiteralPath (Join-Path $bundle 'qfli_mysql/lib/plugin') -PathType Container)) { throw 'Missing plugin directory' }
if (-not (Test-Path -LiteralPath (Join-Path $bundle 'data/flutter_assets') -PathType Container)) { throw 'Missing flutter_assets' }

# 5. Headless real-engine tests.
$mysql = (Resolve-Path "$bundle/qfli_mysql").Path
dart run native/mysql/desktop/runtime_test.dart $mysql "$mysql\bin\qfli_mysql_bridge.dll" "$mysql\bin\qfli_mysql_launcher.exe"
$env:QFLI_MYSQL_TEST_BUNDLE = $mysql
flutter test test/mysql_desktop_database_test.dart
```

### Linux (bash) — common part

```bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y clang cmake ninja-build pkg-config libgtk-3-dev libstdc++-12-dev

inputs="$RUNNER_TEMP/mysql-inputs"; mkdir -p "$inputs"
curl --fail --location --retry 3 -o "$inputs/mysql-8.4.6.tar.gz" \
  https://cdn.mysql.com/archives/mysql-8.4/mysql-8.4.6.tar.gz
echo "a1e523dc8be96d18a5ade106998661285ca01b6f5b46c08b2654110e40df2fb7  $inputs/mysql-8.4.6.tar.gz" | sha256sum --check
mkdir -p "$RUNNER_TEMP/mysql-source"
tar -xzf "$inputs/mysql-8.4.6.tar.gz" -C "$RUNNER_TEMP/mysql-source" mysql-8.4.6/extra/rapidjson
echo "QFLI_MYSQL_SOURCE=$RUNNER_TEMP/mysql-source/mysql-8.4.6" >> "$GITHUB_ENV"
```

### Linux — option (c), the path with existing evidence (Ubuntu MySQL 8.0.x)

```bash
sudo apt-get install -y mysql-server-core-8.0 libmysqlclient-dev
/usr/sbin/mysqld --no-defaults --version
bash native/mysql/desktop/stage-linux.sh      # -> native/build/mysql/linux (default QFLI_ORACLE_HOME)
```

### Linux — option (a), generic minimal tarball (layout not verified)

```bash
tarball=mysql-8.4.6-linux-glibc2.28-x86_64-minimal.tar.xz
curl --fail --location --retry 3 -o "$inputs/$tarball" "https://cdn.mysql.com/archives/mysql-8.4/$tarball"
echo "bd553c0fb9bc3e990a584d02be910f70  $inputs/$tarball" | md5sum --check
# echo "<sha256 to pin after a verified download>  $inputs/$tarball" | sha256sum --check
mkdir -p "$RUNNER_TEMP/oracle"
tar -xJf "$inputs/$tarball" -C "$RUNNER_TEMP/oracle"
home="$(echo "$RUNNER_TEMP"/oracle/mysql-8.4.6-linux-glibc2.28-x86_64*)"
test -x "$home/bin/mysqld" && test -f "$home/include/mysql.h" && test -f "$home/lib/pkgconfig/mysqlclient.pc"
echo "QFLI_ORACLE_HOME=$home" >> "$GITHUB_ENV"
echo "PKG_CONFIG_PATH=$home/lib/pkgconfig" >> "$GITHUB_ENV"
# The .pc prefix must resolve to $home. The mechanism is unproven.
```

### Linux — option (b), pinned Oracle packages (paths and conflicts not verified)

```bash
base=https://cdn.mysql.com/archives/mysql-8.4
for deb in mysql-common mysql-community-client-plugins libmysqlclient24 libmysqlclient-dev mysql-community-server-core; do
  curl --fail --location --retry 3 -o "$inputs/${deb}.deb" "$base/${deb}_8.4.6-1ubuntu24.04_amd64.deb"
done
# md5sum / sha256sum --check against pinned values here
sudo apt-get install -y "$inputs"/*.deb
bash native/mysql/desktop/stage-linux.sh      # may need QFLI_MYSQL_SYSTEM_SHARE / QFLI_MYSQL_SYSTEM_PLUGIN
```

### Linux — build, inspect, test

```bash
flutter pub get
flutter build linux --release

bundle=build/linux/x64/release/bundle
for file in qfli_sql lib/libflutter_linux_gtk.so lib/libapp.so lib/libqfli_sqlite.so data/icudtl.dat \
    qfli_mysql/bin/mysqld qfli_mysql/bin/qfli_mysql_launcher qfli_mysql/lib/libqfli_mysql_bridge.so \
    qfli_mysql/share/english/errmsg.sys qfli_mysql/LICENSE; do
  test -f "$bundle/$file" || { echo "Missing $file" >&2; exit 1; }
done
test -d "$bundle/qfli_mysql/lib/plugin" && test -d "$bundle/data/flutter_assets"
file "$bundle/qfli_sql" "$bundle/qfli_mysql/bin/mysqld" | grep -c 'x86-64'
ldd "$bundle/qfli_mysql/lib/libqfli_mysql_bridge.so"       # shows where libmysqlclient resolves
"$bundle/qfli_mysql/bin/mysqld" --no-defaults --version

mysql="$PWD/$bundle/qfli_mysql"
dart run native/mysql/desktop/runtime_test.dart "$mysql" "$mysql/lib/libqfli_mysql_bridge.so" "$mysql/bin/qfli_mysql_launcher"
QFLI_MYSQL_TEST_BUNDLE="$mysql" flutter test test/mysql_desktop_database_test.dart
```

---

## Unknowns / must be proven by a real run

1. **Windows install destination.** `windows/CMakeLists.txt:65-70` sets
   `CMAKE_INSTALL_PREFIX` to the generator expression `$<TARGET_FILE_DIR:qfli_sql>`.
   The app's own rules pass that expression as an absolute `DESTINATION`
   (`:75-108`). The plugin uses relative destinations `qfli_mysql/...`
   (`native/mysql/desktop/CMakeLists.txt:53-74`). A relative destination is
   joined to `CMAKE_INSTALL_PREFIX` when the install script runs. Whether that
   resolves to `build/windows/x64/runner/Release/qfli_mysql` or to an invalid
   path under the Visual Studio generator is unproven. The earlier manifests
   come from `cmake --install --prefix`, which does not exercise this. [inferred risk]
2. **MSVC compilation.** `qfli_mysql_client.cpp`, `qfli_mysql_ffi.cpp`,
   `launcher.cpp`, `sqlite3.c` and `qfli_sql_bridge.c` have never been compiled
   with MSVC in this repo (`README.md:90-91`).
3. **Linux install ordering.** `linux/CMakeLists.txt:87-89` removes `bundle/`
   at install time. The plugin subdirectory is added earlier (`:75`). With
   `cmake_minimum_required(VERSION 3.13)` (`:2`) policy CMP0082 is expected to
   be OLD, so subdirectory install rules run after the top-level rules. This is
   [inferred]. The nested `cmake_minimum_required(VERSION 3.20)` in
   `native/mysql/desktop/CMakeLists.txt:1` may change it.
4. **Linux clang build** of the bridge and launcher with `-Wall -Wextra -Werror`
   (earlier evidence used g++).
5. **`libmysqlclient.so.NN` in the Linux bundle.** Absent from the earlier
   manifest. A test on the runner cannot show the gap because the system
   library is installed there.
6. **Oracle `.deb` layout**: share directory, plugin directory, `mysqlclient.pc`
   location, copyright paths, conflicts with the preinstalled Ubuntu MySQL
   8.0.46. Not verified (the packages were not downloaded).
7. **Generic tarball layout**: presence of `include/`, `lib/pkgconfig/mysqlclient.pc`,
   `lib/private/` in the minimal tarball; `.pc` prefix; whether `mysqld` finds
   its bundled libraries after CMake copies the tree. Not verified.
8. **SHA-256 pins for Linux inputs.** None exists. Oracle publishes MD5 and
   `.asc` only. The two repo-pinned SHA-256 values (ZIP, source tarball) were
   not recomputed in this session.
9. **VC++ runtime on target hosts.** Not bundled. The runner cannot show the
   behaviour on a clean host.
10. **`libmysqlclient-dev` on the ubuntu-24.04 image.** Not listed in the image
    README. Its presence is not verified.
11. **`runtime_test.dart` invocation.** `dart run <script> <args>` is inferred.
    The self re-spawn (`runtime_test.dart:272-276`) needs `Isolate.packageConfig`
    and `Platform.script` to be file paths.
12. **Unix socket path length and temp directory** on the runner for the test
    fixtures.
13. **Bundle size.** The Windows `qfli_mysql` tree copies the whole Oracle
    `bin`, `lib`, `share`, `docs` (237 files in the earlier manifest). The
    resulting artifact size is not measured.
14. **Flutter SDK and core compatibility.** Local Flutter is `3.27.5-ohos-1.0.1`
    (an OHOS fork). `qfli_dart` uses stock Flutter 3.41.9 plus
    `tool/ci/prepare_core.py` with a core patch. `qfli_lua` uses the Flutter-OH
    fork for every platform. `qfli_sql` has no core patch script. This belongs
    to the Flutter SDK research topic and affects both desktop builds.

## External References

- `https://cdn.mysql.com/archives/mysql-8.4/` — Oracle archive for 8.4.6 files (ZIP, source, generic tarballs, Ubuntu 24.04 packages); MD5 via `<file>.md5`, signature via `<file>.asc`.
- `https://repo.mysql.com/apt/ubuntu/dists/noble/mysql-8.4-lts/binary-amd64/Packages` — live APT index; lists 8.4.13 only (last modified 2026-10-15).
- `https://repo.mysql.com/RPM-GPG-KEY-mysql-2023`, `https://repo.mysql.com/RPM-GPG-KEY-mysql-2025` — Oracle signing keys.
- `https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2404-Readme.md` — image 20261111.370.1.
- `https://raw.githubusercontent.com/actions/runner-images/main/images/windows/Windows2022-Readme.md` — image 20261112.366.7.
- `https://raw.githubusercontent.com/actions/runner-images/main/images/windows/Windows2025-Readme.md` — image 20261111.331.1.

## Related Specs

- `.trellis/spec/backend/mysql-desktop-runtime.md` — desktop runtime contract, packaging and verification status.
- `.trellis/spec/backend/native-ci.md` — native CI contract named in PRD R12.
- `native/CI.md` — existing workflow documentation; states that the workflow does not compile Windows or Linux distributions.

## Caveats / Not Found

- No Flutter desktop build output exists locally in this repo or in a sibling
  (`build/windows`, `build/linux` absent). Every bundle layout statement for
  `qfli_mysql` comes from standalone `cmake --install` manifests.
- The staging trees referenced by the earlier CMake caches
  (`D:/MyNewProjects/qfli_web/build/native/platform-audit/mysql-desktop/...`)
  no longer exist. The Oracle ZIP content could not be inspected directly.
- No archive content was inspected in this session. All tarball and `.deb`
  layout statements are expectations.
- Sibling workflow files were read. Their run results were not checked.
