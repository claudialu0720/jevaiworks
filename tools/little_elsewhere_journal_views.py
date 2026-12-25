"""Bilingual HTML components shared by the editorial Journal and product homepage."""

from datetime import date
from html import escape
import re

from journal_markdown import APP_STORE_MARKER
from little_elsewhere_journal import CATEGORIES, SEO


COPY = {
    'en': {
        'headline': 'A little more about the wandering mind.',
        'category_nav': 'Journal categories',
        'featured': 'Featured story',
        'read': 'Read the story',
        'latest': 'Latest stories',
        'empty': 'The first stories are on their way.',
        'category_empty': 'Stories in this category are on their way.',
        'all_stories': 'Back to All stories',
        'closing_title': 'Enough reading for now?',
        'closing_copy': 'Take a little moment for yourself.',
        'discover': 'Discover Little Elsewhere',
        'pagination': 'Story pages',
        'page': 'Page {current} of {total}',
        'previous': 'Previous page',
        'next': 'Next page',
        'breadcrumbs': 'Breadcrumb',
        'author': 'By {name}',
        'reviewed': 'Reviewed by {name}',
        'updated': 'Updated {date}',
        'reading_time': '{minutes} min read',
        'contents': 'In this story',
        'small_thing': 'One small thing to try.',
        'cta_title': 'Start with a little focus.',
        'cta_copy': 'Little Elsewhere is a cozy focus timer for iPhone and iPad. Focus by the water and see what you catch when the timer ends.',
        'cta_learn_more': 'Learn more about Little Elsewhere',
        'references': 'References & further reading',
        'related': 'Keep reading',
        'back': 'Back to the Journal',
        'home_eyebrow': 'From the Journal',
        'home_title': 'A little food for thought.',
        'home_copy': 'Small discoveries about focus, the mind, and finding your own rhythm.',
        'explore': 'Explore the Journal',
        'preview': 'Editorial preview',
        'draft': 'Draft',
    },
    'zh-CN': {
        'headline': '关于注意力，也关于那些游走的思绪。',
        'category_nav': '手记分类',
        'featured': '精选文章',
        'read': '阅读文章',
        'latest': '最新文章',
        'empty': '第一批文章正在准备中。',
        'category_empty': '这个分类的文章正在准备中。',
        'all_stories': '查看全部文章',
        'closing_title': '给自己一段专注的时间。',
        'closing_copy': '设好计时，让湖畔风景陪你一会儿。',
        'discover': '体验别境',
        'pagination': '文章分页',
        'page': '第 {current} 页，共 {total} 页',
        'previous': '上一页',
        'next': '下一页',
        'breadcrumbs': '当前位置',
        'author': '作者：{name}',
        'reviewed': '审阅：{name}',
        'updated': '更新于 {date}',
        'reading_time': '约 {minutes} 分钟阅读',
        'contents': '本文目录',
        'small_thing': '一件可以试试的小事。',
        'cta_title': '先从一小段专注开始。',
        'cta_copy': '别境是一款适用于 iPhone 和 iPad 的专注计时器。湖畔风景陪你专注，计时结束时看看钓到了什么。',
        'cta_learn_more': '了解更多别境功能',
        'references': '参考资料与延伸阅读',
        'related': '继续阅读',
        'back': '返回手记',
        'home_eyebrow': '来自别境手记',
        'home_title': '一点关于专注的思考。',
        'home_copy': '关于专注、思绪，以及如何找到自己的节奏。',
        'explore': '阅读别境手记',
        'preview': '编辑预览',
        'draft': '草稿',
    },
}

ARROW = '<span aria-hidden="true">&rarr;</span>'
BACK_ARROW = '<span aria-hidden="true">&larr;</span>'
MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')
CARD_SIZES = '(max-width: 600px) calc(100vw - 36px), (max-width: 900px) 44vw, (max-width: 1240px) 30vw, 364px'
FEATURE_SIZES = '(max-width: 760px) calc(100vw - 36px), (max-width: 1240px) 52vw, 620px'
ARTICLE_SIZES = '(max-width: 900px) 92vw, (max-width: 1240px) 92vw, 1080px'


def category_label(lang, category):
    return CATEGORIES[category][lang]


