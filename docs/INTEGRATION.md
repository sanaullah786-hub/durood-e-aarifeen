# Integration notes — Reading module

Existing app: Capacitor Android shell around `www/` (book view = `www/index.html`). Nothing was rebuilt.

| File | Role |
|---|---|
| `tools/build_content.py` | single source of truth: manuscript lines, flags, Sindhi translations. Generates `www/content.js` and `docs/VERIFICATION_REPORT.md` |
| `www/content.js` | offline content (21 passages, Arabic words with flags, Sindhi) |
| `www/reader.html` | NEW reading module (Arabic / Sindhi / both, font size, day-night, bookmarks, continue reading) |
| `www/index.html` | existing book view; now reads its Arabic from `content.js` (so there is one text), opens the reader from the cover, no Google Fonts request |
| `.github/workflows/build.yml` | bundles Amiri + Nastaliq fonts from npm for offline use; also builds branch `manuscript-verification` |

Edit text/translation only in `tools/build_content.py`, run `python3 tools/build_content.py`, commit.

Storage: `localStorage` keys `durood_reader_v1` (mode, size, night, bookmarks, last passage) and `durood_book_v5`.
No network access at runtime; no analytics; no extra dependencies besides two font packages used only at build time.

## Typography
Arabic: Amiri (Naskh), dark green on light-green paper, double-line frame. Sindhi: Noto Nastaliq Urdu with Noto Naskh Arabic fallback. Sindhi-only letters (ڪ ڳ ڻ ٿ ڏ ...) must be checked on a device: if the Nastaliq font lacks one, Android falls back to another font for that letter.
