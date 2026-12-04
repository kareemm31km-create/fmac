"""صفر كيلو من القاهرة — يبني src/reel.html (30 ث، 1080×1920) بستايل «ع الناصية»."""
import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent

# ---- التوقيت (من أطوال تسجيلات vidIQ + أماكن السكتات) ----
LINES = [('adam_01', 0.00), ('salma_01', 8.60), ('adam_02', 18.70), ('salma_02', 24.70)]
DUR = 34.0
# (بداية، نهاية، نص) — داخل كل جملة، والتوقيت مطلق
SUBS = [
    (0.13, 1.88, 'لو لوحة على الطريق قالتلك'),
    (2.06, 3.33, '«القاهرة ١٠٠ كيلو»…'),
    (3.94, 5.73, 'المية كيلو دول بيخلصوا فين؟'),
    (6.14, 7.06, 'عند أول القاهرة؟'),
    (7.51, 8.40, 'عند التحرير؟'),
    (8.60, 11.00, 'بصّ تحت رجلك.|شايف النجمة دي؟'),
    (11.48, 13.44, 'دي في أرضية مبنى البريد|في العتبة.'),
    (13.85, 18.10, 'ودي نقطة مرجعية كانوا بيقيسوا منها|المسافات من القاهرة للمحافظات.'),
    (18.70, 20.92, 'يعني رقم على يافطة|في نص السفر…'),
    (21.54, 24.28, 'حكايته بتبدأ من نجمة|في أرضية مكتب بريد؟'),
    (24.70, 28.21, 'أيوه! ولو هنحكي عن مكان في محافظتك|الحلقة الجاية،'),
    (28.44, 29.14, 'نبدأ منين؟'),
    (29.47, 30.65, 'اكتب لنا اسم المكان.'),
]
# اللقطات: (بداية، نهاية، id)
SHOTS = [(0, 5.9, 'sign'), (5.9, 8.6, 'converge'), (8.6, 13.85, 'star'), (13.85, 18.7, 'radiate'),
         (18.7, 24.7, 'sign2'), (24.7, 31.0, 'cta'), (31.0, DUR, 'outro')]

# ---- خريطة تقريبية (رسم توضيحي) ----
OUT = [(25.15, 31.57), (27.24, 31.35), (29.9, 31.2), (30.4, 31.45), (31.8, 31.5), (32.3, 31.27), (33.8, 31.13),
       (34.22, 31.3), (34.9, 29.5), (34.33, 27.9), (34.25, 27.73), (33.6, 28.3), (32.55, 29.97), (32.65, 29.1),
       (33.2, 28.2), (33.8, 27.25), (33.93, 26.75), (34.28, 26.1), (34.9, 25.07), (35.48, 23.95), (35.6, 23.1),
       (36.9, 22.0), (31.4, 22.0), (25.0, 22.0), (25.0, 29.5), (24.7, 30.2), (25.15, 31.57)]
CITIES = {'الإسكندرية': (29.92, 31.2), 'بورسعيد': (32.3, 31.26), 'السويس': (32.55, 29.97), 'المنصورة': (31.38, 31.04),
          'طنطا': (31.0, 30.79), 'الفيوم': (30.84, 29.31), 'المنيا': (30.75, 28.1), 'أسيوط': (31.18, 27.18),
          'الأقصر': (32.64, 25.69), 'أسوان': (32.9, 24.09), 'الغردقة': (33.81, 27.26), 'مطروح': (27.24, 31.35),
          'سيوة': (25.52, 29.2), 'شرم الشيخ': (34.33, 27.91), 'الخارجة': (30.55, 25.44)}
CAIRO = (31.24, 30.04)
W, H = 940, 900


def pj(lon, lat):
    return round((lon - 24.4) / 12.9 * W, 1), round((31.9 - lat) / 10.2 * H, 1)


outline = 'M' + ' L'.join(f'{x},{y}' for x, y in (pj(*p) for p in OUT)) + ' Z'
cx, cy = pj(*CAIRO)


