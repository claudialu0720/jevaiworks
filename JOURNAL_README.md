# The Little Elsewhere Journal · 别境手记

The Journal explores attention, the art of slowing down, and gentler ways to find focus. Write with curiosity and care for the reader. Ground research claims in verifiable sources and give readers one small thing they can try.

## Routes

| Page | English | Simplified Chinese |
| --- | --- | --- |
| Journal | `/little-elsewhere/en/journal/` | `/little-elsewhere/journal/` |
| Category | `/little-elsewhere/en/journal/<category>/` | `/little-elsewhere/journal/<category>/` |
| Article | `/little-elsewhere/en/journal/<slug>/` | `/little-elsewhere/journal/<slug>/` |
| Later listing pages | `/little-elsewhere/en/journal/[<category>/]page/<n>/` | `/little-elsewhere/journal/[<category>/]page/<n>/` |

The categories are `attention-adhd`, `focus-habits`, `sound-space`, and `studio-notes`. All stories uses the Journal index. Listings paginate after nine grid entries and use normal HTML links. Each published article has its own URL. Its language switch goes to the published translation when available and to the other Journal index otherwise.

The initial English drafts use these article slugs.

- `why-cant-i-focus`
- `adhd-task-paralysis`
- `how-to-gamify-studying`
- `white-noise-vs-brown-noise`
- `adhd-friendly-study-space`
- `why-we-turned-focus-into-fishing`

## Source and build

Edit the Markdown files in [`.github/journal-content/`](.github/journal-content/). Each file starts with a JSON frontmatter object between two lines containing `---`, followed by Markdown. The Python standard-library build validates the source and renders static HTML with shared templates. GitHub Pages serves the generated HTML through the existing branch-root setup. Keep the checked-in production HTML and sitemap in sync with the article sources.

Run the production build and link checker from the repository root.

```powershell
python tools/build-little-elsewhere.py
node tools/check.mjs
```

For the existing HTTP and legal regression checks, run `node tools/preview.mjs` in one terminal and `python tools/check-little-elsewhere.py` in another.

## Create or edit an article

1. Copy an existing source file and update `title`, `subtitle`, `slug`, `translationKey`, `language` (`en` or `zh-CN`), `category`, `excerpt`, `seoTitle`, `metaDescription`, cover fields, and `author`. Use a stable lowercase, hyphenated slug. For a studio byline, reuse the existing Journal name. `authorType` can explicitly identify a real `Person` or `Organization`.
2. Edit the Markdown body. The title comes from the frontmatter. Start body headings at `##`, with `###` for subsections. The renderer supports paragraphs, emphasis, links, flat lists, blockquotes, tables, and standalone images. Use `![Alt text](/assets/path.webp "Optional caption")` for an inline image and descriptive links for inline citations. The template generates the table of contents for longer stories with multiple headings and estimates reading time for each language.
3. Add the practical action under `smallThing` as Markdown text. Set `productCta` to `true` where the product is relevant. Supply research citations under `references` as objects with `title` and `url`. Set `relatedArticles` to an ordered list of other stories' `translationKey` values. The template also uses category and tag overlap, and only displays eligible stories in the current language.
4. Keep `draft: true` through editorial review. Use `reviewer` only after the named reviewer has reviewed the story. For health-related topics, verify material claims, describe evidence limitations, and retain any relevant educational disclaimer. Update `updatedAt` after a substantive post-publication revision.

## Translate an article

Create a separate file in the same directory using the same `translationKey` and the other `language`. Set the translated title, subtitle, excerpt, metadata, image text, body, and callout. Each locale can have its own slug, publication date, feature status, and review schedule. Launch the local preview to test both language-switch destinations.

## Replace a cover or choose featured stories

Save approved artwork locally under `assets/little-elsewhere/`. Set `coverImage` to its root-relative URL and supply localized `coverImageAlt` and, if useful, `coverImageCaption`. Use a WebP cover and a proportionally resized `-800.webp` sibling, or list variants explicitly as `{"src":"/assets/path-800.webp","width":800}` entries in `coverVariants`. The build reads dimensions from WebP or PNG. For other image formats such as AVIF, provide `coverWidth` and `coverHeight`. Images crop differently in the grid, feature, and article header, so preview all three. `ogImage` and `ogImageAlt` can set a dedicated social image and its description.

Set `featured: true` and a positive `featuredOrder` for each locale's choices. Lower values appear first. The product homepage displays up to three picks, and the Journal uses the first eligible pick as its lead story. The first set uses existing Little Elsewhere scenery and a studio interior. Conceptual cover art can replace these through frontmatter alone.

## Preview drafts locally

```powershell
python tools/build-little-elsewhere.py --journal-preview
node tools/preview.mjs --journal-drafts
```

Open [the English Journal preview](http://127.0.0.1:4173/little-elsewhere/en/journal/) while the flagged server is running. The Chinese Journal and both product homepages can be reviewed on their regular local paths. Run the build again whenever you edit a draft. Preview output lives under ignored `.preview/journal-site/`, its responses carry a `noindex` header, and preview Journal and product homepage HTML omit the Google tag. The regular local server serves only the production build. Source in `.github/` is excluded from the GitHub Pages artifact. Treat a public Git repository as public if you later push draft sources there. [GitHub Pages artifact packaging](https://github.com/actions/upload-pages-artifact/blob/main/action.yml)

## Publish or unpublish

For an approved article, set `publishedAt` to the actual publication date in `YYYY-MM-DD` format and change `draft` to `false`. If removing a story from the site, set `draft` back to `true`, or remove the source and update any `relatedArticles` keys that would be left dangling. Run the production build again. It updates the homepages, listings, article HTML and sitemap, and removes stale generated Journal pages. Review the generated changes with the source before using the repository's existing release process.

## SEO and analytics

- Production pages use self-canonicals on `https://jevaiworks.com`, Open Graph and X/Twitter metadata, and reciprocal `hreflang` for live equivalents. Published articles include `BlogPosting` and `BreadcrumbList` data. Empty category pages are navigable with `noindex`; the sitemap includes the two Journal indexes, populated category and pagination routes, and published articles.
- Journal analytics reuse GA4's Little Elsewhere stream (`G-212DEYMSND`). Custom events cover the Journal index, article views, category selections, article and related-story clicks, reading depth (25/50/75/90%), product CTA clicks, and the existing product homepage's App Store badges. Properties describe editorial routes and link placement. Custom events run on the production host, and there is no reader profile or diagnosis derived from article activity in the implementation.