def cover(article, sizes, *, lazy=True, alt=None):
    variants = f' srcset="{escape(article.cover_srcset)}" sizes="{sizes}"' if article.cover_srcset else ''
    loading = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    alt = article.cover_image_alt if alt is None else alt
    return (f'<img src="{escape(article.cover_image)}"{variants}'
            f' width="{article.cover_width}" height="{article.cover_height}"'
            f' alt="{escape(alt)}" decoding="async"{loading}>')


def read_time(lang, article):
    return COPY[lang]['reading_time'].format(minutes=article.reading_time)


def draft_mark(lang, article):
    return f'<span class="je-draft">{COPY[lang]["draft"]}</span>' if article.draft else ''


def keep_phrases(article, html):
    """Group editorial phrases in visible text, leaving attributes and link targets alone."""
    if not article.keep_together:
        return html
    terms = '|'.join(re.escape(escape(term)) for term in article.keep_together)
    return re.sub(r'<[^>]+>|(' + terms + ')',
                  lambda m: f'<span class="je-term">{m[1]}</span>' if m[1] else m[0], html)


def story_grid(lang, articles, *, excerpt=True, event='journal_article_clicked'):
    def card(article):
        summary = f'<p class="je-card-excerpt">{escape(article.excerpt)}</p>' if excerpt else ''
        date = (display_date(lang, article.published_at) + ' · '
                if excerpt and article.show_card_date and article.published_at else '')
        visual = cover(article, CARD_SIZES)
        if article.card_image:
            src, width, height, alt = article.card_image
            visual = (f'<img src="{escape(src)}" width="{width}" height="{height}"'
                      f' alt="{escape(alt)}" decoding="async" loading="lazy">')
        return keep_phrases(article, f'''<li class="je-card">
  <article>
    <div class="je-card-visual">{visual}</div>
    <p class="je-kicker">{escape(category_label(lang, article.category))}{draft_mark(lang, article)}</p>
    <h3><a href="{escape(article.path)}" data-journal-event="{event}">{escape(article.title)}</a></h3>
    {summary}
    <p class="je-reading-time">{date}{read_time(lang, article)}</p>
  </article>
</li>''')

    return '<ul class="je-grid" role="list">' + '\n'.join(card(article) for article in articles) + '</ul>'


def homepage_section(lang, articles, journal_url):
    t = COPY[lang]
    cards = story_grid(lang, articles, excerpt=False) if articles else ''
    empty = f'<p class="je-home-empty">{t["empty"]}</p>' if not articles else ''
    return f'''<section class="je-home" aria-labelledby="je-home-title">
  <div class="je-wrap content">
    <div class="je-home-intro">
      <div><p class="je-kicker">{t['home_eyebrow']}</p><h2 id="je-home-title">{t['home_title']}</h2></div>
      <p class="je-home-description">{t['home_copy']}</p>
    </div>
    {cards}
    <div class="je-home-tail">{empty}<a class="je-text-link" href="{escape(journal_url)}">{t['explore']} {ARROW}</a></div>
  </div>
</section>'''


def preview_banner(page):
    if not page.preview:
        return ''
    return f'<p class="je-preview"><span>{COPY[page.lang]["preview"]}</span></p>'


def category_nav(page):
    def item(slug, label, path):
        active = ' aria-current="page"' if slug == (page.category or 'all') else ''
        return (f'<li><a href="{escape(path)}"{active} data-journal-event="journal_category_selected">'
                f'{escape(label)}</a></li>')

    items = ''.join(item(slug, label, path) for slug, label, path in page.category_links)
    return f'<nav class="je-categories" aria-label="{COPY[page.lang]["category_nav"]}"><ul>{items}</ul></nav>'


def featured_story(page):
    article = page.featured
    if not article:
        return ''
    t = COPY[page.lang]
    return f'''<section class="je-feature" aria-labelledby="je-feature-title">
  <div class="je-feature-visual">{cover(article, FEATURE_SIZES, lazy=False)}</div>
  <div class="je-feature-copy">
    <p class="je-kicker">{t['featured']} <span aria-hidden="true">/</span> {escape(category_label(page.lang, article.category))}{draft_mark(page.lang, article)}</p>
    <h2 id="je-feature-title">{escape(article.title)}</h2>
    <p class="je-feature-excerpt">{escape(article.excerpt)}</p>
    <p class="je-reading-time">{read_time(page.lang, article)}</p>
    <a class="je-text-link" href="{escape(article.path)}" data-journal-event="journal_article_clicked" aria-labelledby="je-feature-read je-feature-title"><span id="je-feature-read">{t['read']}</span> {ARROW}</a>
  </div>
</section>'''


