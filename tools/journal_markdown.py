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


def image_figure(image, root):
    alt, url, caption = image.groups()
    dimensions = image_dimensions(asset_path(root, url))
    if not dimensions or not all(dimensions):
        raise ValueError(f'Use WebP or PNG for Markdown images with intrinsic dimensions: {url}')
    width, height = dimensions
    caption_html = f'<figcaption>{inline(caption)}</figcaption>' if caption else ''
    portrait = ' class="je-portrait-figure"' if height > width else ''
    return (f'<figure{portrait}><img src="{escape(url)}" alt="{escape(alt)}" '
            f'width="{width}" height="{height}" loading="lazy" decoding="async">'
            f'{caption_html}</figure>')


def app_comparison(paragraphs, root):
    cards = []
    for paragraph in paragraphs:
        lines = paragraph.strip().splitlines()
        link = re.fullmatch(LINK, lines[0])
        image = IMAGE.fullmatch(lines[2]) if len(lines) == 3 else None
        if not link or (len(lines) != 2 and not image):
            raise ValueError('App comparison cards need an App Store link, a description, and an optional image.')
        name, url = link.groups()
        if not safe_url(url) or not url.startswith('https://apps.apple.com/'):
            raise ValueError(f'Invalid App Store link: {url}')
        figure = image_figure(image, root) if image else ''
        cards.append(f'<li><strong>{escape(name)}</strong><p>{inline(lines[1])}</p>{figure}'
                     f'<a href="{escape(url)}" aria-label="{escape(name)} on the App Store">App Store</a></li>')
    if not cards:
        raise ValueError('An app comparison needs at least one card.')
    return '<ul class="je-app-comparison" role="list">' + ''.join(cards) + '</ul>'


def markdown(source, lang, root):
    results = []
    headings = []
    anchor_ids = set()
    lines = source.splitlines()
    index = 0

    def table_start(position):
        return (position + 1 < len(lines) and lines[position].lstrip().startswith('|')
                and all(TABLE_DIVIDER.fullmatch(cell) for cell in table_cells(lines[position + 1])))

    def starts_block(position):
        line = lines[position].strip()
        return (HEADING.fullmatch(line) or LIST_ITEM.fullmatch(line) or line.startswith('>')
                or IMAGE.fullmatch(line) or table_start(position))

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
            rendered = inline(heading[2])
            title = unescape(re.sub(r'<[^>]+>', '', rendered))
            base = 'section-' + (re.sub(r'[\W_]+', '-', title.lower()).strip('-') or str(len(headings) + 1))
            identifier = base
            suffix = 2
            while identifier in anchor_ids:
                identifier = f'{base}-{suffix}'
                suffix += 1
            anchor_ids.add(identifier)
            headings.append((level, identifier, title))
            results.append(f'<h{level} id="{escape(identifier)}" tabindex="-1">{rendered}</h{level}>')
            index += 1
        elif image := IMAGE.fullmatch(line):
            results.append(image_figure(image, root))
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
                body.append('<tr>' + ''.join(f'<td>{inline(cell)}</td>' for cell in cells) + '</tr>')
                index += 1
            label = '文章内表格' if lang == 'zh-CN' else 'Article table'
            wide = ' je-wide-table' if len(columns) >= 5 else ''
            if wide:
                hint = '横向滚动查看更多列。' if lang == 'zh-CN' else 'Scroll across to see more columns.'
                results.append(f'<p class="je-table-hint">{hint}</p>')
            results.append(f'<div class="table-scroll journal-table-scroll{wide}" role="region" tabindex="0" '
                           f'aria-label="{label}"><table><thead><tr>{header}</tr></thead><tbody>'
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
                items.append(f'<li>{inline(item[2])}</li>')
                index += 1
            results.append(f'<{tag}{start_attr}>' + ''.join(items) + f'</{tag}>')
        elif line.startswith('>'):
            quote = []
            while index < len(lines) and lines[index].strip().startswith('>'):
                quote.append(lines[index].strip()[1:].lstrip())
                index += 1
            if quote[0] == '[!APP-COMPARISON]':
                cards = [part for part in '\n'.join(quote[1:]).strip().split('\n\n') if part.strip()]
                results.append(app_comparison(cards, root))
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
            results.append(f'<p>{inline(" ".join(paragraph))}</p>')
    return '\n'.join(results), tuple(headings)


def reading_minutes(source, lang):
    text = re.sub(rf'\]\({DESTINATION}\)', ']', source)
    han = len(HAN.findall(text))
    words = len(re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b", HAN.sub(' ', text)))
    return max(1, ceil(words / 220 + han / (450 if lang == 'zh-CN' else 350)))
