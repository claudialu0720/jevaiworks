# Marketing webfonts

Self-hosted WOFF2 subsets of LXGW WenKai TC Regular (400)/Bold (700) and Fredoka Regular (400)/Medium (500).

Sources: https://github.com/google/fonts/tree/main/ofl/lxgwwenkaitc and https://github.com/google/fonts/tree/main/ofl/fredoka

Both families use SIL Open Font License 1.1. Full license/copyright notices are retained alongside the fonts. FontTools creates web subsets without changing glyph artwork. Fredoka is instantiated at standard width (100).

After landing or published Journal copy changes, run `python tools/build-little-elsewhere.py` and then `python tools/build-little-elsewhere-fonts.py`. The production subsets use text from generated production pages. The script requires `fonttools` and `brotli`. Downloaded source fonts and optional local tooling are cached in `.preview/`.

After building the draft preview, run `python tools/build-little-elsewhere-fonts.py --journal-preview` to cover the Chinese text in the rendered draft pages. The preview server uses these Chinese subsets from `.preview/journal-site/assets/` and serves Fredoka from the shared assets.

The bilingual landing and Journal pages share the fonts through `little-elsewhere/typography.css`.