def pagination(page):
    if page.page_total <= 1:
        return ''
    t = COPY[page.lang]
    status = t['page'].format(current=page.page_number, total=page.page_total)
    previous = (f'<a class="je-prev je-text-link" href="{escape(page.previous_url)}" rel="prev">'
                f'{BACK_ARROW} {t["previous"]}</a>') if page.previous_url else ''
    following = (f'<a class="je-next je-text-link" href="{escape(page.next_url)}" rel="next">'
                 f'{t["next"]} {ARROW}</a>') if page.next_url else ''
    return (f'<nav class="je-pagination" aria-label="{t["pagination"]}">'
            f'{previous}<span>{status}</span>{following}</nav>')


def product_cta(page, *, app_store='', closing=False):
    t = COPY[page.lang]
    title, copy = (t['closing_title'], t['closing_copy']) if closing else (t['cta_title'], t['cta_copy'])
    if page.article:
        title = escape(page.article.cta_title) if page.article.cta_title else title
        copy = escape(page.article.cta_copy) if page.article.cta_copy else copy
    placement = 'journal_closing' if closing else 'article_inline'
    link_label = t['discover'] if closing else t['cta_learn_more']
    return f'''<section class="je-product{' je-product-closing' if closing else ''}" aria-labelledby="je-product-title">
  <div class="je-product-copy">
    <h2 id="je-product-title">{title}</h2>
    <p>{copy}</p>
    <div class="je-product-actions">
      {app_store}<a class="je-text-link" href="{escape(page.product_url)}" data-journal-event="journal_product_cta_clicked" data-cta-placement="{placement}">{link_label} {ARROW}</a>
    </div>
  </div>
  <img src="/assets/little-elsewhere/redesign/lake-800.webp" width="800" height="290" alt="" loading="lazy" decoding="async">
</section>'''


def render_listing(page):
    t, editorial = COPY[page.lang], SEO[page.lang]
    filtered = page.category and page.category != 'all'
    headline = category_label(page.lang, page.category) if filtered else t['headline']
    intro = editorial[page.category] if filtered else editorial['intro']
    if page.articles:
        stories = f'''<section class="je-latest" aria-labelledby="je-latest-title">
  <h2 id="je-latest-title">{t['latest']}</h2>
  {story_grid(page.lang, page.articles)}
  {pagination(page)}
</section>'''
    elif page.featured:
        stories = ''
    else:
        empty = t['category_empty'] if filtered else t['empty']
        back = (f'<a class="je-text-link" href="{escape(page.journal_url)}">{BACK_ARROW} {t["all_stories"]}</a>'
                if filtered else '')
        stories = f'<div class="je-empty"><p>{empty}</p>{back}</div>'
    closing = '\n    ' + product_cta(page, closing=True) if page.articles or page.featured else ''
    return f'''<main class="je-main" id="main">
  {preview_banner(page)}
  <div class="je-wrap">
    <header class="je-masthead">
      <p class="je-kicker">{editorial['name']}</p>
      <div class="je-masthead-copy"><h1>{escape(headline)}</h1><p>{escape(intro)}</p></div>
    </header>
    {category_nav(page)}
    {featured_story(page)}
    {stories}{closing}
  </div>
</main>'''


def breadcrumbs(page):
    items = []
    for index, (label, path) in enumerate(page.breadcrumbs):
        separator = '<span aria-hidden="true">/</span>' if index else ''
        item = (f'<span aria-current="page">{escape(label)}</span>' if index == len(page.breadcrumbs) - 1
                else f'<a href="{escape(path)}">{escape(label)}</a>')
        items.append(f'<li>{separator}{item}</li>')
    return f'<nav class="je-breadcrumbs" aria-label="{COPY[page.lang]["breadcrumbs"]}"><ol>{"".join(items)}</ol></nav>'


def display_date(lang, raw):
    day = date.fromisoformat(raw)
    label = (f'{day.year}年{day.month}月{day.day}日' if lang == 'zh-CN'
             else f'{MONTHS[day.month - 1]} {day.day}, {day.year}')
    return f'<time datetime="{raw}">{label}</time>'


