"""Small, escaped Markdown subset for dependency-free editorial rendering."""

from html import escape, unescape
from math import ceil
from pathlib import Path
import re
from urllib.parse import urlsplit


HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
LIST_ITEM = re.compile(r"^([-*]|\d+\.)\s+(.+)$")
DESTINATION = r"(?:[^\s()]|\([^\s()]*\))+"
LINK = rf"\[([^\]\n]+)\]\(({DESTINATION})\)"
IMAGE = re.compile(rf'!\[([^\]\n]*)\]\(({DESTINATION})(?: "([^"\n]+)")?\)')
INLINE = re.compile(rf"{LINK}|\*\*(.+?)\*\*|\*(.+?)\*|`([^`]+)`")
TABLE_DIVIDER = re.compile(r":?-{3,}:?")
APP_PICK = re.compile(r"(?:!\[\]\((/assets/[^\s)]+)\) )?\[([^\]]+)\]\(#([\w-]+)\) — (.+)")
APP_STORE_MARKER = '<!-- journal-inline-app-store -->'
HAN = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f]')


def safe_url(url):
    if any(c.isspace() or ord(c) < 32 or c == '\\' for c in url):
        return False
    parsed = urlsplit(url)
    if parsed.scheme in ('https', 'http'):
        return bool(parsed.hostname and not parsed.username and not parsed.password)
    if parsed.scheme == 'mailto':
        return bool(parsed.path)
    return not parsed.netloc and not parsed.scheme and (
        url.startswith(('/', '#')) and not url.startswith('//')
    )


def inline(text):
    html = []
    cursor = 0
    for match in INLINE.finditer(text):
        html.append(escape(text[cursor:match.start()]))
        label, url, bold, emphasis, code = match.groups()
        if url is not None:
            if not safe_url(url):
                raise ValueError(f'Unsupported link destination: {url}')
            html.append(f'<a href="{escape(url)}">{inline(label)}</a>')
        elif bold is not None:
            html.append(f'<strong>{inline(bold)}</strong>')
        elif emphasis is not None:
            html.append(f'<em>{inline(emphasis)}</em>')
        else:
            html.append(f'<code>{escape(code)}</code>')
        cursor = match.end()
    html.append(escape(text[cursor:]))
    return ''.join(html)


def asset_path(root, url):
    relative = Path(url.lstrip('/'))
    if (not re.fullmatch(r'/assets/[a-zA-Z0-9./_-]+', url)
            or any(part.startswith('.') for part in relative.parts)):
        raise ValueError(f'Image URL must be a local /assets/ path: {url}')
    asset_root = (root / 'assets').resolve()
    full_path = (root / relative).resolve()
    if not full_path.is_relative_to(asset_root) or not full_path.is_file():
        raise ValueError(f'Missing local image: {url}')
    return full_path


def image_dimensions(path):
    with path.open('rb') as file:
        header = file.read(32)
    if header.startswith(b'\x89PNG\r\n\x1a\n') and header[12:16] == b'IHDR':
        return tuple(int.from_bytes(header[i:i+4], 'big') for i in (16, 20))
    if header.startswith(b'RIFF') and header[8:12] == b'WEBP':
        if header[12:16] == b'VP8X':
            return tuple(1 + int.from_bytes(header[i:i+3], 'little') for i in (24, 27))
        if header[12:16] == b'VP8L' and header[20:21] == b'\x2f':
            size = int.from_bytes(header[21:25], 'little')
            return (size & 0x3fff) + 1, ((size >> 14) & 0x3fff) + 1
        if header[12:16] == b'VP8 ' and header[23:26] == b'\x9d\x01\x2a':
            return tuple(int.from_bytes(header[i:i+2], 'little') & 0x3fff for i in (26, 28))
    return None


