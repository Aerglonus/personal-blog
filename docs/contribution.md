# Contributing

Start a branch from current `main`. Agents default to `codex/<topic>`.
Keep changes focused and include translations when available.

## Local safeguards

Inspect [.githooks](../.githooks/) before enabling them. Run
`git config --local core.hooksPath .githooks` in a clone without custom
hooks. On Unix, ensure both files are executable with
`chmod +x .githooks/pre-commit .githooks/pre-push`. If you already use
hooks, integrate these checks into your existing setup.

The commit hook checks staged paths and credential patterns and warns on
post URL changes. The push hook blocks direct updates to `main`, remote
deletions and non-fast-forward branch updates. Fetch first if the old
commit is missing locally. GitHub enforces protected branch rules separately.

## Review

Run `git diff --check` and [build and validate](build.md) for site changes.
For documentation-only edits, verify links and commands. Before pushing,
review the diff for private material. See [deployment](deployment.md)
for preview behavior.

Use the [PR template](../PULL_REQUEST_TEMPLATE.md). Include relevant
checks and preview results. Protected `main` requires one approval for
non-admins. Both Hugo validation from GitHub Actions and Cloudflare Pages
from app 85455 must pass. Administrators retain the existing bypass. Prefer a reviewed
PR when another reviewer is available.
