"""Rebuild the two README GIFs with python -B docs/media/render_dedup.py.

Requires Pillow, the repo's replay dependencies and either the standard macOS
fonts or DejaVu and Noto CJK on Linux. Draws vectors from scratch. Sample
descriptions are shortened, with 1-based indices into the frozen headlines.
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))

from brief_runner import news_dedup_engine
from brief_runner.lab.replay import group_titles

W, H, S = 1152, 520, 2
PAPER, INK, BLUE, MUTED = '#fbf8f0', '#121f33', '#224be1', '#415573'
ORANGE, SKY, LINE = '#ffad4c', '#95b4ff', '#5172a6'
MAC = Path('/System/Library/Fonts')
LINUX = Path('/usr/share/fonts')
FONTS = {
    'serif': ('Supplemental/Georgia Bold.ttf', 0, 'truetype/dejavu/DejaVuSerif-Bold.ttf', 0),
    'song': ('Supplemental/Songti.ttc', 0, 'opentype/noto/NotoSerifCJK-Bold.ttc', 2),
    'bold': ('Avenir Next.ttc', 0, 'truetype/dejavu/DejaVuSans-Bold.ttf', 0),
    'mono': ('Menlo.ttc', 1, 'truetype/dejavu/DejaVuSansMono-Bold.ttf', 0),
    'ping': ('PingFang.ttc', 8, 'opentype/noto/NotoSansCJK-Bold.ttc', 2),
}
CASES = [
    ('3', 14, 14, {
        'en': ('14 revenue reports.', '14 separate stories.',
               [(2, 'Acer hits a 13-year November high'), (6, 'GlobalWafers reports November sales')]),
        'zh': ('14 份营收公告，', '分成 14 条新闻。',
               [(2, '宏碁 11 月营收创近 13 年同期新高'), (6, '环球晶 11 月营收 50.35 亿元')]),
    }),
    ('2', 7, 1, {
        'en': ('7 headlines.', 'One merger story.',
               [(1, 'SpaceX and Tesla call off merger talks'), (7, 'Reports point to a valuation dispute')]),
        'zh': ('7 篇报道，', '讲的是同一件事。',
               [(1, 'SpaceX 与特斯拉合并告吹'), (7, '报道称双方因估值分歧终止谈判')]),
    }),
]


@lru_cache(None)
def font(key, size):
    mac, i, linux, j = FONTS[key]
    path, index = (MAC / mac, i) if (MAC / mac).is_file() else (LINUX / linux, j)
    return ImageFont.truetype(str(path), size * S, index=index)


def dot(d, x, y, radius, fill):
    d.ellipse(((x-radius)*S, (y-radius)*S, (x+radius)*S, (y+radius)*S), fill)


def rect(d, x, y, x2, y2, color, r=0):
    d.rounded_rectangle((x*S, y*S, x2*S, y2*S), radius=r*S, fill=color)


def text(d, x, y, string, key, size, color=INK, width=W, center=False):
    while d.textlength(string, font=font(key, size)) > width*S:
        size -= 1
    ft = font(key, size)
    left, top, right, bottom = d.textbbox((0, 0), string, font=ft)
    d.text((x*S-((left+right)/2 if center else left), y*S-(top+bottom)/2),
           string, font=ft, fill=color)


def flow(start, end, t):
    # Cubic easing in the vertical axis produces horizontal tangents at both ends.
    return 750+296*t, start + (end-start)*t*t*(3-2*t)


def scene(lang, index, titles, groups):
    zh = lang == 'zh'
    sans, serif = ('ping', 'song') if zh else ('bold', 'serif')
    head, result, examples = CASES[index][3][lang]
    img = Image.new('RGB', (W*S, H*S), PAPER)
    d = ImageDraw.Draw(img)
    rect(d, 640, 0, W, H, INK)
    for i in range(3):
        rect(d, 44+i*12, 61-i*12, 52+i*12, 73, BLUE, 2)
    dot(d, 48, 44, 5, '#ef712a')
    text(d, 92, 56, '信号早报' if zh else 'Signal Brief', serif, 33, width=223)
    text(d, 489, 56, '新闻去重实验室' if zh else 'Dedup Lab', sans, 25, MUTED, 225, True)
    rect(d, 44, 100, 596, 101, INK)
    text(d, 42, 170, head, serif, 65, width=556)
    text(d, 42, 251, result, serif, 65, BLUE, 556)
    for k, (num, label) in enumerate(examples):
        y = 333 + k*49
        rect(d, 44, y-16, 90, y+16, '#e6eafa', 5)
        text(d, 67, y, f'{num:02}', 'mono', 21, BLUE, center=True)
        text(d, 106, y, label, sans, 26, width=490)
    rect(d, 44, 427, 596, 428, '#9ca7ba')
    for k in range(2):
        rect(d, 44+41*k, 470, 79+41*k, 476, BLUE if k == index else '#c0cbdf', 3)
    n = len(titles)
    text(d, 143, 473, f'{n} 条标题' if zh else f'{n} headlines', sans, 24, width=205)
    text(d, 425, 473, '2026-12-08', 'mono', 24, MUTED)
    text(d, 750, 56, '原始归档' if zh else 'Archive', sans, 28, SKY, 194, True)
    text(d, 1046, 56, '引擎回放' if zh else 'Replay', sans, 28, ORANGE, 194, True)
    text(d, 750, 472, '1 组' if zh else '1 group', sans, 37, PAPER, 195, True)
    count = len(groups)
    label = f'{count} 组' if zh else f"{count} group{'s' if count != 1 else ''}"
    text(d, 1046, 472, label, sans, 37, ORANGE, 196, True)

    def rows(length, gap):
        return [260 + gap*(i-(length-1)/2) for i in range(length)]

    src = rows(n, 16 if n == 14 else 27)
    dst = rows(n, 24 if count > 1 else 27)
    paths = [(src[i], dst[i]) for i in range(n)]
    for start, end in paths:
        d.line([(x*S, y*S) for x, y in (flow(start, end, j/48) for j in range(49))],
               fill=LINE, width=2*S)
    # The archive is a single group. For these two cases replay gives either
    # a single group or all singletons, in the same source order.
    for x, ys, merged, edge, interior in [(750, src, True, SKY, BLUE),
                                         (1046, dst, count == 1, ORANGE, '#86431c')]:
        for block in ([ys] if merged else [[y] for y in ys]):
            r = 13 if merged else 10
            rect(d, x-r, block[0]-r, x+r, block[-1]+r, edge, r)
            rect(d, x-r+2, block[0]-r+2, x+r-2, block[-1]+r-2, interior, r-2)
        for y in ys:
            dot(d, x, y, 5.5 if n == 14 else 7, PAPER if x == 750 else ORANGE)
    return img, paths


def render(lang, datasets):
    scenes = [scene(lang, i, *data) for i, data in enumerate(datasets)]
    # The shared palette keeps static lettering identical across all frames.
    atlas = Image.new('RGB', (W, 2*H))
    for i, (canvas, _) in enumerate(scenes):
        atlas.paste(canvas.resize((W, H), Image.Resampling.LANCZOS), (0, i*H))
    palette = atlas.quantize(colors=192)
    frames, times = [], []
    for canvas, paths in scenes:
        still = canvas.resize((W, H), Image.Resampling.LANCZOS).quantize(
            palette=palette, dither=Image.Dither.NONE)
        frames.append(still)
        times.append(650)
        for step in range(1, 37):
            # Include a margin for the resampling kernel to keep both endpoints still.
            tile = canvas.crop((752*S, 82*S, 1044*S, 438*S))
            d = ImageDraw.Draw(tile)
            for i, (a, b) in enumerate(paths):
                t = (step - i * 10/(len(paths)-1))/27
                if not 0 < t < 1:
                    continue
                for j in range(11, -1, -1):
                    u = max(0, t-j*.012)
                    x, y = flow(a, b, u*u*(3-2*u))
                    radius = (5.3-j*.36)*min(1, u*8, (1-u)*8)
                    if 766 < x < 1030:
                        dot(d, x-752, y-82, radius, PAPER if j == 0 else ORANGE)
            frame = still.copy()
            tile = tile.resize((292, 356), Image.Resampling.LANCZOS).crop((6, 6, 286, 350))
            frame.paste(tile.quantize(palette=palette, dither=Image.Dither.NONE), (758, 88))
            frames.append(frame)
            times.append(70)
        frames.append(still)
        times.append(1250)
    path = OUT / f'dedup-{lang}.gif'
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times,
                   disposal=1, loop=0, optimize=True)
    with Image.open(path) as gif:
        print(path.name, gif.size, gif.n_frames, path.stat().st_size, 'bytes')


if __name__ == '__main__':
    snapshot = ROOT / 'tests/fixtures/dedup_top10_2026_12.json'
    ranks = json.loads(snapshot.read_text(encoding='utf-8'))['2026-12-08']['ranks']
    data = []
    for rank, n, expected, _ in CASES:
        titles = ranks[rank]['titles']
        groups = group_titles(news_dedup_engine, titles)
        if len(titles) != n or len(groups) != expected:
            raise ValueError(f'Rank {rank} changed. Review the replay before regenerating.')
        data.append((titles, groups))
    for language in ('en', 'zh'):
        render(language, data)
