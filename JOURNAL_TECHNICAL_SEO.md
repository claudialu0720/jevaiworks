# Little Elsewhere Journal technical SEO QA

Checked on December 16, 2026. The live results describe the currently deployed site. The Phase 2 results describe the local build and a publication simulation in a disposable copy.

## Production HTTP checks

| Endpoint | Result |
| --- | --- |
| [Robots directives](https://jevaiworks.com/robots.txt) | `200`, `text/plain`. The live file allows crawling and points to the `www` sitemap URL. The repository now points directly to the apex sitemap URL. |
| [XML sitemap](https://jevaiworks.com/sitemap.xml) | `200`, `application/xml`. Parses as XML with 13 entries, including both Journal landings and both existing product homepages. It contains zero Journal categories or articles. |
| [Robots `www` alias](https://www.jevaiworks.com/robots.txt) and [sitemap `www` alias](https://www.jevaiworks.com/sitemap.xml) | Both redirect with `301` to the apex endpoint. |
| [English Journal](https://jevaiworks.com/little-elsewhere/en/journal/) and [Chinese Journal](https://jevaiworks.com/little-elsewhere/journal/) | Both return `200` directly. The matching paths without the final slash redirect permanently to their canonical slash URLs. |
| Eight category pages | All four category paths in each locale return `200` directly. They are reachable through ordinary navigation links from the Journal. |
| Twelve article paths | The six initial article slugs returned `404` when requested in each locale. A sampled `.github` source path and `.preview` output path also returned `404` on the production website. |
| [English product homepage](https://jevaiworks.com/little-elsewhere/en/) and [Chinese product homepage](https://jevaiworks.com/little-elsewhere/) | Both return `200` directly, publish apex self-canonicals and reciprocal alternates, and carry no HTML `noindex`. Both appear in the sitemap. The repository now lists the Chinese product homepage at its direct canonical URL. |

## Live HTML and crawl checks

- All ten Journal listing pages have unique titles and descriptions, one `<h1>`, the correct `lang` (`en` or `zh-CN`) and direct HTTPS self-canonicals. The deployed landings still serve the original visible copy and metadata. The requested Phase 2 copy and metadata are in the local build. [English Journal](https://jevaiworks.com/little-elsewhere/en/journal/), [Chinese Journal](https://jevaiworks.com/little-elsewhere/journal/)
- The landing pages declare reciprocal `en`, `zh-CN` and `x-default` alternates. Each empty category has `noindex,follow` and offers a crawlable language switch to the equivalent category. Search `hreflang` is omitted for these empty category pages. [English Attention & ADHD](https://jevaiworks.com/little-elsewhere/en/journal/attention-adhd/), [Chinese Attention category](https://jevaiworks.com/little-elsewhere/journal/attention-adhd/)
- Both landings publish `CollectionPage` JSON-LD. All ten listings include Open Graph title, description, URL, locale, and social image metadata. The shared social image is an existing 1600 × 580 WebP and returns `200` as `image/webp`. [Shared social image](https://jevaiworks.com/assets/little-elsewhere/redesign/lake.webp)
- The deployed site has zero published Journal articles. Article metadata, article structured data and the category indexing transition were verified using the local publication simulation below.

## Local build and publication simulation

The test copied the build tools, source files, assets and sitemap to a disposable directory and ran the regular builder there. It used temporary publication dates and left the working sources as drafts.

| Check | Result |
| --- | --- |
| Production build with all articles as drafts | Both landings have the requested SEO titles and descriptions, correct locale, self-canonical URLs and reciprocal alternate tags. All eight empty categories remain linked and `noindex,follow`. The production sitemap and generated pages exclude every draft. The ten localized draft routes return `404` in the local production server mode. |
| Local draft preview | Six English originals and four Chinese translations return `200` with `X-Robots-Tag: noindex, nofollow`. Preview builds preserve the production sitemap. Draft page heads omit canonical URLs, crawler alternates, and structured data. Both local server modes return `403` for the source paths under `.journal-drafts/`. |
| First publication in one locale | A featured-only English category becomes indexable and joins the sitemap. Its empty Chinese equivalent remains `noindex,follow`. Search alternates appear after equivalent localized content is published. |
| Published article HTML | All ten simulated article pages have unique source-supplied SEO titles and descriptions, localized `lang`, one `<h1>`, a coherent heading hierarchy, self-canonical URLs, ordinary internal links, and reciprocal search alternates where translations exist. |
| Article JSON-LD | Each simulated article provides a parseable `BlogPosting` with language, canonical URL, author, publisher, dates, section and image, and a `BreadcrumbList` with four ordered page URLs. |
| Article social metadata | The simulation verified `og:type=article`, localized title and description, canonical sharing URL, article dates, and X/Twitter large-image card metadata. Article social image and publisher logo files resolve in the local build. |
| Publication and withdrawal | Publishing adds the article and any newly populated category to the sitemap. Articles include `<lastmod>`. Restoring `draft: true` removes stale article HTML and sitemap entries. Categories that become empty recover `noindex,follow`. Duplicate published SEO titles or descriptions within a locale fail validation before the sitemap is written. |

## Links and browser checks

- Chromium passed 92 preview renders across 1440, 1280, 1024, 768, 390 and 375 px, plus 381 internal link and fragment checks. The QA covered both product homepages, both Journal landings, all eight categories, a complete article in both languages at every width, and the other draft routes at 1440 px. The tested preview pages had no page overflow, broken images or browser console errors.
- The App Store link resolves to the existing Little Elsewhere listing. Some research destinations challenged the automated client or timed out. The NICE endpoint returned `403` to the automated client and is available as an indexed PDF. The implementation-intentions DOI redirected to Elsevier before timing out. Reference links and translations remain part of editorial review. [App Store listing](https://apps.apple.com/us/app/little-elsewhere-focus-timer/id6817194286), [NICE guideline PDF](https://www.nice.org.uk/guidance/ng87/resources/attention-deficit-hyperactivitydisorder-diagnosis-and-managementpdf-1837699732933#page=39), [Implementation intentions DOI](https://doi.org/10.1016/S0065-2601%2806%2938002-1)

## Follow-up

- A sample of the six original draft sources already committed to GitHub returned `200` through unauthenticated requests to the Contents API and blob page. The deployed site returned `404` for the sampled source and preview paths. Phase 2 stores the four new translations in the Git-ignored `.journal-drafts/` directory, which the local preview builder reads. Pushing draft Markdown to the public GitHub repository would make that source public independently of the website build.
- The shared site sitemap still mixes hosts because the legacy corporate URLs use `www` and redirect to the apex. The base Sitemaps protocol expects a single host, and Google documents mixed-host submissions for verified sites. The four Little Elsewhere policy canonicals also redirect to trailing-slash pages. The Journal and both product homepage sitemap entries use direct apex URLs in the Phase 2 build. [Live sitemap](https://jevaiworks.com/sitemap.xml), [Sitemaps protocol](https://www.sitemaps.org/protocol.html#location), [Google cross-submission guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap#cross-submit)
- Social images currently use the existing site art. Platform-specific card crops and Google indexing or rich-result eligibility were outside the local simulation. The deployed Phase 2 metadata and crawler files can be checked after an authorized release.
