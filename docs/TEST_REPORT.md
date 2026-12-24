# Test report (automated, headless Chromium)

Viewports: 320x568 (small), 360x740 (phone), 768x1024 (tablet).

| Test | small | phone | tablet |
|---|---|---|---|
| Book view: every passage page shows Arabic AND Sindhi, nothing clipped (21 pages) | pass | pass | pass |
| Reader: Sindhi visible under every Arabic passage (21 passages) | pass | pass | pass |
| RTL (`dir=rtl` on page, Arabic and Sindhi blocks) | pass | pass | pass |
| JavaScript errors | 0 | 0 | 0 |
| Rendered Arabic equals the transcription (21 passages) | pass | pass | - |
| Bookmarks, continue reading, modes, day/night, offline (0 network requests) | - | pass | - |

Not tested here: real Android device, real Amiri/Nastaliq fonts (sandbox has none; screenshots use fallback fonts), low-memory devices.
