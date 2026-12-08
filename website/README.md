# website

Static results page built with Vite and TypeScript. `npm ci`, `npm run build` (projects data.json from validated results, then builds `dist/`), `npm run check` (projection check), `npm run preview` (127.0.0.1). `SITE_BASE` sets the base path, default `./`. `tools/check_export.py <export.json>` checks a seed export from the bench against data.json. Design notes are in UI-SPEC.md.
