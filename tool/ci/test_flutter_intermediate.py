"""Flutter intermediate identity regressions; GitHub-hosted execution only."""
from __future__ import annotations

import copy
import os
import unittest
from unittest.mock import patch

import package_flutter_intermediate as intermediate


@unittest.skipUnless(os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "CI-only intermediate tests")
class FlutterIntermediateIdentityTests(unittest.TestCase):
    def fixture(self):
        environment = {"GITHUB_REPOSITORY": "azurekiln2333/qflistudio-sql", "GITHUB_RUN_ID": "10", "GITHUB_RUN_ATTEMPT": "2"}
        evidence = {"built": True, "platform": "android", "sourceCommit": "a" * 40,
                    "inputLockSha256": "b" * 64, "architecture": "arm64-v8a",
                    "github": {"repository": environment["GITHUB_REPOSITORY"], "runId": "10", "runAttempt": "2"}}
        return evidence, environment

    def validate(self, evidence, environment):
        with patch.dict(os.environ, environment, clear=True):
            intermediate.validate_build_evidence(evidence, "a" * 40, "b" * 64, "arm64-v8a")

    def test_same_platform_revision_lock_and_run_identity_are_allowed(self):
        self.validate(*self.fixture())

    def test_another_repository_run_or_attempt_is_rejected(self):
        for key, value in (("repository", "other/repo"), ("runId", "11"), ("runAttempt", "1")):
            evidence, environment = self.fixture()
            evidence["github"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(RuntimeError, "GitHub run identity"):
                self.validate(evidence, environment)

    def test_missing_github_identity_is_rejected(self):
        for key in ("repository", "runId", "runAttempt"):
            evidence, environment = self.fixture()
            del evidence["github"][key]
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                self.validate(evidence, environment)

    def test_platform_revision_lock_architecture_and_built_flag_must_match(self):
        evidence, environment = self.fixture()
        for key, value in (("platform", "linux"), ("sourceCommit", "c" * 40),
                           ("inputLockSha256", "d" * 64), ("architecture", "x86_64"), ("built", False)):
            changed = copy.deepcopy(evidence)
            changed[key] = value
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                self.validate(changed, environment)


if __name__ == "__main__":
    unittest.main()
