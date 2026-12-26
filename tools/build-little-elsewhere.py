"""Generate Little Elsewhere's static pages. Run from any directory.
No runtime dependencies. Legal renderer covers the Markdown used by the V3.2 sources.
"""
import argparse
from pathlib import Path
from html import escape
import json
import re
import sys
sys.dont_write_bytecode = True
from little_elsewhere_journal import APP_STORE_URL
from little_elsewhere_landing import landing_content, TEXT
from little_elsewhere_support import SUPPORT, support_content

ROOT = Path(__file__).resolve().parents[1]
BASE = '/little-elsewhere/'
ASSET = '/assets/little-elsewhere/redesign/'
ORIGIN = 'https://jevaiworks.com'
PALE_BLUE_THEME_COLOR = '#f4fbff'
ASSET_SIZES = {'catch-cn': (600, 1300), 'catch-en': (600, 1300), 'icon': (600, 600), 'lake-800': (800, 290), 'lake': (1600, 580), 'moon-800': (800, 369), 'moon': (1600, 738), 'music-800': (800, 369), 'music': (1600, 738), 'prefocus-cn': (600, 1300), 'prefocus-en': (600, 1300), 'rainbow-800': (800, 369), 'rainbow': (1600, 738), 'underwater-800': (800, 290), 'underwater': (1600, 580), 'waterfall-800': (800, 369), 'waterfall': (1600, 738)}
ASSET_SIZES.update({'lake-wide': (2083, 755), 'underwater-wide': (2083, 755), 'waterfall-wide': (2200, 1015)})
ASSET_SIZES.update({'collection-cn': (1500, 1106), 'collection-en': (1500, 1088), 'map': (400, 867), 'hero-focus': (1400, 646), 'hero-banner-frame': (1516, 736), 'focus-session-rainbow': (1517, 736)})
ASSET_SIZES.update({'home-cn': (403, 831), 'home-en': (404, 831)})
ASSET_SIZES.update({'pre-cn': (403, 831), 'pre-en': (403, 831), 'fish-cn': (800, 1651), 'fish-en': (800, 1650)})
APP_STORE_BADGE = '/assets/little-elsewhere/app-store-badge.svg'
GOOGLE_TAG = '''
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-212DEYMSND"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-212DEYMSND', {
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });
</script>
'''
COPY = {
'zh-CN': dict(name='别境', explore='探索别境', title='专注一会儿，<br>去湖边钓条鱼。', desc='一款把专注变成钓鱼时光的温柔计时器。', support='设定时间，让风景与声音陪你专注。<br>完成之后，钓起一份属于自己的小惊喜。', status='iOS 内测 · 通过 TestFlight', caption='把喧嚣留在岸上。', caption2='湖水、小舟，和属于你的时间。', how='一段专注，<br>三点小小的快乐。', howdesc='不用急着做更多。<br>从给眼前的事留一点时间开始。', steps=[('设定专注时间','选好时长，写下此刻想做的事。'),('沉浸湖畔时光','让小舟停在水面，让思绪回到眼前。'),('钓起意外惊喜','完成专注，看看这次遇见了谁。')], world='一点风景，<br>一点声音，<br>一点发现。', worlddesc='在瀑布边听水声，在月光下坐一会儿。换一处风景，也给日常换一种心情。', rainbow='雨过天晴，等一道彩虹。', moon='夜深了，还有月亮作伴。', more='不止是计时，<br>也是自己的小天地。', moredesc='让每次专注，都多一点值得期待的事。', features=[('听见喜欢的安静','背景音乐与自然环境音，陪你慢慢进入状态。'),('留下小小的收获','收集遇见的鱼和物品，记住一段湖畔时光。')], final='给自己一小段别处的时间。', faq='如何加入内测？', instructions='在 iPhone 上安装 Apple 的 <a href="https://apps.apple.com/app/testflight/id899247664">TestFlight</a>，再打开本页的内测邀请，在 TestFlight 中接受邀请并安装别境。', help='若暂时无法加入，请查看邀请页的名额和设备要求。可通过 TestFlight 发送 Beta 版反馈，或联系 <a href="mailto:hello@jevaiworks.com">hello@jevaiworks.com</a>。', privacy='隐私政策', terms='用户服务协议', contact='联系', credit='界外造物出品', back='← 返回别境', skip='跳至主要内容'),
'en': dict(name='Little Elsewhere', explore='Explore', title='A little focus.<br>A little fishing.', desc='A cozy focus timer that turns quiet moments into little discoveries.', support='Set a timer, settle by the water,<br>and see what you catch along the way.', status='iOS beta · via TestFlight', caption='Leave the noise on the shore.', caption2='A lake, a little boat, a moment for yourself.', how='A little time.<br>Three little joys.', howdesc='Make a little room for the thing in front of you. The lake will keep you company.', steps=[('Set a focus timer','Choose a little time for what matters to you.'),('Focus by the water','Let the scenery and sounds help you settle in.'),('Catch little surprises','Finish your session. See who comes along.')], world='A little scenery.<br>A little sound.<br>A little discovery.', worlddesc='Listen to a waterfall. Sit beneath the moon. A change of scenery for an ordinary day.', rainbow='A little rainbow after the rain.', moon='A quiet evening, with the moon for company.', more='More than a timer.<br>A little world of your own.', moredesc='Something to look forward to, each time you focus.', features=[('Find your quiet','Gentle music and natural ambience help you ease into the moment.'),('Keep a little discovery','Collect fish and little finds to remember your time by the water.')], final='Find your little elsewhere.', faq='How do I join the beta?', instructions='On your iPhone, install Apple’s <a href="https://apps.apple.com/app/testflight/id899247664">TestFlight</a>, then open the beta invitation on this page. Accept the invitation and install Little Elsewhere in TestFlight.', help='If you can’t join, check availability and device requirements on the invitation page. Send Beta Feedback through TestFlight or email <a href="mailto:hello@jevaiworks.com">hello@jevaiworks.com</a>.', privacy='Privacy Policy', terms='Terms of Service', contact='Contact', credit='A Jevai Works creation', back='← Back to Little Elsewhere', skip='Skip to content')}