def map_svg(kind, t0):
    """kind: converge (خطوط بتتجمّع على القاهرة) · radiate (طالعة من النجمة) · dots."""
    parts = [f'<path d="{outline}" class="land"/>',
             # النيل تقريبي
             f'<path d="M{pj(32.9,22.4)[0]},{pj(32.9,22.4)[1]} C {pj(32.6,25)[0]},{pj(32.6,25)[1]} {pj(30.8,27.5)[0]},{pj(30.8,27.5)[1]} {cx},{cy} '
             f'S {pj(30.4,31.45)[0]},{pj(30.4,31.45)[1]} {pj(30.4,31.45)[0]},{pj(30.4,31.45)[1]} M{cx},{cy} L{pj(31.8,31.5)[0]},{pj(31.8,31.5)[1]}" class="nile"/>']
    for i, (name, (lo, la)) in enumerate(CITIES.items()):
        x, y = pj(lo, la)
        d = i * 0.12
        if kind == 'converge':
            parts.append(f'<path d="M{x},{y} L{cx},{cy}" class="ray" pathLength="1" style="animation-delay:{t0 + .1 + d:.2f}s"/>')
        elif kind == 'radiate':
            parts.append(f'<path d="M{cx},{cy} L{x},{y}" class="ray out" pathLength="1" style="animation-delay:{t0 + .2 + d:.2f}s"/>')
        parts.append(f'<circle cx="{x}" cy="{y}" r="9" class="city" style="animation-delay:{t0 + d:.2f}s"/>')
        if kind != 'converge' and name not in ('طنطا', 'المنصورة'):
            anchor = 'end' if lo > 31.5 else 'start'
            dx = -16 if anchor == 'end' else 16
            parts.append(f'<text x="{x + dx}" y="{y + 9}" text-anchor="{anchor}" class="cname" style="animation-delay:{t0 + .3 + d:.2f}s">{name}</text>')
    star = '<polygon class="cairo-star" points="' + ' '.join(
        f'{cx + r * __import__("math").cos(a)},{cy + r * __import__("math").sin(a)}'
        for k in range(16) for a, r in [(__import__("math").pi * k / 8 - __import__("math").pi / 2, 30 if k % 2 == 0 else 13)]) + '"/>'
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="16" class="cairo"/>' if kind == 'converge' else star)
    return f'<svg class="map" viewBox="-40 -40 {W + 80} {H + 80}">' + ''.join(parts) + '</svg>'


def sign_svg(km_hl=False):
    hl = ' hl' if km_hl else ''
    return f'''<svg class="roadsign" viewBox="0 0 620 340" style="direction:ltr">
  <rect x="10" y="10" width="600" height="250" rx="22" fill="#1d56a8" stroke="#fff" stroke-width="10"/>
  <text x="580" y="125" text-anchor="start" class="s-ar">القاهرة</text>
  <text x="580" y="210" text-anchor="end" class="s-en">CAIRO</text>
  <text x="50" y="160" text-anchor="start" class="s-km{hl}">100</text>
  <text x="62" y="222" text-anchor="start" class="s-unit">كم</text>
  <rect x="290" y="260" width="16" height="80" fill="#9aa1aa"/>
</svg>'''


def words_html(text, a, b):
    """كل كلمة span بتوقيت تقريبي (نسبة لطولها) عشان تنوّر وهي بتتقال."""
    rows = text.split('|')
    allw = [w for r in rows for w in r.split()]
    total = sum(len(w) + 1 for w in allw)
    t, out = a, []
    for r in rows:
        spans = []
        for w in r.split():
            d = (b - a) * (len(w) + 1) / total
            spans.append(f'<span class="w" style="animation-delay:{t:.2f}s;--d:{d:.2f}s">{w}</span>')
            t += d
        out.append(' '.join(spans))
    return '<br>'.join(out)


css_shots = ''.join(f'#{sid}{{animation:on 0s {a}s both, off 0s {b}s forwards}}\n' for a, b, sid in SHOTS)
subs_html = ''.join(
    f'<div class="sub" style="animation:on 0s {a}s both, off 0s {b + .12:.2f}s forwards"><div class="pill">{words_html(t, a, b)}</div></div>'
    for a, b, t in SUBS)

page = (HERE / 'reel_template.html').read_text(encoding='utf-8')
page = (page.replace('{{CSS_SHOTS}}', css_shots).replace('{{SUBS}}', subs_html)
        .replace('{{SIGN}}', sign_svg()).replace('{{SIGN_HL}}', sign_svg(True))
        .replace('{{MAP_CONVERGE}}', map_svg('converge', 5.9)).replace('{{MAP_RADIATE}}', map_svg('radiate', 13.85))
        .replace('{{MAP_DOTS}}', map_svg('dots', 24.7)))
(HERE / 'reel.html').write_text(page, encoding='utf-8')
json.dump({'lines': LINES, 'dur': DUR, 'subs': SUBS, 'shots': SHOTS}, open(ROOT / 'timeline.json', 'w'), ensure_ascii=False, indent=1)
# ملف ترجمة
def ts(x):
    return f'{int(x // 3600):02}:{int(x % 3600 // 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)):03}'
(ROOT / 'subtitles.srt').write_text('\n'.join(f'{i + 1}\n{ts(a)} --> {ts(b)}\n' + t.replace('|', '\n') + '\n' for i, (a, b, t) in enumerate(SUBS)), encoding='utf-8')
print('ok')
