"""Journal content, routes and metadata for the Little Elsewhere static build."""

from dataclasses import dataclass, field
from datetime import date
from html import escape
import json
import re
from urllib.parse import urlsplit

from journal_markdown import APP_STORE_MARKER, asset_path, image_dimensions, markdown, reading_minutes, safe_url
from journal_sound import sound_components


LANGUAGES = ('zh-CN', 'en')
CATEGORIES = {
    'all': {'en': 'All stories', 'zh-CN': '全部文章'},
    'attention-adhd': {'en': 'Attention & ADHD', 'zh-CN': '注意力与 ADHD'},
    'focus-habits': {'en': 'Focus & Habits', 'zh-CN': '专注与习惯'},
    'sound-space': {'en': 'Sound & Space', 'zh-CN': '声音与空间'},
    'app-guides': {'en': 'App Guides', 'zh-CN': '应用指南'},
    'studio-notes': {'en': 'Studio Notes', 'zh-CN': '设计手记'},
}
SEO = {
    'en': {
        'name': 'The Little Elsewhere Journal', 'nav': 'Journal', 'home': 'Little Elsewhere',
        'intro': 'Exploring the science of attention, the art of slowing down, and gentler ways to find focus in everyday life.',
        'title': 'Journal — ADHD, Focus & the Science of Attention | Little Elsewhere',
        'description': 'Explore research-informed articles on ADHD, attention, focus habits, ambient sounds, and mindful productivity. Find gentler ways to focus in everyday life.',
        'image_alt': 'A quiet lake in Little Elsewhere', 'page': 'Page {}',
        'attention-adhd': 'Stories about how attention works, what makes it wander, and everyday ways to make room for focus.',
        'focus-habits': 'Considered approaches to starting, studying, and building habits at a pace that works for you.',
        'sound-space': 'Explore how sounds, spaces, and small changes to your surroundings can shape everyday focus.',
        'app-guides': 'App comparisons, recommendations, and practical guides for finding focus tools that suit the way you work or study.',
        'studio-notes': 'Notes from the studio on designing Little Elsewhere and finding small moments worth looking forward to.',
    },
    'zh-CN': {
        'name': '别境手记', 'nav': '手记', 'home': '别境',
        'intro': '探索注意力背后的科学，了解我们的大脑，也寻找适合自己的专注方式。',
        'title': '别境手记｜ADHD、注意力研究与专注力培养',
        'description': '探索 ADHD、注意力机制、专注力培养、学习习惯与环境心理学。通过有研究依据的内容，寻找适合自己的专注方式。',
        'image_alt': '别境里一片宁静的湖面', 'page': '第 {} 页',
        'attention-adhd': '关于注意力如何运作、思绪为何游走，以及如何在日常生活中为专注留出一点空间。',
        'focus-habits': '聊聊如何开始、如何学习，以及怎样按自己的节奏养成习惯。',
        'sound-space': '探索声音、空间和周围环境中的微小改变，如何影响日常的专注。',
        'app-guides': '通过应用比较、精选工具和使用指南，找到适合自己工作与学习的专注方式。',
        'studio-notes': '来自别境工作室的设计笔记，也记录那些值得期待的小小瞬间。',
    },
}
DEFAULT_IMAGE = '/assets/little-elsewhere/redesign/lake.webp'
PUBLISHER_LOGO = '/assets/little-elsewhere/redesign/icon.webp'
APP_STORE_ID = 'id6817194286'
APP_STORE_URL = f'https://apps.apple.com/us/app/little-elsewhere-focus-timer/{APP_STORE_ID}#information'
APP_STORE_PATH = re.compile(rf'/(?:[a-z]{{2}}/)?app/(?:[a-z0-9-]+/)?{APP_STORE_ID}/?')
PAGE_SIZE = 9
IDENTIFIER = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def product_url(lang):
    return '/little-elsewhere/en/' if lang == 'en' else '/little-elsewhere/'


def journal_url(lang):
    return product_url(lang) + 'journal/'


def category_url(lang, category):
    base = journal_url(lang)
    return base if category == 'all' else f'{base}{category}/'


