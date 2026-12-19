# Content

- Start with `hugo new content post/my-topic/index.md` and the defaults in
  `archetypes/default.md`. Keep unpublished versions as drafts.
- Pair `index.md` and `index.ko.md` in the same bundle when possible.
  Translation parity is encouraged, never a publication gate.
- Preserve published paths and aliases. Check title-derived slugs before
  editing titles. Utterances uses the pathname for each thread.
- Check `layouts/partials/cover.html`. `static/art/<bundle-name>.webp`
  overrides the bundle image. Verify both languages after changing it.
- Check `data/ko_labels.yaml` for Korean taxonomy changes.