def journal_google_tag(journal_path):
    consent = dict(analytics_storage='denied', ad_storage='denied', ad_user_data='denied',
                   ad_personalization='denied')
    # Group editorial analytics at the locale's Journal index and avoid persistent analytics IDs.
    config = dict(allow_google_signals=False, allow_ad_personalization_signals=False,
                  page_location=ORIGIN + journal_path, page_referrer=ORIGIN + '/',
                  page_title='Little Elsewhere Journal', ignore_referrer=True)
    return f'''
<!-- Google tag (gtag.js) -->
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('consent', 'default', {json.dumps(consent)});
  gtag('set', 'ads_data_redaction', true);
  gtag('js', new Date());
  gtag('config', 'G-212DEYMSND', {json.dumps(config)});
</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-212DEYMSND"></script>
'''


def image(slug,alt,lazy=True,cls=''):
    p=ROOT/ASSET.lstrip('/')/(slug+'.webp')
    w,h=ASSET_SIZES[slug]
    small = '-1000' if (p.parent/(slug+'-1000.webp')).exists() else '-800'
    small_width = 1000 if small == '-1000' else 800
    responsive=f' srcset="{ASSET}{slug}{small}.webp {small_width}w, {ASSET}{slug}.webp {w}w" sizes="100vw"' if (p.parent/(slug+small+'.webp')).exists() else ''
    return f'<img class="{cls}" src="{ASSET}{slug}.webp"{responsive} width="{w}" height="{h}" alt="{escape(alt)}" '+('loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"')+'>'