def listing_url(lang, category, page_number=1):
    base = category_url(lang, category)
    return base if page_number == 1 else f'{base}page/{page_number}/'


def required_text(data, key, default=None):
    value = data.get(key, default)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{key} must be non-empty text')
    return value.strip()


def optional_text(data, key):
    if data.get(key) in (None, ''):
        return ''
    return required_text(data, key)


def date_text(data, key):
    value = optional_text(data, key)
    if value and date.fromisoformat(value).isoformat() != value:
        raise ValueError(f'{key} must use YYYY-MM-DD')
    return value


def flag(data, key, default=False):
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise ValueError(f'{key} must be a boolean')
    return value


def positive_int(data, key, default=None):
    value = data.get(key, default)
    if type(value) is not int or value < 1:
        raise ValueError(f'{key} must be a positive integer')
    return value


def list_field(data, key):
    value = data.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f'{key} must be a list')
    return value


def slug_text(data, key):
    value = required_text(data, key)
    if not IDENTIFIER.fullmatch(value):
        raise ValueError(f'{key} must contain lowercase ASCII letters, numbers and single hyphens')
    return value


def references(data):
    entries = []
    for entry in list_field(data, 'references'):
        if not isinstance(entry, dict):
            raise ValueError('Each reference must specify a title and URL')
        url = required_text(entry, 'url')
        if not url.startswith(('https://', 'http://')) or not safe_url(url):
            raise ValueError(f'Reference URL must be an external HTTP(S) link: {url}')
        entries.append((required_text(entry, 'title'), url))
    return tuple(entries)


def article_app_store_url(data):
    url = optional_text(data, 'appStoreUrl')
    if url:
        target = urlsplit(url)
        if (not safe_url(url) or target.scheme != 'https' or target.netloc != 'apps.apple.com'
                or not APP_STORE_PATH.fullmatch(target.path)):
            raise ValueError('appStoreUrl must be an HTTPS App Store link for Little Elsewhere')
    return url


def cover_details(data, root):
    image = required_text(data, 'coverImage')
    path = asset_path(root, image)
    measured = image_dimensions(path)
    width, height = measured or (None, None)
    width = positive_int(data, 'coverWidth', width)
    height = positive_int(data, 'coverHeight', height)
    if measured and (width, height) != measured:
        raise ValueError(f'Declared cover dimensions do not match {image}')

    variants = list_field(data, 'coverVariants')
    if 'coverVariants' not in data:
        for size in (800, 1000):
            sibling = path.with_stem(f'{path.stem}-{size}')
            if size < width and sibling.is_file():
                variants.append({'src': image.rsplit('/', 1)[0] + '/' + sibling.name, 'width': size})

    srcset = {width: image}
    for variant in variants:
        if not isinstance(variant, dict):
            raise ValueError('Each cover variant must specify a src and width')
        url = required_text(variant, 'src')
        small_width = positive_int(variant, 'width')
        small = image_dimensions(asset_path(root, url))
        if small_width in srcset or small_width >= width:
            raise ValueError(f'Cover variant width must be unique and smaller than the cover: {url}')
        if small and (small[0] != small_width or abs(small[1] - height * small_width / width) > 1):
            raise ValueError(f'Cover variant dimensions must match its width and the cover aspect ratio: {url}')
        srcset[small_width] = url
    responsive = ', '.join(f'{url} {size}w' for size, url in sorted(srcset.items())) if variants else ''
    return image, width, height, responsive


@dataclass(frozen=True)
class Article:
    title: str
    subtitle: str
    slug: str
    translation_key: str
    language: str
    category: str
    tags: tuple
    excerpt: str
    seo_title: str
    meta_description: str
    cover_image: str
    cover_image_alt: str
    cover_image_caption: str
    og_image: str
    author: str
    reviewer: str
    published_at: str
    updated_at: str
    featured: bool
    homepage_featured: bool
    featured_order: int
    draft: bool
    related_articles: tuple
    references: tuple
    cover_width: int
    cover_height: int
    cover_srcset: str
    html: str
    headings: tuple
    reading_time: int
    small_thing: str
    product_cta: bool
    author_type: str
    og_image_alt: str
    app_store_url: str = ''
    track_app_store_slug: bool = False
    inline_app_store: bool = False
    card_image: tuple = ()
    keywords: str = ''
    toc_depth: int = 3
    cta_title: str = ''
    cta_copy: str = ''
    reference_intro: str = ''
    show_card_date: bool = False
    keep_together: tuple = ()

    @property
    def path(self):
        return f'{journal_url(self.language)}{self.slug}/'


