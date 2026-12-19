---
name: lonus-release
description: Review a Lonus release or Cloudflare Pages preview for bilingual routing, feeds, search and deployment readiness.
---

Read `docs/build.md` and `docs/deployment.md`. Build into a fresh ignored
destination and run the documented checker on that same directory.
Exercise the browser search cases and compare affected aliases with
their previous paths. Check both RSS feeds and localized sitemap entries.

If a preview is available, confirm its commit and Cloudflare app before
using the URL. Check deployment routes and third-party script behavior.
Report local and hosted results separately, including checks you could
not run. Stop before any push, merge, rollback or deployment change
unless explicitly authorized.
