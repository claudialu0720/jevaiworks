"""Optional, bilingual Sound & Space blocks rendered at build time."""

from html import escape
from math import log10
import struct
import wave

from journal_markdown import asset_path, image_dimensions


SOUNDS = {
    'en': (
        ('white', 'White noise', 'Bright & steady'),
        ('pink', 'Pink noise', 'Soft & balanced'),
        ('brown', 'Brown noise', 'Deep & gentle'),
    ),
    'zh-CN': (
        ('white', '白噪音', '明亮、平稳'),
        ('pink', '粉噪音', '柔和、均衡'),
        ('brown', '棕噪音', '低沉、舒缓'),
    ),
}


def spectrum(lang):
    zh = lang == 'zh-CN'
    title = '声音的颜色' if zh else 'The colors of sound'
    axis = '相对功率谱密度（dB）' if zh else 'Relative power spectral density (dB)'
    frequency = '频率（Hz，对数刻度）' if zh else 'Frequency (Hz, log scale)'
    legend = ('理想频谱示意图。三条线在 125 Hz 对齐，每向右一格，频率翻一倍。' if zh else
              'Idealized spectra aligned at 125 Hz. Each grid interval to the right doubles the frequency.')
    caption = ('白噪音在等宽频段内具有相同的平均功率。粉噪音和棕噪音的高频能量逐渐减少，因此听起来更加柔和、低沉。'
               if zh else 'White noise distributes power evenly across frequencies. Pink and brown noise '
               'gradually reduce higher-frequency energy, giving them a softer, deeper sound.')
    desc = ('从 125 Hz 到 8000 Hz，频率每翻一倍，白噪音的功率谱密度保持不变，粉噪音约下降 3 dB，棕噪音约下降 6 dB。'
            if zh else 'From 125 to 8,000 Hz, power spectral density stays flat for white noise, falls by about '
            '3 dB per octave for pink noise and 6 dB per octave for brown noise.')
    # Six octaves, 40 dB. For PSD proportional to 1/f^n, the drop is 10n log10(f/f0).
    lines, labels = [], []
    for exponent, (color, name, _) in enumerate(SOUNDS[lang]):
        drop = 10 * exponent * log10(2 ** 6)
        slope = f'{-drop / 6:.0f}'.replace('-', '−') if exponent else '0'
        unit = 'dB/倍频程' if zh else 'dB/octave'
        lines.append(f'<path class="je-{color}" d="M0 0L6 {drop:.6f}"/>')
        labels.append(f'<span class="je-curve je-{color}" style="top:{drop / 40:.4%}">'
                      f'{name}<small>{slope} {unit}</small></span>')
    x_ticks = ''.join(f'<span style="left:{i / 6:.4%}">{125 * 2 ** i}</span>' for i in range(7))
    y_ticks = ''.join(f'<span style="top:{i / 40:.0%}">{str(-i).replace("-", "−")}</span>'
                      for i in range(0, 37, 6))
    return f'''<figure class="je-spectrum">
  <h3>{title}</h3>
  <div role="img" aria-label="{desc}">
    <div class="je-psd">{axis}</div>
    <div class="je-plot">
      <svg aria-hidden="true" viewBox="0 0 6 40" preserveAspectRatio="none">
        <path class="je-gridlines" d="M0 0V40H6V0M1 0V40M2 0V40M3 0V40M4 0V40M5 0V40M0 6H6M0 12H6M0 18H6M0 24H6M0 30H6M0 36H6"/>
        {''.join(lines)}
      </svg>
      <div class="je-x-ticks">{x_ticks}</div><div class="je-y-ticks">{y_ticks}</div>
      {''.join(labels)}
    </div>
    <div class="je-frequency">{frequency}</div>
  </div>
  <figcaption><small>{legend}</small>{caption}</figcaption>
</figure>'''


def waveform(path):
    """Draw a short, normalized excerpt from the actual mono PCM sample."""
    with wave.open(str(path), 'rb') as wav:
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2 or wav.getnframes() < 480:
            raise ValueError(f'Expected mono 16-bit noise sample: {path}')
        values = struct.unpack('<480h', wav.readframes(480))
    peaks = [max(map(abs, values[i:i+10])) for i in range(0, len(values), 10)]
    scale = 16 / max(peaks)
    heights = [max(1, round(p * scale)) for p in peaks]
    bars = ''.join(f'M{4*i+2} {18-h}v{2*h}' for i, h in enumerate(heights))
    return f'<svg class="je-wave" aria-hidden="true" viewBox="0 0 192 36"><path d="{bars}"/></svg>'