def read_article(path, root):
    try:
        marker, frontmatter, source = path.read_text(encoding='utf-8-sig').split('---\n', 2)
        if marker or not source.strip():
            raise ValueError('Expected a JSON frontmatter block between --- lines, followed by Markdown')
        data = json.loads(frontmatter)
        if not isinstance(data, dict):
            raise ValueError('Frontmatter must be a JSON object')
        language = required_text(data, 'language')
        category = required_text(data, 'category')
        slug = slug_text(data, 'slug')
        if language not in LANGUAGES or category not in CATEGORIES or category == 'all':
            raise ValueError(f'Unknown language or article category: {language}, {category}')
        if slug in CATEGORIES or slug == 'page':
            raise ValueError(f'Article slug is reserved for Journal navigation: {slug}')
        draft = flag(data, 'draft', True)
        published_at = date_text(data, 'publishedAt')
        updated_at = date_text(data, 'updatedAt')
        if not draft and not published_at:
            raise ValueError('publishedAt is required for a public article')
        if updated_at and (not published_at or updated_at < published_at):
            raise ValueError('updatedAt requires a publishedAt on or before the update')
        tags = list_field(data, 'tags')
        if not all(isinstance(tag, str) and tag.strip() for tag in tags):
            raise ValueError('tags must contain non-empty text')
        related = list_field(data, 'relatedArticles')
        if not all(isinstance(key, str) and IDENTIFIER.fullmatch(key) for key in related):
            raise ValueError('relatedArticles must contain stable translation keys')
        cover_image, cover_width, cover_height, cover_srcset = cover_details(data, root)
        cover_alt = required_text(data, 'coverImageAlt')
        card_image = ()
        if card_url := optional_text(data, 'cardImage'):
            dimensions = image_dimensions(asset_path(root, card_url))
            if not dimensions or not all(dimensions):
                raise ValueError('Use WebP or PNG for cardImage')
            card_image = (card_url, *dimensions, required_text(data, 'cardImageAlt'))
        og_image = optional_text(data, 'ogImage') or cover_image
        asset_path(root, og_image)
        terms = list_field(data, 'keepTogether')
        if not all(isinstance(term, str) and term.strip() for term in terms):
            raise ValueError('keepTogether requires non-empty phrases')
        body, headings = markdown(source, language, root, numbered_references=flag(data, 'numberedReferences'),
                                  components=sound_components(root, language, product_url(language), slug))
        small_thing, callout_headings = markdown(optional_text(data, 'smallThing'), language, root)
        if callout_headings:
            raise ValueError('The smallThing callout does not accept headings')
        product_cta = flag(data, 'productCta')
        toc_depth = positive_int(data, 'tocDepth', 3)
        if toc_depth not in (2, 3):
            raise ValueError('tocDepth must be 2 or 3')
        inline_app_store = APP_STORE_MARKER in body
        if inline_app_store and (body.count(APP_STORE_MARKER) != 1 or not product_cta):
            raise ValueError('Use a single [!APPSTORE] marker in an article with productCta enabled')
        if APP_STORE_MARKER in small_thing:
            raise ValueError('Place [!APPSTORE] in the article body')
        author = required_text(data, 'author')
        default_type = 'Organization' if author in ('Little Elsewhere Journal', 'The Little Elsewhere Journal',
                                                    '别境手记', 'Jevai Works', '界外造物') else 'Person'
        author_type = required_text(data, 'authorType', default_type)
        if author_type not in ('Organization', 'Person'):
            raise ValueError('authorType must be Organization or Person')
        featured = flag(data, 'featured')
        return Article(
            title=required_text(data, 'title'), subtitle=required_text(data, 'subtitle'), slug=slug,
            translation_key=slug_text(data, 'translationKey'), language=language, category=category,
            tags=tuple(dict.fromkeys(tag.strip().lower() for tag in tags)), excerpt=required_text(data, 'excerpt'),
            seo_title=required_text(data, 'seoTitle'), meta_description=required_text(data, 'metaDescription'),
            cover_image=cover_image, cover_image_alt=cover_alt, cover_image_caption=optional_text(data, 'coverImageCaption'),
            og_image=og_image, author=author, reviewer=optional_text(data, 'reviewer'),
            published_at=published_at, updated_at=updated_at, featured=featured,
            homepage_featured=flag(data, 'homepageFeatured', featured),
            featured_order=positive_int(data, 'featuredOrder', 999), draft=draft,
            related_articles=tuple(dict.fromkeys(related)), references=references(data), cover_width=cover_width,
            cover_height=cover_height, cover_srcset=cover_srcset, html=body, headings=headings,
            reading_time=reading_minutes(source, language), small_thing=small_thing,
            product_cta=product_cta, author_type=author_type,
            og_image_alt=optional_text(data, 'ogImageAlt') or (cover_alt if og_image == cover_image else ''),
            app_store_url=article_app_store_url(data), inline_app_store=inline_app_store, card_image=card_image,
            track_app_store_slug=flag(data, 'trackAppStoreSlug'),
            keywords=optional_text(data, 'keywords'), toc_depth=toc_depth,
            cta_title=optional_text(data, 'productCtaTitle'), cta_copy=optional_text(data, 'productCtaCopy'),
            reference_intro=optional_text(data, 'referenceIntro'),
            show_card_date=flag(data, 'showCardDate'),
            keep_together=tuple(terms),
        )
    except ValueError as error:
        raise ValueError(f'{path.name}: {error}') from error