def app_store_badge(lang, placement='', *, destination=APP_STORE_URL, article_slug=''):
    alt = '在 App Store 下载别境' if lang == 'zh-CN' else 'Download Little Elsewhere on the App Store'
    analytics = (f' data-journal-event="journal_app_store_clicked" data-cta-placement="{placement}"'
                 if placement else '')
    if article_slug:
        analytics += f' data-article-slug="{escape(article_slug)}"'
    return (f'<a class="app-store-badge" href="{escape(destination)}"{analytics}>'
            f'<img src="{APP_STORE_BADGE}" width="126" height="42" alt="{alt}"></a>')


def route(lang,kind=''): return BASE+('en/' if lang=='en' else '')+kind+('/' if kind else '')


def journal_link(lang, current=''):
    label = '手记' if lang == 'zh-CN' else 'Journal'
    active = f' aria-current="{current}"' if current else ''
    return f'<a class="journal-nav-link" href="{route(lang)}journal/"{active}>{label}</a>'


def site_header(lang, language_urls, links, cta=''):
    c = COPY[lang]
    langs = ''.join(
        f'<a href="{escape(language_urls[locale])}" lang="{locale}" hreflang="{locale}"'
        + (' aria-current="page"' if locale == lang else '') + f'>{label}</a>'
        + ('<span aria-hidden="true">/</span>' if locale == 'zh-CN' else '')
        for locale, label in [('zh-CN', '中'), ('en', 'EN')]
    )
    return f'''<a class="skip" href="#main">{c['skip']}</a><header class="header wrap"><a class="brand" href="{route(lang)}"><img src="{ASSET}icon.webp" width="42" height="42" alt=""><span>{c['name']}</span></a><nav aria-label="{'主导航' if lang=='zh-CN' else 'Main navigation'}">{links}<div class="languages" role="group" aria-label="{'语言' if lang=='zh-CN' else 'Language'}">{langs}</div>{cta}</nav></header>'''


def site_footer(lang, kind=''):
    c=COPY[lang] | {'support': SUPPORT[lang]['title']}
    terms = 'Terms of Use' if kind == 'terms' and lang == 'en' else c['terms']
    footer_contact = f'{route(lang, "support")}#contact' if kind and kind != 'support' else '#contact'
    support_label = c['support'] if kind else ('支持' if lang == 'zh-CN' else 'Support')
    copyright_name = 'Jevai Works' if lang == 'en' and kind in ('', 'journal') else '界外造物创意科技（青岛）有限公司'
    return f'''<footer class="footer wrap"><div class="footer-top"><a href="{route(lang)}">Little Elsewhere</a><nav aria-label="{'页脚导航' if lang=='zh-CN' else 'Footer navigation'}">{journal_link(lang)}<a href="{route(lang,'privacy')}">{c['privacy']}</a><a href="{route(lang,'terms')}">{terms}</a><a href="{route(lang,'support')}"{' aria-current="page"' if kind=='support' else ''}>{support_label}</a><a href="{footer_contact}">{c['contact']}</a></nav></div><div class="footer-bottom"><a class="footer-credit" href="/">{c['credit']}</a><p>© 2026 {copyright_name}</p></div></footer>'''


def home_links(lang, journal_current='', contact='#contact'):
    home = '首页' if lang == 'zh-CN' else 'Home'
    active = '' if journal_current else ' aria-current="page"'
    return (f'<a href="{route(lang)}"{active}>{home}</a>{journal_link(lang, journal_current)}'
            f'<a href="{contact}">{COPY[lang]["contact"]}</a>')


