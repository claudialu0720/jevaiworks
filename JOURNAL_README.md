# The Little Elsewhere Journal · 别境手记

The Journal explores attention, the art of slowing down, and gentler ways to find focus. Write with curiosity and care for the reader. Ground research claims in verifiable sources and give readers one small thing they can try.

## Routes

| Page | English | Simplified Chinese |
| --- | --- | --- |
| Journal | `/little-elsewhere/en/journal/` | `/little-elsewhere/journal/` |
| Category | `/little-elsewhere/en/journal/<category>/` | `/little-elsewhere/journal/<category>/` |
| Article | `/little-elsewhere/en/journal/<slug>/` | `/little-elsewhere/journal/<slug>/` |
| Later listing pages | `/little-elsewhere/en/journal/[<category>/]page/<n>/` | `/little-elsewhere/journal/[<category>/]page/<n>/` |

The categories are `attention-adhd`, `focus-habits`, `sound-space`, `app-guides`, and `studio-notes`. All stories uses the Journal index. Listings paginate after nine grid entries and use normal HTML links. Each published article has its own URL. Its language switch goes to the published translation when available and to the other Journal index otherwise.

The published Journal contains “Why We Turned Focus Into Fishing” in English and Chinese.

| Article slug | English source | Chinese source |
| --- | --- | --- |
| `why-we-turned-focus-into-fishing` | [Published source](.github/journal-content/why-we-turned-focus-into-fishing.md) | [Published translation](.github/journal-content/why-we-turned-focus-into-fishing.zh-CN.md) |

## Source and build

Write new unpublished manuscripts under the Git-ignored `.journal-drafts/` directory. Keep approved source in [`.github/journal-content/`](.github/journal-content/). Each file starts with a JSON frontmatter object between two lines containing `---`, followed by Markdown. The Python standard-library build validates the source and renders static HTML with shared templates. GitHub Pages serves the generated HTML through the existing branch-root setup. Keep the checked-in production HTML and sitemap in sync with the approved article sources.

Run the production build and link checker from the repository root.

```powershell
python tools/build-little-elsewhere.py
node tools/check.mjs
```

For the existing HTTP and legal regression checks, run `node tools/preview.mjs` in one terminal and `python tools/check-little-elsewhere.py` in another.

## Create or edit an article

