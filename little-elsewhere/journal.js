(() => {
  const { dataset: page } = document.body;
  if (!page.journalPage || !['jevaiworks.com', 'www.jevaiworks.com'].includes(location.hostname)) return;
  if (typeof window.gtag !== 'function') return;

  const clickEvents = new Set([
    'journal_category_selected',
    'journal_article_clicked',
    'journal_related_article_clicked',
    'journal_product_cta_clicked',
    'journal_app_store_clicked',
  ]);

  function record(event, details = {}, scrollPercentage) {
    const properties = {
      language: document.documentElement.lang,
      source_page: page.journalPage,
    };
    const slug = details.articleSlug || page.articleSlug;
    const category = details.articleCategory || page.articleCategory;
    if (slug) properties.article_slug = slug;
    if (category) properties.article_category = category;
    if (details.ctaPlacement) properties.cta_placement = details.ctaPlacement;
    if (scrollPercentage) properties.scroll_percentage = scrollPercentage;
    window.gtag('event', event, properties);
  }

  if (page.journalPage === 'journal') record('journal_viewed');
  if (page.journalPage === 'article') record('journal_article_viewed');

  function trackLink({ target }) {
    const link = target.closest('a[data-journal-event]');
    if (link && clickEvents.has(link.dataset.journalEvent)) {
      record(link.dataset.journalEvent, link.dataset);
    }
  }

  document.addEventListener('click', trackLink);
  document.addEventListener('auxclick', event => {
    if (event.button === 1) trackLink(event);
  });

  const reading = document.querySelector('[data-journal-reading]');
  if (!reading) return;

  const milestones = [25, 50, 75, 90];
  let next = 0;
  let frame = 0;

  function updateDepth() {
    frame = 0;
    const { top, height } = reading.getBoundingClientRect();
    if (!height) return;

    const depth = (innerHeight - top) * 100 / height;
    while (next < milestones.length && depth >= milestones[next]) {
      record('journal_scroll_depth', {}, milestones[next]);
      next += 1;
    }
    if (next === milestones.length) window.removeEventListener('scroll', scheduleDepth);
  }

  function scheduleDepth() {
    if (!frame) frame = requestAnimationFrame(updateDepth);
  }

  window.addEventListener('scroll', scheduleDepth, { passive: true });
})();
