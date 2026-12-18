# Releasing the TypeScript SDK

This package publishes to npm as `agent-control`.

## Release policy

- TypeScript SDK releases are independent from server/monorepo version tags.
- Releases are commit-driven via `semantic-release`.
- Expected release-triggering commit scopes use `sdk-ts`:
  - `feat(sdk-ts): ...` -> minor bump
  - `fix(sdk-ts): ...`, `perf(sdk-ts): ...`, `refactor(sdk-ts): ...`, `chore(sdk-ts): ...` -> patch bump
  - `BREAKING CHANGE` or `!` -> major bump

## One-time setup

1. Ensure npm ownership for `agent-control` is configured.
2. Protect the GitHub `release` environment with required reviewers and allow deployments only from `main`.
3. Configure [npm Trusted Publishing](https://docs.npmjs.com/trusted-publishers/) for `agentcontrol/agent-control`, workflow `release-sdk-ts.yml`, and environment `release`. Enable direct publishing.

## Pre-release checks

Run from repo root:

```bash
make sdk-ts-release-check
```

This validates:
- OpenAPI spec can be generated from server code
- Generated client is current
- Lint, typecheck, test, and build all pass

## Local semantic-release preview

Run from `sdks/typescript`:

```bash
pnpm run release:dry-run
```

This previews the next semantic version and release notes without publishing. The npm plugin still verifies authentication, so use the GitHub Actions preview to exercise Trusted Publishing.

## GitHub Actions release flow

Workflow: `.github/workflows/release-sdk-ts.yml`

Dispatch from `main`. Both modes require approval in the `release` environment.

- Set `dry_run=true` to run semantic-release with the locked npm plugin and the same npm CLI as the publish job. The preview runs the plugin's verification hook and skips package preparation and publishing.
- Set `dry_run=false` to update `package.json` and `CHANGELOG.md`, create the Git tag and release, and publish to npm.

## Post-publish verification

1. Confirm npm version/dist-tag:
   - `npm view agent-control version dist-tags --json`
2. Install from npm in a clean temp project:
   - `npm i agent-control`
3. Confirm import works:
   - `import { AgentControlClient } from "agent-control";`
4. Verify GitHub release/tag and changelog update.
