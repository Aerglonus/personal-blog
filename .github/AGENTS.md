# GitHub workflows

- `workflows/pages.yml` reports Cloudflare builds. Preserve commit matching,
  app ID 85455, check name, constrained preview hostname and `checks: read`.
- Keep pull request validation read-only. Avoid passing secrets to PR code.
  Keep CodeQL upload privileges scoped to its workflow.
- Keep `workflows/site.yml`, `docs/build.md` and the Pages Hugo version in
  sync. Verify the release digest before changing the pinned Linux archive.
- Coordinate check renames with branch protection. Never push to test
  workflows without authorization.
