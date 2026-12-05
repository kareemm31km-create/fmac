"""صفر كيلو v02 — بستايل آخر ريلز «ع الناصية» (موشن جرافيك 2D: حيطة طوب غامقة، براويز، خريطة مسطّحة، بادجات بتطلع).
python3 src/build_v02.py → src/reel_v02.html + timeline_v02.json + subtitles_v02.srt
"""
import json, math
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
DUR = 31.0
LINES = [('adam_01', 0.00), ('salma_01', 8.60), ('adam_02', 18.70), ('salma_02', 24.70)]
# كلمة مفتاحية بين *نجوم* بتتلوّن: آدم سماوي، سلمى برتقالي-أحمر
SUBS = [
    (0.13, 1.88, 'A', 'لو لوحة على *الطريق* قالتلك'),
    (2.06, 3.33, 'A', '«القاهرة *١٠٠ كيلو*»…'),
    (3.94, 5.73, 'A', 'المية كيلو دول *بيخلصوا فين؟*'),
    (6.14, 7.06, 'A', 'عند *أول القاهرة؟*'),
    (7.51, 8.40, 'A', 'عند *التحرير؟*'),
    (8.60, 11.00, 'S', '*بصّ تحت رجلك.*|شايف النجمة دي؟'),
    (11.48, 13.44, 'S', 'دي في أرضية *مبنى البريد*|في *العتبة.*'),
    (13.85, 18.10, 'S', 'ودي *نقطة مرجعية* كانوا بيقيسوا منها|المسافات من القاهرة *للمحافظات.*'),
    (18.70, 20.92, 'A', 'يعني *رقم على يافطة*|في نص السفر…'),
    (21.54, 24.28, 'A', 'حكايته بتبدأ من *نجمة*|في أرضية *مكتب بريد؟*'),
    (24.70, 28.21, 'S', '*أيوه!* ولو هنحكي عن مكان في *محافظتك*|الحلقة الجاية،'),
    (28.44, 29.14, 'S', 'نبدأ *منين؟*'),
    (29.47, 30.65, 'S', 'اكتب لنا *اسم المكان.*'),
]
SHOTS = [(0, 5.9, 'sh1'), (5.9, 8.6, 'sh2'), (8.6, 13.85, 'sh3'), (13.85, 18.7, 'sh4'), (18.7, 24.7, 'sh5'), (24.7, DUR, 'sh6')]
# بادجات بتطلع (وقت، نص، لون، مكان y)
STAMPS = [(3.9, '١٠٠ كم؟', 'r', 300), (6.2, 'أول القاهرة؟', 'c', 300), (7.55, 'التحرير؟', 'c', 400),
          (8.8, 'بصّ تحت رجلك', 'r', 300), (11.5, 'مبنى البريد · العتبة', 'y', 300),
          (14.2, 'الكيلو صفر', 'r', 300), (21.6, 'نجمة في مكتب بريد؟!', 'c', 300),
          (26.0, 'محافظتك؟', 'r', 300), (29.4, 'اكتب اسم المكان 👇', 'y', 300)]
STAMP_END = [s[0] for s in SHOTS[1:]] + [DUR]

OUT = [(25.15, 31.57), (27.24, 31.35), (29.9, 31.2), (30.4, 31.45), (31.8, 31.5), (32.3, 31.27), (33.8, 31.13),
       (34.22, 31.3), (34.9, 29.5), (34.33, 27.9), (34.25, 27.73), (33.6, 28.3), (32.55, 29.97), (32.65, 29.1),
       (33.2, 28.2), (33.8, 27.25), (33.93, 26.75), (34.28, 26.1), (34.9, 25.07), (35.48, 23.95), (35.6, 23.1),
       (36.9, 22.0), (31.4, 22.0), (25.0, 22.0), (25.0, 29.5), (24.7, 30.2), (25.15, 31.57)]
