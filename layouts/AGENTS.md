# Templates

- Keep Hugo minification and fingerprinting in `layouts/baseof.html`.
- Preserve the production and canonical base URL checks in `baseof.html`
  and `page.html`, the `<!--adsense-->` opt-in and Utterances pathname key.
- Keep `search.html`, `search.json`, `partials/row.html` and `assets/blog.js`
  synchronized. Search matches row paths to localized JSON permalinks.
  Preserve text-based filtering and the fallback when JSON fails.
- Check both search pages for title, body, tag and empty results.
  Preserve HTML and JSON outputs in `content/page/search/`.
- Check `partials/page-title.html` and `data/ko_labels.yaml` for translated
  term labels. Validate `rss.ko.xml` after changing feed rendering.