@dataclass(frozen=True)
class JournalPage:
    lang: str
    path: str
    title: str
    description: str
    image: str
    image_alt: str
    kind: str
    category: str
    journal_url: str
    product_url: str
    breadcrumbs: tuple
    category_links: tuple
    preview: bool
    indexable: bool
    articles: tuple = ()
    featured: Article | None = None
    article: Article | None = None
    related: tuple = ()
    page_number: int = 1
    page_total: int = 1
    previous_url: str | None = None
    next_url: str | None = None
    lang_urls: dict = field(default_factory=dict)
    alternates: dict = field(default_factory=dict)


class Journal:
    def __init__(self, root, preview=False):
        self.preview = preview
        sources = list((root / '.github/journal-content').glob('*.md'))
        if preview:
            sources.extend((root / '.journal-drafts').glob('*.md'))
        entries = [read_article(path, root) for path in sorted(sources)]
        self._validate(entries)
        self.articles = tuple(sorted((entry for entry in entries if preview or not entry.draft),
                                     key=lambda entry: (entry.published_at, entry.slug), reverse=True))
        self.translations = {(entry.language, entry.translation_key): entry for entry in self.articles}

    @staticmethod
    def _validate(entries):
        seen = {'slug': set(), 'translation_key': set(), 'seo_title': set(), 'meta_description': set()}
        keys = {entry.translation_key for entry in entries}
        for article in entries:
            for field_name, values in seen.items():
                if article.draft and field_name in ('seo_title', 'meta_description'):
                    continue
                pair = (article.language, getattr(article, field_name))
                if pair in values:
                    raise ValueError(f'Duplicate {field_name} for {article.language}: {pair[1]}')
                values.add(pair)
            if article.translation_key in article.related_articles:
                raise ValueError(f'{article.path} cannot link to itself in relatedArticles')
            missing = set(article.related_articles) - keys
            if missing:
                raise ValueError(f'{article.path} has unknown relatedArticles: {", ".join(sorted(missing))}')

    def featured(self, lang, limit=3, category='all', *, homepage=False):
        eligible = (article for article in self.articles if article.language == lang
                    and (article.homepage_featured if homepage else article.featured)
                    and (category == 'all' or article.category == category))
        return tuple(sorted(eligible, key=lambda article: article.featured_order))[:limit]

    def _related(self, article):
        candidates = (entry for entry in self.articles if entry.language == article.language and entry != article)
        explicit = {key: index for index, key in enumerate(article.related_articles)}
        return tuple(sorted(candidates, key=lambda entry: (
            explicit.get(entry.translation_key, len(explicit)),
            entry.category != article.category,
            -len(set(entry.tags) & set(article.tags)),
        )))[:3]

    def _listing_data(self, lang, category):
        featured = next(iter(self.featured(lang, 1, category)), None)
        stories = tuple(article for article in self.articles if article.language == lang and article != featured
                        and (category == 'all' or article.category == category))
        total = max(1, (len(stories) + PAGE_SIZE - 1) // PAGE_SIZE)
        return featured, stories, total

    @staticmethod
    def _alternates(urls):
        return urls | {'x-default': urls['zh-CN']} if len(urls) == 2 else {}

    @staticmethod
    def _common(lang):
        return dict(
            lang=lang, journal_url=journal_url(lang), product_url=product_url(lang),
            category_links=tuple((slug, labels[lang], category_url(lang, slug)) for slug, labels in CATEGORIES.items()),
        )

    def _listing_pages(self, lang):
        copy = SEO[lang]
        other_lang = 'en' if lang == 'zh-CN' else 'zh-CN'
        base_crumbs = ((copy['home'], product_url(lang)), (copy['nav'], journal_url(lang)))
        for category, labels in CATEGORIES.items():
            featured, stories, total = self._listing_data(lang, category)
            other_featured, other_stories, other_total = self._listing_data(other_lang, category)
            indexable = not self.preview and (category == 'all' or bool(stories or featured))
            has_other = category == 'all' or bool(other_stories or other_featured)
            category_crumbs = base_crumbs if category == 'all' else base_crumbs + ((labels[lang], category_url(lang, category)),)
            for number in range(1, total + 1):
                path = listing_url(lang, category, number)
                title = copy['title'] if category == 'all' else f'{labels[lang]} — {copy["name"]}'
                description = copy['description'] if category == 'all' else copy[category]
                breadcrumbs = category_crumbs
                if number > 1:
                    page_label = copy['page'].format(number)
                    title = f'{title} — {page_label}'
                    description += f' {page_label}.' if lang == 'en' else f' {page_label}。'
                    breadcrumbs += ((page_label, path),)
                lang_urls = {lang: path, other_lang: listing_url(other_lang, category, number if number <= other_total else 1)}
                equivalent = {lang: path, other_lang: lang_urls[other_lang]} if indexable and has_other and number <= other_total else {}
                yield JournalPage(
                    **self._common(lang), path=path, title=title, description=description, image=DEFAULT_IMAGE,
                    image_alt=copy['image_alt'], kind='listing', category=category, breadcrumbs=breadcrumbs,
                    preview=self.preview, indexable=indexable, articles=stories[(number - 1) * PAGE_SIZE:number * PAGE_SIZE],
                    featured=featured if number == 1 else None, page_number=number, page_total=total,
                    previous_url=listing_url(lang, category, number - 1) if number > 1 else None,
                    next_url=listing_url(lang, category, number + 1) if number < total else None,
                    lang_urls=lang_urls, alternates=self._alternates(equivalent),
                )

    def _article_page(self, article):
        lang = article.language
        copy = SEO[lang]
        other_lang = 'en' if lang == 'zh-CN' else 'zh-CN'
        translation = self.translations.get((other_lang, article.translation_key))
        lang_urls = {lang: article.path, other_lang: translation.path if translation else journal_url(other_lang)}
        return JournalPage(
            **self._common(lang), path=article.path, title=article.seo_title, description=article.meta_description,
            image=article.og_image, image_alt=article.og_image_alt, kind='article', category=article.category,
            breadcrumbs=((copy['home'], product_url(lang)), (copy['nav'], journal_url(lang)),
                         (CATEGORIES[article.category][lang], category_url(lang, article.category)), (article.title, article.path)),
            article=article, related=self._related(article), preview=self.preview, indexable=not self.preview,
            lang_urls=lang_urls, alternates=self._alternates(lang_urls) if translation and not self.preview else {},
        )

    def routes(self):
        return tuple(page for lang in LANGUAGES for page in self._listing_pages(lang)) + tuple(
            self._article_page(article) for article in self.articles)

    def sitemap(self):
        return tuple(page for page in self.routes() if page.indexable)

    @staticmethod
    def head(page, origin):
        return page_head(page, origin)


def structured_data(page, origin):
    if not page.article:
        name = SEO[page.lang]['name'] if page.category == 'all' else CATEGORIES[page.category][page.lang]
        return {
            '@context': 'https://schema.org', '@type': 'CollectionPage',
            'url': origin + page.path, 'name': name, 'inLanguage': page.lang,
        }
    article = page.article
    breadcrumb = {
        '@type': 'BreadcrumbList',
        'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': label, 'item': origin + path}
                            for i, (label, path) in enumerate(page.breadcrumbs, start=1)],
    }
    posting = {
        '@type': 'BlogPosting', 'mainEntityOfPage': origin + page.path, 'url': origin + page.path,
        'headline': article.title, 'description': article.subtitle, 'inLanguage': page.lang,
        'articleSection': CATEGORIES[article.category][page.lang], 'image': [origin + article.cover_image],
        'author': {'@type': article.author_type, 'name': article.author},
        'publisher': {'@type': 'Organization', 'name': 'Jevai Works', 'url': origin + '/',
                      'logo': {'@type': 'ImageObject', 'url': origin + PUBLISHER_LOGO}},
        'datePublished': article.published_at, 'dateModified': article.updated_at or article.published_at,
    }
    if article.keywords:
        posting['keywords'] = article.keywords
    return {'@context': 'https://schema.org', '@graph': [posting, breadcrumb]}