def table_cells(line):
    return [cell.strip().replace(r'\|', '|') for cell in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def app_icon(url, root, *, css_class='', alt='', size=40):
    asset_path(root, url)
    css = f' class="{css_class}"' if css_class else ''
    return (f'<img{css} src="{escape(url)}" alt="{escape(alt)}" '
            f'width="{size}" height="{size}" loading="lazy" decoding="async">')


def table_cell(cell, root, *, row_header=False):
    opening, closing = ('<th scope="row">', '</th>') if row_header else ('<td>', '</td>')
    icon = IMAGE.match(cell)
    if not icon:
        return opening + inline(cell) + closing

    alt, url, _ = icon.groups()
    label = inline(cell[icon.end():].lstrip())
    return opening + app_icon(url, root, css_class='je-table-icon', alt=alt) + label + closing


def image_figure(image, root, *, zoomable=False):
    alt, url, caption = image.groups()
    dimensions = image_dimensions(asset_path(root, url))
    if not dimensions or not all(dimensions):
        raise ValueError(f'Use WebP or PNG for Markdown images with intrinsic dimensions: {url}')
    width, height = dimensions
    caption_html = f'<figcaption>{inline(caption)}</figcaption>' if caption else ''
    portrait = ' class="je-portrait-figure"' if height > width else ''
    img = (f'<img src="{escape(url)}" alt="{escape(alt)}" '
           f'width="{width}" height="{height}" loading="lazy" decoding="async">')
    if zoomable:
        img = f'<a href="{escape(url)}">{img}</a>'
    return f'<figure{portrait}>{img}{caption_html}</figure>'


def numbered_bibliography(source):
    """Keep a final Markdown reference list intact and give each entry a stable target."""
    body, _, bibliography = source.rstrip().rpartition('\n\n')
    entries = []
    for number, line in enumerate(bibliography.splitlines(), 1):
        item = LIST_ITEM.fullmatch(line)
        if not item or item[1] != f'{number}.':
            raise ValueError('End the article with consecutively numbered references starting at 1')
        entries.append(f'<li id="ref-{number}" tabindex="-1">{inline(item[2])}</li>')
    return body, entries


def paragraph_html(text, references):
    citation = re.search(r'\[(\d+(?:, \d+)*)\]$', text) if references else None
    if not citation:
        return inline(text)
    numbers = citation[1].split(', ')
    if any(not 1 <= int(n) <= len(references) for n in numbers):
        raise ValueError(f'Unknown reference in {citation[0]}')
    links = ', '.join(f'<a href="#ref-{int(n)}">{n}</a>' for n in numbers)
    return inline(text[:citation.start()]) + f'<span class="je-citation">[{links}]</span>'


def markdown(source, lang, root, *, numbered_references=False, components=None):
    results = []
    components = components or {}
    headings = []
    anchor_ids = set()
    pick_targets = set()
    references = []
    if numbered_references:
        source, references = numbered_bibliography(source)
    lines = source.splitlines()
    index = 0

    def table_start(position):
        return (position + 1 < len(lines) and lines[position].lstrip().startswith('|')
                and all(TABLE_DIVIDER.fullmatch(cell) for cell in table_cells(lines[position + 1])))

    def starts_block(position):
        line = lines[position].strip()
        return (HEADING.fullmatch(line) or LIST_ITEM.fullmatch(line) or line.startswith('>')
                or IMAGE.fullmatch(line) or line in ('[!APPSTORE]', '---') or line in components or table_start(position))

    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if heading := HEADING.fullmatch(line):
            level = len(heading[1])
            if level not in (2, 3):
                raise ValueError('Use ## and ### body headings. The template supplies the article title.')
            if level == 3 and not headings:
                raise ValueError('Start article sections at ## before adding ### subheadings.')
            content = heading[2]
            heading_icon = IMAGE.match(content)
            icon = ''
            if heading_icon:
                alt, url, _ = heading_icon.groups()
                icon = app_icon(url, root, css_class='je-heading-icon', alt=alt, size=44)
                content = content[heading_icon.end():].lstrip()
            rendered = inline(content)
            title = unescape(re.sub(r'<[^>]+>', '', rendered))
            base = 'section-' + (re.sub(r'[\W_]+', '-', title.lower()).strip('-') or str(len(headings) + 1))
            identifier = base
            suffix = 2
            while identifier in anchor_ids:
                identifier = f'{base}-{suffix}'
                suffix += 1
            anchor_ids.add(identifier)
            headings.append((level, identifier, title))
            results.append(f'<h{level} id="{escape(identifier)}" tabindex="-1">{icon}{rendered}</h{level}>')
            index += 1
        elif image := IMAGE.fullmatch(line):
            images = [image]
            index += 1
            while index < len(lines) and (image := IMAGE.fullmatch(lines[index].strip())):
                images.append(image)
                index += 1
            figures = [image_figure(item, root, zoomable=len(images) > 1) for item in images]
            results.append(figures[0] if len(figures) == 1 else
                           '<div class="je-screenshot-gallery">' + ''.join(figures) + '</div>')
        elif line in components:
            results.append(components[line]())
            index += 1
        elif line == '---':
            results.append('<hr>')
            index += 1
        elif line == '[!APPSTORE]':
            results.append(APP_STORE_MARKER)
            index += 1
        elif table_start(index):
            columns = table_cells(line)
            index += 2
            header = ''.join(f'<th scope="col">{inline(cell)}</th>' for cell in columns)
            body = []
            while index < len(lines) and lines[index].lstrip().startswith('|'):
                cells = table_cells(lines[index])
                if len(cells) != len(columns):
                    raise ValueError('Each table row must contain the same number of cells as its header.')
                body.append('<tr>' + ''.join(table_cell(cell, root, row_header=(column == 0))
                                             for column, cell in enumerate(cells)) + '</tr>')
                index += 1
            label = '文章内表格' if lang == 'zh-CN' else 'Article table'
            name = f'aria-labelledby="{escape(headings[-1][1])}"' if headings else f'aria-label="{label}"'
            wide = ' je-wide-table' if len(columns) >= 4 else ''
            if wide:
                hint = '横向滚动查看更多列。' if lang == 'zh-CN' else 'Scroll across to see more columns.'
                results.append(f'<p class="je-table-hint">{hint}</p>')
            results.append(f'<div class="table-scroll journal-table-scroll{wide}" role="region" tabindex="0" '
                           f'{name}><table {name}><thead><tr>{header}</tr></thead><tbody>'
                           + ''.join(body) + '</tbody></table></div>')
        elif item := LIST_ITEM.fullmatch(line):
            ordered = item[1].endswith('.')
            tag = 'ol' if ordered else 'ul'
            start = int(item[1][:-1]) if ordered else 1
            start_attr = f' start="{start}"' if start != 1 else ''
            items = []
            while index < len(lines) and (item := LIST_ITEM.fullmatch(lines[index].strip())):
                if item[1].endswith('.') != ordered:
                    break
                items.append(item[2])
                index += 1
            picks = [APP_PICK.fullmatch(item) for item in items] if not ordered else []
            if picks and all(picks):
                pick_items = []
                for pick in picks:
                    icon, label, target, description = pick.groups()
                    pick_targets.add(target)
                    pick_items.append(
                        f'<li><a href="#{escape(target)}">{app_icon(icon, root, size=44) if icon else ""}'
                        f'<span><strong>{escape(label)}</strong><span>{escape(description)}</span></span></a></li>'
                    )
                results.append('<ul class="je-app-picks" role="list">' + ''.join(pick_items) + '</ul>')
            else:
                results.append(f'<{tag}{start_attr}>' + ''.join(f'<li>{inline(item)}</li>' for item in items) + f'</{tag}>')
        elif line.startswith('>'):
            quote = []
            while index < len(lines) and lines[index].strip().startswith('>'):
                quote.append(lines[index].strip()[1:].lstrip())
                index += 1
            if quote[0] == '[!ANSWER]':
                if len(quote) < 2:
                    raise ValueError('Provide a paragraph after [!ANSWER]')
                label = '简单来说' if lang == 'zh-CN' else 'The short answer'
                answer = paragraph_html(' '.join(quote[1:]), references)
                results.append(f'<aside class="je-answer"><strong>{label}</strong><p>{answer}</p></aside>')
                continue
            pull_quote = quote[0] == '[!PULLQUOTE]'
            if pull_quote:
                quote = quote[1:]
            paragraphs = [part.replace('\n', ' ') for part in '\n'.join(quote).split('\n\n') if part]
            if pull_quote and not paragraphs:
                raise ValueError('A pull quote must include quoted text')
            quote_class = ' class="je-pull-quote"' if pull_quote else ''
            results.append(f'<blockquote{quote_class}>'
                           + ''.join(f'<p>{inline(part)}</p>' for part in paragraphs) + '</blockquote>')
        else:
            paragraph = [line]
            index += 1
            while index < len(lines) and lines[index].strip() and not starts_block(index):
                paragraph.append(lines[index].strip())
                index += 1
            results.append(f'<p>{paragraph_html(" ".join(paragraph), references)}</p>')
    if references:
        results.append('<ol class="je-bibliography">' + ''.join(references) + '</ol>')
    if missing := pick_targets - anchor_ids:
        raise ValueError('App recommendations must link to article headings: ' + ', '.join(sorted(missing)))
    return '\n'.join(results), tuple(headings)


def reading_minutes(source, lang):
    # Count visible captions without also counting image paths and alternative text.
    text = IMAGE.sub(lambda image: image[3] or '', source)
    text = re.sub(rf'\]\({DESTINATION}\)', ']', text)
    han = len(HAN.findall(text))
    words = len(re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", HAN.sub(' ', text)))
    return max(1, ceil(words / 220 + han / (450 if lang == 'zh-CN' else 350)))
