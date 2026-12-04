# PR merge source authentication review

The frozen resolver, native artifact consumer, their two test files and the
cloud execution spec pass static review. No blocking source finding remains.
The review covers the working-tree patch on
`ad1e22a5586ffee7ecbb8bd4f77243b3af90e457`. The main agent owns publication
and the required hosted checks for the resulting commit.

## Failure evidence

Application run `46806148058` failed in resolver job `143236558742` before
application packages built. The log recorded the built source as
`35304cfc521c65cc0e2f7b0ff4291a283ee1fd03` and reported the old combined
event head and merge revision check failed. The run API records PR 1, base
`1a11dea88914fb48ea173d407a719b20e3865c9c` and head
`4ecf63b408c1676996636957a558f1ebed02af5c`. The repository Git commit API
returns that exact built SHA with those two parents in that order. The raw
event field `pull_request.merge_commit_sha` is unknown for the failed run.
Independent native run `46806148044` succeeded in all six jobs at the same PR
head. Cloud validation run `46806148043` also succeeded at that head. Both
runs preceded this repair.

## Source and test findings

- Both implementations require lowercase 40-hex base and head SHAs from the
  event and bind its head to the workflow run API. They require positive
  integer PR numbers in both event locations and the exact matching
  `refs/pull/<number>/merge` runner ref. Boolean and string numbers fail.
- Each queries `repos/{repository}/git/commits/{GITHUB_SHA}` using the
  validated repository and full source SHA. The returned SHA, exactly two
  parents in `[event base, event head]` order and the actual checkout HEAD all
  have to match. Malformed metadata and failed API reads stop processing.
  Advisory merge metadata can be missing, null or stale without weakening
  those independent checks.
- The consumer verifies the locked record, run and producer metadata, and
  authenticates the source before downloading the archive. The producer
  attempt, artifact creation interval, digest and inner manifest checks
  continue to bind the selected native input. Push and manual dispatch keep
  their own source checks and make no PR commit API request.
- The hosted resolver fixtures check the exact run and commit API endpoints.
  Both test files cover advisory metadata, invalid PR identity and ref,
  malformed or wrong parents, API failure and checkout mismatch. The
  `fetch_native` fixture traverses the normal consumer path and asserts four
  API calls in order: artifact, run, job and immutable source commit. It also
  requires both archive checksum checks and the final receipt.
- The cloud execution spec documents the same PR source contract, failure
  behavior and hosted regression requirements. `app-build.yml` already grants
  `contents: read` and `actions: read` to the resolver and mobile package jobs.

## Verification

The reviewer inspected source, tests, Git metadata and hosted failure logs.
No local lint, type checks, tests, builds or artifact downloads ran. The new
fixtures and the real producer-to-package handoff require GitHub Actions
results on the published repair. Only this review record was written.
