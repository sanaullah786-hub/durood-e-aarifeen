# Integration notes — Reading module

Existing app: Capacitor Android shell around `www/`. Nothing was rebuilt.

| File | Role |
|---|---|
| `tools/build_content.py` | single source of truth: manuscript lines, flags, Sindhi translations. Generates `www/content.js` and `docs/VERIFICATION_REPORT.md` |
| `www/content.js` | offline content: 21 passages, Arabic words with flags, Sindhi translation |
| `www/index.html` | book view (page-turn). One passage per page: **Arabic on top, its Sindhi translation directly below**; cover shows the logo |
| `www/reader.html` | scrolling reading view: Arabic / Sindhi / both (default both), font size, day-night, bookmarks, continue reading; logo at the top |
| `tools/logo/` | logo source (`logo.html`) + renderer (`make_logo.js`) |
| `assets/logo/` | transparent PNG logo (lockup and badge) and 1024 app icon |
| `resources/android/` | launcher icons (legacy, round, adaptive foreground) for all densities; CI copies them into the Android project |
| `.github/workflows/build.yml` | bundles fonts, renders the logo with real fonts, commits it back, applies launcher icons, builds the APK |

Edit text/translation only in `tools/build_content.py`, run `python3 tools/build_content.py`, commit.
Storage: `localStorage` keys `durood_reader_v1`, `durood_book_v6`. No network access at runtime.

## Typography
Arabic: Amiri (Naskh). Sindhi: Noto Nastaliq Urdu with Noto Naskh Arabic fallback — Sindhi-only letters must be checked on a device. Logo calligraphy: Aref Ruqaa; subtitle: Cinzel.
