# website

Static site built with Vite from the validated results.

- build/project_data.py: projects claims.json and the per-seed results into dist/data.json.
- build/check_projection.py: checks the projection against the results.
- tools/check_export.py: checks a seed comparison exported from the site against data.json.

```
npm ci
npm run build
npm run check
npm run preview
```

Set SITE_BASE to the serving path before building (default ./).
