# Synthetic contract validation

This repository can host a manual GitHub Actions runner for generic, synthetic contract checks belonging to a separately maintained source project. The workflow is deliberately manual-only and runs on this public repository's standard GitHub-hosted `ubuntu-latest` runners.

## Configuration

Before dispatching `.github/workflows/synthetic-contract-validation.yml`, configure these repository Actions secrets:

- `VALIDATION_SOURCE_REPOSITORY`: the source repository in `owner/name` form.
- `VALIDATION_SOURCE_READ_TOKEN`: a fine-grained token with **Contents: read-only** access to that source repository and no other permissions.

The workflow does not print either secret. Do not place tokens in workflow inputs, command-line arguments, or logs.

## Dispatch contract

Dispatch the workflow with the full, lowercase 40-character commit SHA to validate. It checks out a depth-1 snapshot and uses sparse checkout for only the explicitly allowlisted scheduler modules, three synthetic unit-test files, and one synthetic JSON fixture. It does not check out documentation, image assets, ledgers, source photographs, or repository history.

The runner executes the standard-library test suite on Python 3.10, 3.11, 3.12, and 3.13, then runs the deterministic synthetic dry-run command. It does not upload source files or test artifacts, use Actions cache, access real image inputs, or perform rendering.

## Security and evidence boundaries

- Manual dispatch only; no pull-request or push trigger can expose the read token to untrusted workflow changes.
- The source SHA is validated as a full commit identifier before checkout.
- Checkout credentials are not persisted in the workspace.
- The source snapshot exists only on the ephemeral hosted runner for the duration of the job.
- Passing this workflow establishes only the allowlisted synthetic software contract at the selected source SHA. It does not qualify real images, geometry, renderer integrations, or production recovery.
- This workflow does not change the separate source repository's CI configuration or merge status.