1. Copy an existing source file and update `title`, `subtitle`, `slug`, `translationKey`, `language` (`en` or `zh-CN`), `category`, `excerpt`, `seoTitle`, `metaDescription`, cover fields, and `author`. Use a stable lowercase, hyphenated slug. For a studio byline, reuse the existing Journal name. `authorType` can explicitly identify a real `Person` or `Organization`.
2. Edit the Markdown body. The title comes from the frontmatter. Start body headings at `##`, with `###` for subsections. The renderer supports paragraphs, emphasis, links, flat lists, blockquotes, tables, and standalone images. Use `![Alt text](/assets/path.webp "Optional caption")` for an inline image and descriptive links for inline citations. The template generates the table of contents for longer stories with multiple headings and estimates reading time for each language.
3. Add the practical action under `smallThing` as Markdown text. Set `productCta` to `true` where the product is relevant. This adds a short explanation of Little Elsewhere, an App Store badge and a link to the product site. To add a second badge in the body, put `[!APPSTORE]` on its own line at the desired location. Both badges use the article's `appStoreUrl` when set. Replace the listing URL with the full campaign URL from App Store Connect to measure Journal referrals there. Supply research citations under `references` as objects with `title` and `url`. Set `relatedArticles` to an ordered list of other stories' `translationKey` values. The template also uses category and tag overlap and displays eligible stories in the current language. [App Store Connect campaign links](https://developer.apple.com/help/app-store-connect-analytics/acquisition/campaign-links/)
4. Keep `draft: true` through editorial review. Use `reviewer` only after the named reviewer has reviewed the story. For health-related topics, verify material claims, describe evidence limitations, and retain any relevant educational disclaimer. Update `updatedAt` after a substantive post-publication revision.

To feature a quotation within an article, start a Markdown blockquote with `> [!PULLQUOTE]` and add the quotation on the following `>` lines. Use it in place of the quotation in the reading flow.

For numbered citations, set `numberedReferences` to `true` and end the Markdown body with a heading, a blank line, and one consecutively numbered list of references. Paragraphs ending in `[1]` or `[1, 3]` will link to those entries. This format keeps journal titles, emphasis and research links in the manuscript. Leave the separate `references` array empty for this format. Set `showCardDate` to `true` to include the publication date beside reading time on listing cards.

### Sound & Space blocks

Place each of these markers on its own line between blank lines in either language. The build in `tools/journal_sound.py` supplies localized text, the idealized logarithmic SVG and the product destination. Only pages with a player request the player script.

- `[!NOISE_SPECTRUM]` shows the three idealized power spectral densities normalized at 125 Hz.
- `[!NOISE_PLAYER]` lets readers compare locally hosted samples with one shared volume control. Waveform thumbnails use the first 480 samples of each file. No audio is fetched until a reader selects a track.
- `[!READING_BREAK]` pairs the existing lakeside illustration with the localized product page. Leave `productCta` off for this placement.

For a short answer, put `> [!ANSWER]` above a quoted paragraph. Numbered citations at the end of the paragraph follow the same rules as in the body. In Chinese, `keepTogether` can list short expressions that should stay on one line. When supplied, the article title can break into two groups at its first Chinese comma.

The three WAVs under `assets/little-elsewhere/journal/noise/` come from separate nonmusical Sound generations. They were mixed to mono, equalized for the intended spectra, looped with a half-second equal-power overlap and matched to −25 LUFS. Each is 10 seconds of 32 kHz 16-bit PCM. A fit of mean power density in sixth-octave bands from 125 Hz through roughly 11 kHz measured +0.002, −3.014 and −6.036 dB per octave for white, pink and brown respectively. True peaks were −14.0, −12.3 and −10.0 dBTP. Check both the file spectra and the browser output when replacing samples.

## Translate an article

Create a separate unpublished file in `.journal-drafts/` using the same `translationKey` and the other `language`. Set the translated title, subtitle, excerpt, metadata, image text, body, and callout. Each locale can have its own slug, publication date, feature status, and review schedule. Launch the local preview to test both language-switch destinations.

## Replace a cover or choose featured stories

Choose UI-free artwork for editorial covers and illustrations. Use product screenshots in the article where the interface helps explain a feature, with a caption and alt text describing what the reader can see.

Save approved artwork locally under `assets/little-elsewhere/`. Set `coverImage` to its root-relative URL and supply localized `coverImageAlt` and, if useful, `coverImageCaption`. Use a WebP cover and a proportionally resized `-800.webp` sibling, or list variants explicitly as `{"src":"/assets/path-800.webp","width":800}` entries in `coverVariants`. The build reads dimensions from WebP or PNG. For other image formats such as AVIF, provide `coverWidth` and `coverHeight`. The article header displays the full image at its original aspect ratio. Grid and featured images use fixed frames, so preview all three placements. `ogImage` and `ogImageAlt` can set a dedicated social image and its description.

Set `featured: true` and a positive `featuredOrder` for each locale's choices. Lower values appear first. The product homepage displays up to three picks, and the Journal uses the first eligible pick as its lead story. To override `featured` on the product homepage alone, set `homepageFeatured` to `true` or `false`. The homepage still uses `featuredOrder` for sorting.

## Preview drafts locally

```powershell
python tools/build-little-elsewhere.py --journal-preview
$env:PORT = '4197'
node tools/preview.mjs --journal-drafts
```

Open the [English Journal preview](http://127.0.0.1:4197/little-elsewhere/en/journal/) or the [Chinese Journal preview](http://127.0.0.1:4197/little-elsewhere/journal/) while the server is running. Use Home in the header to see each locale's featured articles on the product homepage. Rebuild after editing a draft. Preview output lives under ignored `.preview/journal-site/`, binds to loopback, sends `X-Robots-Tag: noindex, nofollow`, and omits the Google tag on the preview Journal and both product homepages. The standard local server serves the production build.

For a Chinese typography review after changing a draft, refresh the local preview font subsets with `python tools/build-little-elsewhere-fonts.py --journal-preview` after generating the overlay. The font tool requires FontTools and Brotli.

Keep unpublished edits and translations in `.journal-drafts/` until editorial approval. This directory stays local to the workspace and any private copies you make. GitHub exposes Markdown committed to the public repository.

## Publish or unpublish

After approval, move a local manuscript into `.github/journal-content/`, set `publishedAt` to the actual publication date in `YYYY-MM-DD` format, and change `draft` to `false`. If removing a story from the site, set `draft` back to `true`, or remove the source and update any `relatedArticles` keys that would be left dangling. Run the production build again. It updates the homepages, listings, article HTML and sitemap, and removes stale generated Journal pages. A category becomes indexable when it has at least one published article in that locale. Rebuild the production font subsets when publishing new Chinese copy. Review the source and generated output before using the repository's existing release process. Unpublishing removes the site output. Earlier public Git revisions remain accessible according to repository settings and retention.

## SEO and analytics

- Production pages use self-canonicals on `https://jevaiworks.com`, Open Graph and X/Twitter metadata, and reciprocal `hreflang` for live equivalents. Published articles include `BlogPosting` and `BreadcrumbList` data. Empty category pages are navigable with `noindex`; the sitemap includes the two Journal indexes, populated category and pagination routes, and published articles.
- Journal analytics use the existing Little Elsewhere GA4 stream. See the [event and privacy reference](JOURNAL_ANALYTICS.md) for the events, their allowed properties, and the GA4 settings to verify before release.
