# Backend Development Guidelines

> Best practices for backend development in this project.

---

## Overview

This directory contains guidelines for backend development. Fill in each file with your project's specific conventions.

---

## Guidelines Index

| Guide | Description | Status |
|-------|-------------|--------|
| [Directory Structure](./directory-structure.md) | Module organization and file layout | To fill |
| [Database Guidelines](./database-guidelines.md) | ORM patterns, queries, migrations | To fill |
| [Error Handling](./error-handling.md) | Error types, handling strategies | To fill |
| [Quality Guidelines](./quality-guidelines.md) | Code standards, forbidden patterns | To fill |
| [Logging Guidelines](./logging-guidelines.md) | Structured logging, log levels | To fill |
| [Cloud Execution](./cloud-execution.md) | Hosted execution, artifact identity, publication gate and preservation | Required; platform acceptance tracked separately |
| [SQL Query Library](./sql-query-library.md) | Query persistence and filesystem failure behavior | Documented |
| [SQLite Workspace](./sql-workspace.md) | Stable grid identity and fixed-offset paging | Documented |
| [Mobile Native CI](./native-ci.md) | Hosted OHOS/Android/iOS native builds and artifact contracts | Remote builds and downloaded artifacts verified; device acceptance separate |
| [SQLite Native Runtime](./sqlite-native-runtime.md) | Multi-platform C packaging, FFI, queries and real runtime evidence | Implemented |
| [SQL Diagnostics](./sql-diagnostics.md) | Exact snapshots, isolated prepare-only validation, UTF-16 ranges and incomplete coverage | Implemented; target acceptance separate |
| [OHOS Audit Packaging](./ohos-audit-packaging.md) | Real ABI staging, separate audit bundle, SDK test signing and final archive provenance | Historical build verified; current build/device gates open |
| [Oracle MySQL Workspace](./mysql-workspace.md) | Oracle metadata, primary keys, binary values, and native client | Documented |
| [Oracle Desktop Runtime](./mysql-desktop-runtime.md) | Windows/Linux lifecycle/FFI/bundles and macOS helper build/signing contract | Windows/Linux verified; macOS execution unverified |
| [Oracle Android Runtime](./mysql-android-runtime.md) | Bionic build, installed code/data layout and private server lifecycle | Implemented; x86_64 device verified |
| [Oracle OHOS Runtime](./mysql-ohos-runtime.md) | Phone preloaded private host, private binding, fork/child contract, fence config | 12/12 device PASS (preload host); fence delta + normal-app acceptance pending |

---

## Pre-Development Checklist

- Read Cloud Execution before all CI, packaging, migration and validation work.
- Read SQLite Native Runtime for SQLite engine, FFI and packaging changes.
- Read Oracle Desktop Runtime for local MySQL client, lifecycle or desktop packaging changes.
- Read Oracle Android Runtime for Android Oracle build, installation and lifecycle changes.
- Read Oracle OHOS Runtime for HarmonyOS phone host, private binding and server start changes.

## Quality Check

- Run the native engine and existing SQL tests on GitHub-hosted runners only; see SQLite Native Runtime for
  platform verification requirements and explicit environment skips.
- For local Oracle changes, run the real lifecycle checks and typed adapter tests
  described in Oracle Desktop Runtime. Preserve OHOS C++ symbols.

## How to Fill These Guidelines

For each guideline file:

1. Document your project's **actual conventions** (not ideals)
2. Include **code examples** from your codebase
3. List **forbidden patterns** and why
4. Add **common mistakes** your team has made

The goal is to help AI assistants and new team members understand how YOUR project works.

---

**Language**: All documentation should be written in **English**.