CITIES = {'الإسكندرية': (29.92, 31.2), 'بورسعيد': (32.3, 31.26), 'السويس': (32.55, 29.97), 'المنصورة': (31.38, 31.04),
          'طنطا': (31.0, 30.79), 'الفيوم': (30.84, 29.31), 'المنيا': (30.75, 28.1), 'أسيوط': (31.18, 27.18),
          'الأقصر': (32.64, 25.69), 'أسوان': (32.9, 24.09), 'الغردقة': (33.81, 27.26), 'مطروح': (27.24, 31.35),
          'سيوة': (25.52, 29.2), 'شرم الشيخ': (34.33, 27.91), 'الخارجة': (30.55, 25.44)}
NOLABEL = ('طنطا', 'المنصورة')
CAIRO = (31.24, 30.04)
W, H = 940, 900


def pj(lon, lat):
    return round((lon - 24.4) / 12.9 * W, 1), round((31.9 - lat) / 10.2 * H, 1)


OUTLINE = 'M' + ' L'.join(f'{x},{y}' for x, y in (pj(*p) for p in OUT)) + ' Z'
CX, CY = pj(*CAIRO)
NILE = (f'M{pj(32.9,22.4)[0]},{pj(32.9,22.4)[1]} C {pj(32.6,25)[0]},{pj(32.6,25)[1]} {pj(30.8,27.5)[0]},{pj(30.8,27.5)[1]} {CX},{CY} '
        f'L{pj(30.4,31.45)[0]},{pj(30.4,31.45)[1]} M{CX},{CY} L{pj(31.8,31.5)[0]},{pj(31.8,31.5)[1]}')
STAR = ' '.join(f'{round(math.cos(math.pi * k / 8 - math.pi / 2) * (100 if k % 2 == 0 else 38), 1)},'
                f'{round(math.sin(math.pi * k / 8 - math.pi / 2) * (100 if k % 2 == 0 else 38), 1)}' for k in range(16))


def star_svg(cls='', size=1.0):
    return (f'<svg class="{cls}" viewBox="-110 -110 220 220"><circle r="106" fill="#b98a3a" stroke="#6d4f1c" stroke-width="5"/>'
            f'<polygon points="{STAR}" fill="#e7c36a" stroke="#6d4f1c" stroke-width="4" transform="scale({size})"/><circle r="13" fill="#6d4f1c"/></svg>')


def map_svg(kind, t0):
    p = [f'<path d="{OUTLINE}" class="land"/>', f'<path d="{NILE}" class="nile"/>']
    for i, (name, (lo, la)) in enumerate(CITIES.items()):
        x, y = pj(lo, la); d = t0 + .15 + i * .1
        if kind == 'in':
            p.append(f'<path d="M{x},{y} L{CX},{CY}" class="ray" pathLength="1" style="animation-delay:{d + .25:.2f}s"/>')
        elif kind == 'out':
            p.append(f'<path d="M{CX},{CY} L{x},{y}" class="ray out" pathLength="1" style="animation-delay:{d + .2:.2f}s"/>')
        p.append(f'<g class="pin" style="animation-delay:{d:.2f}s"><path d="M{x},{y} l-11,-24 a13,13 0 1,1 22,0 z" class="pinb"/>'
                 f'<circle cx="{x}" cy="{y - 30}" r="5" fill="#fff"/></g>')
        if kind != 'in' and name not in NOLABEL:
            a = 'end' if lo > 31.5 else 'start'
            p.append(f'<text x="{x + (-18 if a == "end" else 18)}" y="{y + 10}" text-anchor="{a}" class="cname" style="animation-delay:{d + .2:.2f}s">{name}</text>')
    if kind == 'in':
        p.append(f'<circle cx="{CX}" cy="{CY}" r="18" class="cairo" style="animation-delay:{t0 + 1.6:.2f}s"/>')
    else:
        p.append(f'<g transform="translate({CX},{CY}) scale(.3)"><g class="mstar" style="animation-delay:{t0:.2f}s">'
                 f'<polygon points="{STAR}" fill="#ffd23f" stroke="#6d4f1c" stroke-width="10"/></g></g>')
    return f'<svg class="map" viewBox="-40 -40 {W + 80} {H + 80}">' + ''.join(p) + '</svg>'


