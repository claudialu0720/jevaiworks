# Journal analytics and privacy

The bilingual website uses Google Analytics 4. Little Elsewhere uses its existing web stream (`G-212DEYMSND`). The Jevai Works studio uses `G-616N96L3W2`. The mobile app's analytics are outside this website setup. The editorial preview omits the Google tag from Journal and product homepages. Custom Journal events require a production hostname.

## Events

| Event | Trigger | Additional field |
| --- | --- | --- |
| `journal_viewed` | Opens either Journal landing page | |
| `journal_article_viewed` | Opens an article detail page | |
| `journal_category_selected` | Activates a category link in the category navigation or an article header | |
| `journal_article_clicked` | Activates a featured story or a story in a Journal listing | |
| `journal_scroll_depth` | On scroll, the viewport reaches 25%, 50%, 75%, or 90% of the article body. Each threshold fires once per page load. | `scroll_percentage` |
| `journal_related_article_clicked` | Activates a related story from an article | |
| `journal_product_cta_clicked` | Activates the text link to the product homepage from the Journal or an article | `cta_placement` |
| `journal_app_store_clicked` | Activates the App Store badge on a product homepage or in an article | `cta_placement` |
| `journal_noise_play` | Starts or resumes a noise sample from silence | `article_slug`, `noise_type` |
| `journal_noise_switch` | Starts a different sample after stopping the previous one | `article_slug`, `noise_type` |
| `journal_noise_pause` | Pauses the current sample with its button | `article_slug`, `noise_type` |
| `journal_product_cta_click` | Opens the localized product page from the reading experiment | `article_slug`, `cta_placement` |

Every event includes `language` (`en` or `zh-CN`) and `source_page` (`homepage`, `journal`, `category`, or `article`) and routes to the Little Elsewhere stream. CTA placements are `homepage_hero`, `homepage_closing`, `journal_closing`, `article_inline`, and `article_footer`. An article with a badge in its body records that badge as `article_inline` and its closing badge as `article_footer`. The App Store event measures intent at the click. An install happens in the store and requires a separate measurement source.

## Privacy controls

The listening comparison and reading experiment opt in to the article slug on these four interactions. The player only sends the selected color (`white`, `pink` or `brown`). It does not report volume, listening time, load errors, or automatic loop boundaries. A switch sends a single event. The reading experiment uses `article_inline` and keeps the existing `journal_product_cta_clicked` event for other placements separate.

Article slugs are omitted by default. Both translations of the study timer guide set `trackAppStoreSlug` to include `article_slug=aesthetic-study-timers-for-iphone` only on `journal_app_store_clicked` for the inline and footer download badges. Page views, scroll events, references and competitor links do not send this field. The implementation omits category IDs, reader IDs, profile properties, diagnoses, and inferred health status.

Journal pages configure GA4 with the corresponding language's Journal index URL, a shared title, and a generic first-party referrer. The browser omits the actual referrer when navigating away from any Journal page. GA4 analytics cookie storage is denied on Journal pages, so consent-mode pings can still provide counts subject to GA4's reporting and modeling limits. The Journal tag also denies advertising storage, advertising user data and advertising personalization, disables Google signals, and enables ad-click data redaction. [GA4 configuration](https://developers.google.com/analytics/devguides/collection/ga4/reference/config) · [Google consent mode](https://developers.google.com/tag-platform/security/concepts/consent-mode) · [Ad data redaction](https://developers.google.com/tag-platform/security/guides/consent#redact_ads_data)

GA4 Enhanced Measurement separately controls automatic events. In the Little Elsewhere web stream, switch off Outbound clicks and File downloads if enabled so research citation destinations and document names stay out of analytics. The custom App Store event works with those switches off. Check connected Google tag destinations and keep Journal events out of advertising audiences and exports. [Enhanced Measurement settings](https://support.google.com/analytics/answer/9216061)

## Validation

- Live HTML on both Journal indexes and both product homepages confirmed the existing Little Elsewhere stream with Google signals and ad personalization disabled. The checks read HTML without triggering analytics. [English Journal](https://jevaiworks.com/little-elsewhere/en/journal/) · [Chinese Journal](https://jevaiworks.com/little-elsewhere/journal/) · [English homepage](https://jevaiworks.com/little-elsewhere/en/) · [Chinese homepage](https://jevaiworks.com/little-elsewhere/)
- JavaScript syntax and a simulated client test passed. Chromium also exercised all eight custom events on both languages' preview pages at a 390 px viewport using a stubbed GA4 tag on a simulated production hostname. The browser test checked clicks, article and homepage CTA placements, unique scroll thresholds, and payload field limits without sending events to Google.
- In-memory rendering verified consent and URL masking on all ten current production Journal pages, the absence of the tag on preview Journal and product homepages, and App Store and product homepage tracking on four contextual article CTAs across both languages.
- Private GA4 access was unavailable during this review. Dashboard receipt, Enhanced Measurement switches, and connected destinations remain unverified. After deployment is authorized, an owner can exercise public Journal routes and confirm event receipt and parameters in GA4 Realtime or Tag Assistant. Treat Realtime and standard reports as subject to Google's consent-mode processing. [GA4 Realtime and DebugView](https://support.google.com/analytics/answer/9322688) · [Consent verification with Tag Assistant](https://developers.google.com/tag-platform/security/guides/consent-debugging)