def shell(lang,body,kind='',description=None,preview=False):
    c=COPY[lang] | {'support': SUPPORT[lang]['title']}
    if kind == 'terms' and lang == 'en':
        c['terms'] = 'Terms of Use'
    title=TEXT[lang]['seoTitle'] if not kind else c[kind]+' — Little Elsewhere'
    description=description or c['desc']; url=route(lang,kind)
    theme_color = '#f1f9fc' if not kind else PALE_BLUE_THEME_COLOR
    landing_assets = (f'<link rel="stylesheet" href="{BASE}typography.css">'
                      f'<link rel="stylesheet" href="{BASE}landing-v4.css?v=5">'
                      f'<link rel="stylesheet" href="{BASE}journal.css?v=6">'
                      f'<script defer src="{BASE}journal.js?v=3"></script>') if not kind else ''
    image_alt = '别境湖畔风景' if lang == 'zh-CN' else 'A peaceful lake in Little Elsewhere'
    twitter = ''
    if not kind:
        twitter = (f'<meta name="twitter:card" content="summary_large_image">'
                   f'<meta name="twitter:title" content="{escape(title)}">'
                   f'<meta name="twitter:description" content="{escape(description)}">'
                   f'<meta name="twitter:image" content="{ORIGIN+ASSET}lake.webp">'
                   f'<meta name="twitter:image:alt" content="{escape(image_alt)}">')
    tag = '<meta name="robots" content="noindex, nofollow">' if preview else GOOGLE_TAG
    body_class = ' class="landing-page" data-journal-page="homepage"' if not kind else ' class="legal-page"'
    if kind:
        nav_links = f'<a class="explore" href="{route(lang)}#explore">{c["explore"]}</a>{journal_link(lang)}'
        nav_cta = app_store_badge(lang)
    else:
        nav_links = home_links(lang)
        nav_cta = ''
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">{tag}<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="{theme_color}"><title>{escape(title)}</title><meta name="description" content="{escape(description)}"><link rel="canonical" href="{ORIGIN+url}"><link rel="alternate" hreflang="zh-CN" href="{ORIGIN+route('zh-CN',kind)}"><link rel="alternate" hreflang="en" href="{ORIGIN+route('en',kind)}"><link rel="alternate" hreflang="x-default" href="{ORIGIN+route('zh-CN',kind)}"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{ORIGIN+url}"><meta property="og:locale" content="{'zh_CN' if lang=='zh-CN' else 'en_US'}"><meta property="og:image" content="{ORIGIN+ASSET}lake.webp"><meta property="og:image:alt" content="{escape(image_alt)}">{twitter}<link rel="icon" href="{ASSET}icon.webp"><link rel="stylesheet" href="{BASE}product.css"><script defer src="{BASE}product.js"></script>{landing_assets}</head><body{body_class}>
{site_header(lang, {locale: route(locale,kind) for locale in COPY}, nav_links, nav_cta)}
{body}
{site_footer(lang,kind)}</body></html>'''

def landing(lang, editorial, preview=False):
    badge = lambda placement: app_store_badge(lang, placement)
    body = '\n'.join(line.rstrip() for line in landing_content(lang, image, badge, editorial).splitlines())
    description = TEXT[lang]['metaDescription']
    return shell(lang, body, description=description, preview=preview)


def journal_shell(journal, page):
    from little_elsewhere_journal_views import render_article, render_listing

    lang = page.lang
    lang_root = route(lang)
    current = 'page' if page.path == f'{lang_root}journal/' else 'location'
    header = site_header(lang, page.lang_urls, home_links(lang, current, f'{lang_root}#contact'))
    style_version = '8'
    script_version = '3'
    sound_styles = sound_script = ''
    if page.article:
        article = page.article
        store = {'destination': article.app_store_url or APP_STORE_URL}
        if article.track_app_store_slug:
            store['article_slug'] = article.slug
            script_version = '4'
        placement = 'article_footer' if article.inline_app_store else 'article_inline'
        badge = app_store_badge(lang, placement, **store) if article.product_cta else ''
        inline_badge = (app_store_badge(lang, 'article_inline', **store)
                        if article.inline_app_store else '')
        main = render_article(page, badge, inline_app_store=inline_badge)
        if article.updated_at:
            style_version += f'-{article.updated_at}'
        if 'class="je-screenshot-gallery"' in article.html:
            style_version += '-gallery2'
        if 'class="je-bibliography"' in article.html:
            style_version += '-references'
        if any(marker in article.html for marker in ('data-noise-player', 'je-spectrum', 'je-reading-break')):
            sound_styles = f'<link rel="stylesheet" href="{BASE}journal-sound.css">\n'
            script_version = '5'
        if 'data-noise-player' in article.html:
            sound_script = f'<script defer src="{BASE}noise-player.js"></script>\n'
    else:
        main = render_listing(page)
    if 'class="je-term"' in main:
        style_version += '-terms'
    main = '\n'.join(line.rstrip() for line in main.split('\n'))
    page_type = 'article' if page.article else ('journal' if page.category == 'all' else 'category')
    tag = '' if page.preview else journal_google_tag(page.journal_url)
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="{PALE_BLUE_THEME_COLOR}">
{journal.head(page, ORIGIN)}
<link rel="icon" href="{ASSET}icon.webp">
<link rel="stylesheet" href="{BASE}product.css?v=2">
<link rel="stylesheet" href="{BASE}typography.css">
<link rel="stylesheet" href="{BASE}journal.css?v={style_version}">
{sound_styles}{tag}<script defer src="{BASE}journal.js?v={script_version}"></script>
{sound_script}</head><body class="journal-page" data-journal-page="{page_type}">
{header}
{main}
{site_footer(lang, 'journal')}
</body></html>
'''