def byline(page):
    article, t = page.article, COPY[page.lang]
    details = [t['author'].format(name=escape(article.author)), read_time(page.lang, article)]
    if article.published_at:
        details.insert(1, display_date(page.lang, article.published_at))
    if article.updated_at:
        details.append(t['updated'].format(date=display_date(page.lang, article.updated_at)))
    if article.reviewer:
        details.append(t['reviewed'].format(name=escape(article.reviewer)))
    if article.draft:
        details.append(draft_mark(page.lang, article))
    return '<ul class="je-byline">' + ''.join(f'<li>{detail}</li>' for detail in details) + '</ul>'


def table_of_contents(page):
    headings = page.article.headings
    if sum(level == 2 for level, _, _ in headings) < 3:
        return ''
    title = COPY[page.lang]['contents']
    links = ''.join(f'<li class="je-toc-level-{level}"><a href="#{escape(anchor)}">{escape(label)}</a></li>'
                    for level, anchor, label in headings if level <= page.article.toc_depth)
    return f'''<nav class="je-toc" aria-label="{title}">
  <p class="je-toc-title">{title}</p>
  <button class="je-toc-toggle" type="button" aria-expanded="true" aria-controls="je-toc-links" hidden>{title}</button>
  <ul id="je-toc-links">{links}</ul>
</nav>'''


def editorial_notes(page):
    article, t = page.article, COPY[page.lang]
    small_thing = (f'<aside class="je-small-thing" aria-labelledby="je-small-thing">'
                   f'<h2 id="je-small-thing">{t["small_thing"]}</h2>{article.small_thing}</aside>') if article.small_thing else ''
    references = ''
    if article.references:
        links = ''.join(f'<li><a href="{escape(url)}">{escape(title)}</a></li>' for title, url in article.references)
        intro = f'<p>{escape(article.reference_intro)}</p>' if article.reference_intro else ''
        references = (f'<section class="je-references" aria-labelledby="je-references">'
                      f'<h2 id="je-references">{escape(t["references"])}</h2>{intro}<ol>{links}</ol></section>')
    return small_thing, references


def related_stories(page):
    t = COPY[page.lang]
    back = f'<a class="je-text-link" href="{escape(page.journal_url)}">{BACK_ARROW} {t["back"]}</a>'
    if not page.related:
        return f'<div class="je-related je-related-empty">{back}</div>'
    return f'''<section class="je-related" aria-labelledby="je-related-title">
  <div class="je-related-heading"><h2 id="je-related-title">{t['related']}</h2>{back}</div>
  {story_grid(page.lang, page.related, excerpt=False, event='journal_related_article_clicked')}
</section>'''


def render_article(page, app_store='', *, inline_app_store=''):
    article = page.article
    category_url = next(path for slug, _, path in page.category_links if slug == article.category)
    toc = table_of_contents(page)
    small_thing, references = editorial_notes(page)
    caption = f'<figcaption>{escape(article.cover_image_caption)}</figcaption>' if article.cover_image_caption else ''
    cta = product_cta(page, app_store=app_store) if article.product_cta else ''
    body = article.html.replace(APP_STORE_MARKER, f'<div class="je-inline-store">{inline_app_store}</div>')
    title = escape(article.title)
    if article.keep_together and page.lang == 'zh-CN' and '，' in title:
        first, last = title.split('，', 1)
        title = f'<span class="je-title-phrase">{first}，</span><span class="je-title-phrase">{last}</span>'
    return f'''<main class="je-main" id="main">
  {preview_banner(page)}
  <div class="je-wrap">
    {breadcrumbs(page)}
    <article class="je-article">
      <header class="je-article-header">
        <p class="je-kicker"><a href="{escape(category_url)}" data-journal-event="journal_category_selected">{escape(category_label(page.lang, article.category))}</a></p>
        <h1>{keep_phrases(article, title)}</h1>
        <p class="je-standfirst">{keep_phrases(article, escape(article.subtitle))}</p>
        {byline(page)}
      </header>
      <figure class="je-article-cover">{cover(article, ARTICLE_SIZES, lazy=False)}{caption}</figure>
      <div class="je-reading-layout">
        {keep_phrases(article, toc)}
        <div class="je-reading-column">
          <div class="je-prose" data-journal-reading>
            {keep_phrases(article, body)}
            {small_thing}
          </div>
          {cta}
          {references}
        </div>
      </div>
    </article>
    {related_stories(page)}
  </div>
</main>'''
