# Cloudflare Pages

The `lonus-blog` project tracks `Aerglonus/personal-blog`. Use the repository
root, `HUGO_VERSION=0.172.3`, build command `hugo --gc --minify` and output
directory `public`. Production is [lonusu.com](https://lonusu.com/).

1. [Validate locally](build.md). A pushed feature branch creates a public
   preview. Keep unpublished material and secrets out of the branch.
2. Open the Cloudflare Pages check for that commit. The
   [reporting workflow](../.github/workflows/pages.yml) waits for the
   Cloudflare app and records the environment URL. If it times out, inspect
   the matching commit in Pages before retrying.
3. Check `/`, `/ko/`, `/search/`, `/archives/`, Korean equivalents,
   post aliases, `/index.xml`, `/ko/index.xml` and `/sitemap.xml`.
   Inspect preview HTML for third-party scripts. Hugo evaluates the build
   environment and configured base URL independently of the browser hostname.
4. Merging to `main` publishes production. Verify the same paths on the live site.

For rollback, select the last known good production deployment in Cloudflare
Pages deployment history and roll back to it. Verify the public site, then
correct the source before the next production push.
