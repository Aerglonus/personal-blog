# AGENTS.md

## Repository-wide rules

- Read `README.md` and `hugo.yaml` before changing site behavior. Lonus is
  a static English/Korean Hugo 0.172.3 site with no application login,
  database, migrations, Node install or Go module setup.
- Work in root `content/`, `layouts/`, `assets/`, `data/` and `static/`.
  Leave `themes/`, `docs/legacy/` and Chinese samples alone unless requested.
- Never hand-edit `public/`, `resources/_gen/` or `.hugo_build.lock`.
  Keep credentials and local deployment state out of Git. See `.gitignore`.
- Keep changes scoped. Default to `codex/<topic>` for new agent branches.
  Follow `docs/contribution.md` and `PULL_REQUEST_TEMPLATE.md`.
- Obtain authorization before pushing (including previews), publishing,
  merging or changing production settings. Only change analytics, ads
  or comments when explicitly requested.

## Commands and validation

Run from the repository root. Check `hugo version` against `docs/build.md`.
For site changes run `hugo --gc --minify` and `python scripts/check_site.py public`.
Preview affected pages with `hugo server -D` in both languages where applicable.
For documentation-only changes check links and `git diff --check`.
Before release follow `docs/deployment.md`.

## Task-specific rules

- For posts follow `content/AGENTS.md` and `docs/usage.md`.
- For templates and assets follow `layouts/AGENTS.md`. Edit `assets/blog.css`
  and `assets/blog.js` directly. Keep search input and page content as text.
- For workflows follow `.github/AGENTS.md`. Cloudflare Pages builds branch
  previews and deploys `main` to production.

## Completion report

- **Changes** — files and resulting behavior.
- **Validation** — exact commands, results and skipped checks.
- **Risks** — compatibility, localization, security or deployment impact.
- **Outstanding** — unresolved decisions or follow-up work.