def write_journal(journal, output):
    from little_elsewhere_journal_views import homepage_section

    # Render before changing any files, so a broken source leaves the previous site intact.
    pages = {
        output / page.path.strip('/') / 'index.html': journal_shell(journal, page)
        for page in journal.routes()
    }
    for lang in COPY:
        lang_root = route(lang)
        journal_url = f'{lang_root}journal/'
        editorial = homepage_section(lang, journal.featured(lang, homepage=True), journal_url)
        pages[output / lang_root.strip('/') / 'index.html'] = landing(lang, editorial, journal.preview)
    for path, document in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(document, encoding='utf-8')
    for lang in COPY:
        folder = output / route(lang).strip('/') / 'journal'
        for stale in folder.rglob('index.html'):
            if stale not in pages and '<body class="journal-page"' in stale.read_text(encoding='utf-8'):
                stale.unlink()


def update_sitemap(journal, path):
    source = path.read_text(encoding='utf-8')
    start, end = '  <!-- Little Elsewhere Journal -->', '  <!-- /Little Elsewhere Journal -->'
    entries = [start]
    for page in journal.sitemap():
        lastmod = ''
        if page.article:
            date = page.article.updated_at or page.article.published_at
            lastmod = f'<lastmod>{date}</lastmod>'
        entries.append(f'  <url><loc>{ORIGIN}{page.path}</loc>{lastmod}</url>')
    block = '\n'.join([*entries, end])
    if start in source:
        before, old = source.split(start, 1)
        _, after = old.split(end, 1)
        sitemap = before + block + after
    else:
        sitemap = source.replace('</urlset>', f'{block}\n</urlset>')
    path.write_text(sitemap, encoding='utf-8')


