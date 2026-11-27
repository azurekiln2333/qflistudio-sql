# Cloud contract fix

## Frozen scope

Baseline `e848a5d` failed hosted run `45955013018` on `test_declared_asset_omission_or_unsupported_form_fails_closed`. The frozen delta is exactly seven code lines:

- `tool/ci/app_build.py`: `declared_flutter_assets()` translates `relative_path()` `ValueError` into the parser contract `RuntimeError`.
- `tool/ci/test_app_build.py`: adds one traversal declaration regression (`../outside/`).
- `relative_path()` is unchanged and still rejects unsafe archive/checksum paths with `ValueError`.

## Raw SHA-256

- `tool/ci/app_build.py`: `0bd8a55aa8ca43f7111689151b7ca728c82707e34079875d3b8d926a2beab069`
- `tool/ci/test_app_build.py`: `4dbc4385b804c73d40de0a5b18b204eae84a9672464eabd032badf5f5026d1ff`

## Execution limit

No local tests, imports, builds, dependency restore, downloads, or artifact generation ran. Only scoped static diff inspection and `git diff --check` ran. Hosted retry is required for validation. No commit or push was made.