def player(root, lang, slug):
    zh = lang == 'zh-CN'
    title = '听听它们的区别' if zh else 'Hear the difference'
    intro = ('试着听一听，哪一种声音最容易让你忘记它的存在。' if zh else
             'Three sounds. Find the one that fades into the background.')
    hint = '请从较低的音量开始。每次只播放一种声音。' if zh else 'Start at a low volume. Only one sound plays at a time.'
    loading = '正在加载声音…' if zh else 'Loading sound…'
    error = '无法播放声音，请检查网络或换个浏览器重试。' if zh else 'Unable to play. Check your connection or try another browser.'
    volume = '音量' if zh else 'Volume'
    rows = []
    for color, name, tone in SOUNDS[lang]:
        url = f'/assets/little-elsewhere/journal/noise/{color}.wav'
        label = f'播放或暂停{name}，{tone}' if zh else f'Play or pause {name.lower()}, {tone}'
        rows.append(f'''<button class="je-{color}" type="button" data-noise="{color}" data-src="{url}"
            aria-label="{escape(label)}" aria-pressed="false">
          <span class="je-disc" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="22" height="22">
              <path class="je-play" d="M7 4.8Q7 3.4 8.3 4.2L20 11.2Q21.3 12 20 12.8L8.3 19.8Q7 20.6 7 19.2Z"/>
              <path class="je-pause" d="M6 5h4v14H6zM14 5h4v14h-4z"/>
            </svg>
          </span>
          <span>{name}<small>{escape(tone)}</small></span>
          {waveform(asset_path(root, url))}
        </button>''')
    return f'''<section class="je-listen" data-noise-player data-article-slug="{escape(slug)}" aria-label="{title}">
  <h3>{title}</h3>
  <p>{intro}</p>
  <div data-noise-controls inert>
    {''.join(rows)}
    <div class="je-volume"><label>{volume}<input type="range" min="0" max="100" value="20"></label><output>20%</output></div>
  </div>
  <div class="je-listen-note">
    <p role="status" data-noise-status data-error="{error}" data-loading="{loading}"></p>
    <p class="je-listen-hint">{hint}</p>
  </div>
  <noscript>{'请开启 JavaScript 试听。' if zh else 'Enable JavaScript to listen.'}</noscript>
</section>'''


def reading_break(root, lang, product_url, slug):
    zh = lang == 'zh-CN'
    title = '给下一页书，留十分钟。' if zh else 'Give the next page ten minutes.'
    body = ('在水边找一个喜欢的位置，设好计时器。让周围的世界继续运转，你只需要读完眼前的这一页。' if zh else
            'Choose a quiet spot by the water, set a timer, and let the world carry on around you.')
    link = '探索别境' if zh else 'Explore Little Elsewhere'
    support = '支持 iPhone 和 iPad。' if zh else 'Available on iPhone and iPad.'
    alt = '别境里，一位钓者坐在平静湖面的小船上。' if zh else 'An angler on a quiet lake in Little Elsewhere.'
    src = '/assets/little-elsewhere/redesign/rainbow-800.webp'
    width, height = image_dimensions(asset_path(root, src))
    return f'''<aside class="je-reading-break" aria-label="{'别境' if zh else 'Little Elsewhere'}">
  <img src="{src}" alt="{alt}" width="{width}" height="{height}" loading="lazy" decoding="async">
  <div>
    <h3>{title}</h3>
    <p>{body}</p>
    <a class="je-text-link" href="{escape(product_url)}" data-journal-event="journal_product_cta_click"
       data-cta-placement="article_inline" data-article-slug="{escape(slug)}">{link} <span aria-hidden="true">→</span></a>
    <small>{support}</small>
  </div>
</aside>'''


def sound_components(root, lang, product_url, slug):
    return {
        '[!NOISE_SPECTRUM]': lambda: spectrum(lang),
        '[!NOISE_PLAYER]': lambda: player(root, lang, slug),
        '[!READING_BREAK]': lambda: reading_break(root, lang, product_url, slug),
    }
