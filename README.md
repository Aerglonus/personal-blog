# Lonus

Personal blog built with Hugo 0.172.3. Templates live in layouts, CSS and JS in assets,
and local fonts and pixel artwork in static. No Node or Go dependencies are needed.

## Write a post

1. Run `hugo new content post/my-topic/index.md`.
2. Edit the Markdown and add any images next to it. Set image to a filename for
   a cover, or leave it blank. An optional static/art/my-topic.webp takes precedence.
3. Add index.ko.md in the same folder for Korean. Keep titles or slugs stable after
   publication because Utterances associates threads with paths.
4. Preview drafts with `hugo server -D`. Set draft to false when ready.

## Deploy

Cloudflare Pages project lonus-blog tracks Aerglonus/personal-blog. Push a
branch for a preview, then merge into main for production. Build from the
repository root with `hugo --gc --minify`, output public, HUGO_VERSION=0.172.3.
Check /, /ko/, /search/, /archives/, post aliases, and /sitemap.xml before release.
Use the Pages deployment history to roll back. Previous Stack settings and
retired Vercel workflows are preserved under docs/legacy.
