# Native Startup

## 1. Scope / Trigger

Read before changing `lib/main.dart`, `lib/sql_app.dart`, or the OHOS
`EntryAbility`/`Index` startup flow. The reference implementation is the sibling
`qfli_java` (JVMX) app. Its files and shared core are read-only for SQL changes.

## 2. Signatures

- Channel: `qflistudio/platform`.
- Method: `startupProgress`, arguments: `{ "progress": double }`; success: null.
- Event: `EVENT_STARTUP_PROGRESS(number)` on the ability context's event hub.
- View: `FlutterPage({ viewId, splashScreenView: this.startupSplash })`.
- Bootstrap: `AppBootstrap.run(..., onProgress: ValueChanged<double>?)`.

## 3. Contracts

The system launch window's icon/background alone do not provide a native
bootstrap screen. `Index.ets` supplies an ArkUI `StartupSplash`: the SQL app icon
and linear progress bar with light/dark `start_window_background` resources.
Subscribe in `aboutToAppear`; unsubscribe the same handler in `aboutToDisappear`.
The ability validates/clamps progress to `[0, 1]`; the view displays `progress * 100`.

On OHOS, defer engine frame submission before `runApp`. After the first framework
build, wait 160 ms for the native listener and report 0.05. Map store-loading
progress to `0.05 + progress * 0.95`; SQL has no JVM preparation phase. Match JVMX's
minimum 1100 ms display and 320 ms after bootstrap. Once `ready.value` is true,
await `binding.endOfFrame`, then release the deferral in `finally`. `FlutterPage`
removes the native splash when it receives the actual first Flutter frame, which
must contain the laid-out SQL home. The exit uses a 280 ms opacity transition.

The Flutter `SplashScreen` remains the fallback for other platforms. Android and
desktop must not defer their loading frame or send native startup progress.

## 4. Validation & Error Matrix

| Condition | Required behavior |
| --- | --- |
| Finite progress outside `[0, 1]` | Clamp before emitting |
| Missing, nonnumeric, NaN or infinite progress | `INVALID_PROGRESS`; no event |
| Missing native handler | Ignore `MissingPluginException`; finish bootstrap |
| Progress handler throws `PlatformException` | Log its code; finish bootstrap |
| Bootstrap unexpectedly throws | Release frame deferral in `finally` |
| Initialization reaches 100% before home layout | Retain native splash until actual first frame |

## 5. Good / Base / Bad Cases

- Good: ArkUI remains visible while local stores load, then fades over SQL home.
- Base: Android immediately renders its Flutter loading screen.
- Bad: only changing `startWindowIcon` while Flutter's loading page is still the
  first submitted frame; this does not implement a native bootstrap screen.

## 6. Tests Required

`test/startup_test.dart` uses temporary path-provider storage. Assert OHOS defers
frame submission through home layout, progress is monotonic and reaches 1, and
missing/failing handlers do not block startup. Assert Android submits its loading
frame immediately and never calls the startup channel.

Run `flutter analyze --no-pub lib test integration_test`, `flutter test --no-pub`
and an OHOS arm64 build to validate ArkTS/resources. Cold-start visual acceptance
requires a device; successful packaging/widget tests do not establish it.
The shared-core revision used for initial verification was `183865f`.

## 7. Wrong vs Correct

Wrong: dismiss the native splash when progress reaches 1 or after `runApp`.

Correct: keep Flutter frame submission deferred through the home layout and let
`FlutterPage`'s first-frame callback own native splash removal.