def page_head(page, origin):
    url = origin + page.path
    locale = 'zh_CN' if page.lang == 'zh-CN' else 'en_US'
    title, description = escape(page.title), escape(page.description)
    image = escape(origin + page.image)
    raw_url = escape(url)
    elements = [f'<title>{title}</title>', f'<meta name="description" content="{description}">']
    if not page.preview:
        elements.append(f'<link rel="canonical" href="{raw_url}">')
    if not page.indexable:
        follow = 'nofollow' if page.preview else 'follow'
        elements.append(f'<meta name="robots" content="noindex,{follow}">')
    for lang, path in page.alternates.items():
        elements.append(f'<link rel="alternate" hreflang="{lang}" href="{escape(origin + path)}">')
    page_type = 'article' if page.article else 'website'
    elements.extend(f'<meta property="og:{key}" content="{value}">' for key, value in (
        ('site_name', escape(SEO[page.lang]['name'])), ('type', page_type), ('title', title),
        ('description', description), ('url', raw_url), ('locale', locale), ('image', image),
    ))
    elements.extend(f'<meta name="twitter:{key}" content="{value}">' for key, value in (
        ('card', 'summary_large_image'), ('title', title), ('description', description), ('image', image),
    ))
    if page.image_alt:
        alt = escape(page.image_alt)
        elements.extend((f'<meta property="og:image:alt" content="{alt}">', f'<meta name="twitter:image:alt" content="{alt}">'))
    other_lang = 'en' if page.lang == 'zh-CN' else 'zh-CN'
    if other_lang in page.alternates:
        other_locale = 'en_US' if other_lang == 'en' else 'zh_CN'
        elements.append(f'<meta property="og:locale:alternate" content="{other_locale}">')
    if page.article and page.indexable:
        article = page.article
        elements.extend((
            f'<meta property="article:published_time" content="{article.published_at}">',
            f'<meta property="article:modified_time" content="{article.updated_at or article.published_at}">',
            f'<meta property="article:section" content="{escape(CATEGORIES[article.category][page.lang])}">',
        ))
    if page.indexable:
        json_ld = json.dumps(structured_data(page, origin), ensure_ascii=False).replace('<', '\\u003c')
        elements.append(f'<script type="application/ld+json">{json_ld}</script>')
    return '\n'.join(elements)