def inline(s):
    s=escape(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\[([^\]]+)\]\(((?:https?://|mailto:)[^\s<|)]+)\)|(https?://[^\s<|]+)',lambda m:f'<a href="{m[2] or m[3]}">{m[1] or m[3]}</a>',s)
    return s

def markdown(source, lang='zh-CN'):
    lines=source.splitlines(); out=[]; i=0
    while i<len(lines):
        s=lines[i]
        if not s.strip(): i+=1; continue
        if s.startswith('#'):
            m=re.match(r'(#{1,6}) (.*)',s); level=len(m[1]); out.append(f'<h{level}>{inline(m[2])}</h{level}>'); i+=1
        elif s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=lines[i].strip('|').split('|'); i+=1
                if all(re.fullmatch(r'[:\- ]+',x) for x in cells): continue
                tag='th' if not rows else 'td'; rows.append('<tr>'+''.join(f'<{tag}>{inline(x.strip())}</{tag}>' for x in cells)+'</tr>')
            label = '政策信息表' if lang == 'zh-CN' else 'Policy information table'
            out.append(f'<div class="table-scroll" tabindex="0" role="region" aria-label="{label}"><table><thead>'+rows[0]+'</thead><tbody>'+''.join(rows[1:])+'</tbody></table></div>')
        elif re.match(r'(- |\d+\. )',s):
            ordered=s[0].isdigit(); tag='ol' if ordered else 'ul'; items=[]
            while i<len(lines) and re.match(r'(- |\d+\. )',lines[i]):
                items.append('<li>'+inline(re.sub(r'^(- |\d+\. )','',lines[i]))+'</li>'); i+=1
            out.append(f'<{tag}>'+''.join(items)+f'</{tag}>')
        else:
            parts=[]
            while i<len(lines) and lines[i].strip():
                parts.append(inline(lines[i].rstrip())+('<br>' if lines[i].endswith('  ') else '')); i+=1
            out.append('<p>'+''.join(parts)+'</p>')
    return '\n'.join(out)

LEGAL_SOURCES = {
    'zh-CN': {
        'privacy': 'privacy.zh-CN.2026-11-09.md',
        'terms': 'terms.zh-CN.2026-11-09.md',
    },
    'en': {
        'privacy': 'privacy.en.2026-11-09.md',
        'terms': 'terms.en.2026-11-09.md',
    },
}


def generate():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--journal-preview', action='store_true',
                        help='Generate draft review pages only under .preview/journal-site')
    args = parser.parse_args()
    from little_elsewhere_journal import Journal

    try:
        journal = Journal(ROOT, preview=args.journal_preview)
    except ValueError as error:
        parser.exit(1, f'Journal content error: {error}\n')
    if args.journal_preview:
        write_journal(journal, ROOT / '.preview' / 'journal-site')
        return

    write_journal(journal, ROOT)
    update_sitemap(journal, ROOT / 'sitemap.xml')
    for lang in COPY:
        support_folder=ROOT/route(lang,'support').strip('/')
        support_folder.mkdir(parents=True,exist_ok=True)
        support_body=support_content(lang, route(lang), COPY[lang]['back'])
        (support_folder/'index.html').write_text(shell(lang,support_body,'support',SUPPORT[lang]['intro']),encoding='utf-8')
        for kind,filename in LEGAL_SOURCES[lang].items():
            c=COPY[lang]
            source=(ROOT/'little-elsewhere/legal-source'/filename).read_text(encoding='utf-8-sig')
            if kind == 'terms':
                if lang == 'zh-CN':
                    notice = f'<a href="{route("en", kind)}" lang="en" hreflang="en">Read in English</a>'
                    description = '别境用户服务协议。'
                else:
                    notice = f'<a href="{route("zh-CN", kind)}" lang="zh-CN" hreflang="zh-CN">阅读中文版</a>'
                    description = 'Terms of Use for Little Elsewhere.'
                notice = f'<aside class="notice">{notice}</aside>'
            else:
                other_lang = 'en' if lang == 'zh-CN' else 'zh-CN'
                alternate_url = ORIGIN + route(other_lang, kind)
                source = re.sub(rf'^\[[^\]\n]+\]\({re.escape(alternate_url)}\)\n\n', '', source, flags=re.M)
                notice = ''
                description = '别境隐私政策。' if lang == 'zh-CN' else 'Privacy Policy for Little Elsewhere.'
            content=f'{notice}<article data-legal-source="{filename}">{markdown(source, lang)}</article>'
            body=f'<main id="main" class="legal wrap "><a class="back" href="{route(lang)}">{c["back"]}</a>{content}</main>'
            p=ROOT/route(lang,kind).strip('/'); p.mkdir(parents=True,exist_ok=True)
            (p/'index.html').write_text(shell(lang,body,kind,description),encoding='utf-8')
if __name__=='__main__': generate()
