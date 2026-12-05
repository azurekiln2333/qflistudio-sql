# iOS CocoaPods integration review

## Evidence identity

- Hosted run: `47039285859`
- Job: `144032894437` (`App / ios / arm64`), conclusion: `failure`
- Job source: `7758c9744f95f1909ac489cb3be7b6d1a3a8691e`
- Flutter framework revision reported by the job: `62357a93d653bf844f730bb1f4b7cc9e2139d14e`
- CocoaPods: `1.17.0`
- Reviewed `ios/Runner.xcodeproj/project.pbxproj` SHA-1 Git blob: `2ac40d7fbdbd0ec4c03e6df5f2cd2133f3992996`
- Reviewed `ios/Podfile.lock` SHA-1 Git blob: `090fd05c7e06ab9634ef18810445415bc0889606`
- `Podfile.lock` SHA-256: `8ee765f6d5d959d2a628c7cea1c48d64a58470c59a32a48d72150f8de8685075`
- Lock `PODFILE CHECKSUM`: `3c63482e143d1b91d2d2560aee9fb04ecc74ac7e`; matches the reviewed iOS Podfile checksum.

## Static review

The project diff adds CocoaPods framework references and framework phases, manifest-lock checks for Runner and RunnerTests, framework embedding, and Pods xcconfig references for all test configurations. Existing Flutter `xcode_backend.sh` build/embed phases remain. App and test bundle identifiers remain `com.azurekiln.qfli.sqlab` and `.RunnerTests`; iOS deployment targets remain `13.0`. The lock records local plugin paths, pod checksums, and no machine-specific paths or credentials.

Static source review found no concrete blocker in these two files. This is not hosted acceptance evidence.

## Hosted result and remaining proof

The hosted log reports `Built build/ios/archive/Runner.xcarchive (191.2MB)`. The subsequent protected-source guard failed with `Build unexpectedly changed protected source: ios/Runner.xcodeproj/project.pbxproj`. The logged generated project diff includes CocoaPods-generated PBX references, build phases, and test-target configuration changes matching the reviewed project blob. The job therefore concluded `failure`; its archive message does not establish a successful validated package.

Obtain a new hosted run after the project integration is made reproducible and the protected-source guard no longer rejects the build. Record its immutable source revision, run/job conclusions, and package inspection evidence before making any acceptance claim. No local build, test, analyzer, dependency operation, or artifact download was performed for this review.