def sign_svg(hl=False):
    return (f'<svg class="signsvg" viewBox="0 0 600 750" style="direction:ltr">'
            f'<rect width="600" height="430" fill="url(#sky)"/><rect y="430" width="600" height="320" fill="#d9b77c"/>'
            f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb6dc"/><stop offset="1" stop-color="#d6eaf3"/></linearGradient></defs>'
            f'<polygon points="285,430 315,430 560,750 40,750" fill="#4a4a50"/>'
            f'<polygon points="298,430 302,430 310,750 290,750" fill="#eee" class="lane"/>'
            f'<rect x="372" y="300" width="10" height="140" fill="#9aa1aa"/><rect x="460" y="300" width="10" height="140" fill="#9aa1aa"/>'
            f'<rect x="200" y="170" width="370" height="140" rx="12" fill="#1d56a8" stroke="#fff" stroke-width="6"/>'
            f'<text x="550" y="232" text-anchor="start" class="s-ar">القاهرة</text>'
            f'<text x="550" y="285" text-anchor="end" class="s-en" direction="ltr">CAIRO</text>'
            f'<text x="220" y="250" class="s-km{" hl" if hl else ""}">100</text><text x="226" y="292" class="s-unit">كم</text></svg>')


def words(text, who):
    out = []
    for row in text.split('|'):
        parts = row.split('*')
        out.append(''.join(f'<b class="k{who}">{t}</b>' if i % 2 else t for i, t in enumerate(parts)))
    return '<br>'.join(out)


def show(a, b):
    return f'animation:on 0s {a}s both, off 0s {b}s forwards'


shots_css = ''.join(f'#{sid}{{{show(a, b)}}}\n' for a, b, sid in SHOTS)
subs = ''.join(f'<div class="sub" style="{show(a, b + .12)}"><div class="pill">{words(t, w)}</div></div>' for a, b, w, t in SUBS)
stamps = ''
for t, txt, col, y in STAMPS:
    nxt = [x[0] for x in STAMPS if x[0] > t]
    end = min([e for e in STAMP_END if e > t] + nxt[:1])
    stamps += f'<div class="stamp {col}" style="top:{y}px;{show(t, end)}"><span style="animation-delay:{t}s">{txt}</span></div>'

tpl = (HERE / 'reel_v02_template.html').read_text(encoding='utf-8')
page = (tpl.replace('{{SHOTS_CSS}}', shots_css).replace('{{SUBS}}', subs).replace('{{STAMPS}}', stamps)
        .replace('{{SIGN}}', sign_svg()).replace('{{SIGN_HL}}', sign_svg(True))
        .replace('{{STAR}}', star_svg()).replace('{{STAR_SMALL}}', star_svg())
        .replace('{{MAP_IN}}', map_svg('in', 5.9)).replace('{{MAP_OUT}}', map_svg('out', 13.85)).replace('{{MAP_CTA}}', map_svg('cta', 24.7)))
(HERE / 'reel_v02.html').write_text(page, encoding='utf-8')
json.dump({'lines': LINES, 'dur': DUR, 'shots': SHOTS, 'stamps': [s[0] for s in STAMPS],
           'pins': [[t0 + .15 + i * .1 for i in range(len(CITIES))] for t0 in (5.9, 13.85, 24.7)]},
          open(ROOT / 'timeline_v02.json', 'w'), ensure_ascii=False, indent=1)


def ts(x):
    return f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)):03}'


(ROOT / 'subtitles_v02.srt').write_text('\n'.join(f'{i + 1}\n{ts(a)} --> {ts(b)}\n' + t.replace('*', '').replace('|', '\n') + '\n'
                                                  for i, (a, b, _, t) in enumerate(SUBS)), encoding='utf-8')
print('ok')
