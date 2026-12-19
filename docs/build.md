# Build and validate

Use Hugo 0.172.3 from the repository root. Check with `hugo version`.
Run `hugo server -D` for draft previews. Stop the server before checking a
production build so it cannot overwrite the same output.

`hugo --gc --minify` builds `public/`. Hugo processes `assets/blog.css` and
`assets/blog.js` through [the base template](../layouts/baseof.html).
Files in `static/` are copied as supplied. Fix source files and rebuild.

Run `python scripts/check_site.py public` with Python 3.9+ for the same
output checks as [CI](../.github/workflows/site.yml). Python is only needed
for validation. For a clean check without stale files, choose an unused
destination such as `public/review`.

```sh
hugo --gc --minify --destination public/review
python scripts/check_site.py public/review
```

Check search in a browser too. Try a title, a word found only in the body,
a tag and a query with no matches in each language.

[Site configuration](../hugo.yaml) selects English and Korean. The old
Chinese sample files do not define a supported locale. The bundled themes
and [Stack archive](legacy/) are historical references. Their module files
and example scripts are outside the active build.
