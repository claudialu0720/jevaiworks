(() => {
  const toggle = document.querySelector('.je-toc-toggle');
  if (toggle) {
    const toc = toggle.closest('.je-toc');
    const title = toc.querySelector('.je-toc-title');
    const links = document.getElementById(toggle.getAttribute('aria-controls'));
    const sidebar = matchMedia('(min-width: 1180px)');

    function setTocOpen(open) {
      toggle.setAttribute('aria-expanded', String(open));
      links.hidden = !open;
    }

    function layoutToc() {
      const focusWasOnToggle = document.activeElement === toggle;
      setTocOpen(sidebar.matches || links.contains(document.activeElement));
      title.hidden = !sidebar.matches;
      toggle.hidden = sidebar.matches;
      if (sidebar.matches && focusWasOnToggle) links.querySelector('a').focus();
    }

    toggle.addEventListener('click', () => setTocOpen(links.hidden));
    sidebar.addEventListener('change', layoutToc);
    layoutToc();
  }

  const { dataset: page } = document.body;
  if (!page.journalPage || !['jevaiworks.com', 'www.jevaiworks.com'].includes(location.hostname)) return;
  if (typeof window.gtag !== 'function') return;

  const clickEvents = new Set([
    'journal_category_selected',
    'journal_article_clicked',
    'journal_related_article_clicked',
    'journal_product_cta_clicked',
    'journal_product_cta_click',
    'journal_app_store_clicked',
  ]);

  function record(event, details = {}, scrollPercentage) {
    const properties = {
      send_to: 'G-212DEYMSND',
      language: document.documentElement.lang,
      source_page: page.journalPage,
    };
    if (details.ctaPlacement) properties.cta_placement = details.ctaPlacement;
    if (details.noiseType) properties.noise_type = details.noiseType;
    if ((details.noiseType || event === 'journal_product_cta_click' || event === 'journal_app_store_clicked') && details.articleSlug) {
      properties.article_slug = details.articleSlug;
    }
    if (scrollPercentage) properties.scroll_percentage = scrollPercentage;
    window.gtag('event', event, properties);
  }

  if (page.journalPage === 'journal' && /\/journal\/(?:index\.html)?$/.test(location.pathname)) {
    record('journal_viewed');
  }
  if (page.journalPage === 'article') record('journal_article_viewed');

  function trackLink({ target }) {
    const link = target instanceof Element && target.closest('a[data-journal-event]');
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

  reading.addEventListener('journal:noise', ({ target, detail }) => {
    if (!target.matches('[data-noise-player]') || !['play', 'pause', 'switch'].includes(detail?.action)
        || !['white', 'pink', 'brown'].includes(detail.noiseType)) return;
    record('journal_noise_' + detail.action, { noiseType: detail.noiseType, articleSlug: target.dataset.articleSlug });
  });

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
