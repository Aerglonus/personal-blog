# Write and translate posts

1. Run `hugo new content post/my-topic/index.md` from the root, replacing
   `my-topic` with the bundle name. Fill in [the front matter](../archetypes/default.md).
2. Put images beside the Markdown. Set `image` to a bundle filename or
   leave it empty. `static/art/my-topic.webp` overrides it for both languages.
3. Add `index.ko.md` alongside `index.md` when a translation is available.
   Translate the title, description and body. A missing translation does
   not block publication.
4. Run `hugo server -D`. Check the cover, links, language switcher and formatting.
   Set `draft = false` only for versions ready to publish, then [build](build.md).

Posts use `/p/:slug/` and Korean posts use `/ko/p/:slug/`. Pages under
`content/page/` use `/:slug/` with the same language prefix convention.
Before changing a published title, preserve the existing slug explicitly.
An alias can redirect readers, but Utterances keys comments by pathname.
Keep old aliases and check the redirect destination.

The [post-link shortcode](../layouts/shortcodes/post-link.html) resolves
the current language first, falls back to English and renders plain text
if neither page exists. Check that the result is clickable.
