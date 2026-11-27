# Cloud contract review

Recorded 2026-11-27 for the post-publication asset-parser repair.
Reviewer: p4. **Frozen review; p2 source hashes match the delivered freeze.**

## Scope

This is a bounded static review of p2's final repair in:

- `tool/ci/app_build.py`
- `tool/ci/test_app_build.py`
- `.trellis/tasks/11-26-github-canonical-sync/research/cloud-contract-fix.md`

The review also covers p1's matching delta in:

- `.trellis/spec/backend/cloud-execution.md`

No workflow, resolver, native metadata, or platform packaging review was repeated.
No local test, import, build, dependency restore, download, or product analysis ran.

## Findings

### Asset-parser error boundary — PASS

`declared_flutter_assets()` now catches only the `ValueError` raised by
`relative_path(value)` and raises `RuntimeError("Unsupported Flutter asset path")`
with the original exception as its cause. The parser therefore exposes one
`RuntimeError` contract for malformed and unsafe asset declarations.

`relative_path(name)` is unchanged. Its direct callers still receive
`ValueError` for traversal, absolute, drive-qualified, and backslash paths.
The repair changes the exception type only at the asset-parser boundary. It does
not bypass or weaken path validation.

### Regression coverage — PASS

The existing direct path-validator fixture still requires `ValueError` for
unsafe archive/checksum paths. The asset fixture continues to require
`RuntimeError` for the unsupported mapping form and now also requires
`RuntimeError` for `../outside/` traversal. The existing nonrecursive asset,
resolution-variant, missing-file, duplicate-file, and source-byte checks remain
in place.

### Spec alignment — PASS

The new `cloud-execution.md` contract accurately records the boundary:
asset declarations use `RuntimeError`, while the shared `relative_path()`
validator retains `ValueError`. It explicitly requires mapping and traversal
rejection and warns against weakening path safety to satisfy the fixture.

## Verdict

**PASS — frozen bounded static review.** P2's delivered SHA-256 values match the reviewed source:

- `tool/ci/app_build.py`: `0bd8a55aa8ca43f7111689151b7ca728c82707e34079875d3b8d926a2beab069`
- `tool/ci/test_app_build.py`: `4dbc4385b804c73d40de0a5b18b204eae84a9672464eabd032badf5f5026d1ff`
- `research/cloud-contract-fix.md`: `fee7caabc88b6a0c8c76ef407399fc50b2e5a63d5897ddf00fe6d1c331686cf2`

No concrete defect or unsafe-path regression was found. This verdict does not claim that the hosted retry passed, and it does not establish product, packaging, or six-platform acceptance. Hosted execution remains the required evidence for the repaired fixture.
