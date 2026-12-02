"""يبني src/animatic.html من رسومات الستوريبورد + توقيت الترجمة."""
import re
from pathlib import Path

HERE = Path(__file__).parent
sb = (HERE / 'storyboard.html').read_text(encoding='utf-8')
svgs = re.findall(r'<svg viewBox="0 0 360 640">.*?</svg>', sb, re.S)[:5]
# علامات الأسهم ليها id متكرر؛ نخلّيها فريدة لكل لوحة
svgs = [s.replace('id="a"', f'id="a{i}"').replace('url(#a)', f'url(#a{i})').replace('id="b"', f'id="b{i}"').replace('url(#b)', f'url(#b{i})')
        for i, s in enumerate(svgs)]

SHOTS = [(0, 2), (2, 8), (8, 14), (14, 21), (21, 24)]


def srt(p):
    out = []
    for blk in (HERE.parent / p).read_text(encoding='utf-8').strip().split('\n\n'):
        lines = blk.strip().split('\n')
        a, b = [sum(float(x) * m for x, m in zip(t.replace(',', '.').split(':'), (3600, 60, 1))) for t in lines[1].split(' --> ')]
        out.append((a, b, '<br>'.join(lines[2:])))
    return out


subs = srt('script_timed.srt')

css_shots = ''.join(
    f'.shot{i} {{ animation: show 0s linear {a}s both, hide 0s linear {b}s forwards; }}\n'
    f'.shot{i} svg {{ animation: push {b - a}s linear {a}s both; }}\n' for i, (a, b) in enumerate(SHOTS))
css_subs = ''.join(f'.sub{i} {{ animation: show 0s linear {a}s both, hide 0s linear {b}s forwards; }}\n' for i, (a, b, _) in enumerate(subs))
html_shots = ''.join(f'<div class="shot shot{i}">{s}</div>' for i, s in enumerate(svgs))
html_subs = ''.join(f'<div class="sub sub{i}">{t}</div>' for i, (_, _, t) in enumerate(subs))

page = f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>معاينة الأجرة</title>
<style>
@font-face {{ font-family:Cairo; font-weight:600; src:url(cairo-arabic-600-normal.woff2); unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFF; }}
@font-face {{ font-family:Cairo; font-weight:800; src:url(cairo-arabic-800-normal.woff2); unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFF; }}
@font-face {{ font-family:Cairo; font-weight:900; src:url(cairo-arabic-900-normal.woff2); unicode-range:U+0600-06FF,U+FB50-FDFF,U+FE70-FEFF; }}
@font-face {{ font-family:Cairo; font-weight:400 900; src:url(cairo-latin-700-normal.woff2); unicode-range:U+0000-00FF; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ width:1080px; height:1920px; overflow:hidden; background:#1b1b1f; font-family:Cairo; }}
.st {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
.shot {{ position:absolute; inset:0; opacity:0; }}
.shot svg {{ width:1080px; height:1920px; display:block; }}
@keyframes show {{ to {{ opacity:1 }} }}
@keyframes hide {{ to {{ opacity:0 }} }}
@keyframes push {{ from {{ transform:scale(1) }} to {{ transform:scale(1.06) }} }}
{css_shots}
/* الورقة/الفكة وهي بتتنقل (مسارات اللوحات × 3) */
.mover {{ position:absolute; left:0; top:0; opacity:0; }}
.paper {{ width:120px; height:66px; margin:-33px 0 0 -60px; background:#e8e4d6; border:6px solid #6d7a62; border-radius:6px; box-shadow:0 6px 14px #0005; }}
.fwd {{ offset-path:path("M750 1410 C 660 1260 600 1140 570 900"); offset-rotate:0deg;
  animation: show 0s linear 3.0s both, go 4.8s cubic-bezier(.5,0,.5,1) 3.0s both, hide 0s linear 8s forwards; }}
.coinsm {{ width:90px; height:90px; margin:-45px 0 0 -45px; border-radius:50%; background:radial-gradient(circle at 35% 35%,#f5d76e,#c9a43a 60%,#7a6020); border:5px solid #7a6020; box-shadow:0 6px 14px #0005; }}
.back {{ offset-path:path("M525 870 C 570 1110 660 1260 750 1395"); offset-rotate:0deg;
  animation: show 0s linear 15.2s both, go 5.4s cubic-bezier(.5,0,.5,1) 15.2s both, hide 0s linear 21s forwards; }}
@keyframes go {{ from {{ offset-distance:0% }} to {{ offset-distance:100% }} }}
.p1hand {{ position:absolute; inset:0; animation: show 0s linear 0s both, hide 0s linear 2s forwards; }}
.p1hand {{ animation-name: show, hide; }}
.shot0 svg {{ animation: reach 2s cubic-bezier(.3,0,.3,1) 0s both; }}
@keyframes reach {{ from {{ transform:translate(90px,40px) scale(1.12) }} to {{ transform:translate(-40px,-20px) scale(1.18) }} }}
.change {{ position:absolute; left:300px; top:1500px; display:flex; gap:10px; opacity:0;
  animation: show 0s linear 11.5s both, pop .4s cubic-bezier(.2,1.6,.4,1) 11.5s both, hide 0s linear 14s forwards; }}
.drop {{ position:absolute; left:470px; top:1380px; opacity:0;
  animation: show 0s linear 23.1s both, fall .4s cubic-bezier(.5,0,1,1) 23.1s both; }}
@keyframes pop {{ from {{ transform:scale(0) }} to {{ transform:scale(1) }} }}
@keyframes fall {{ from {{ transform:translateY(-500px) }} to {{ transform:none }} }}

/* نص على الشاشة 0–2 ث */
.ost {{ position:absolute; top:230px; left:90px; right:90px; text-align:center; background:#1f4e8c; color:#fff;
  font:900 92px/1.3 Cairo; padding:14px 24px 30px; border-radius:16px; border:7px solid #fff;
  animation: hide 0s linear 2s forwards; }}
/* ترجمة: سطرين بحد أقصى، بعيد عن أزرار المنصة (يمين) والكابشن (تحت) */
.sub {{ position:absolute; top:1330px; left:90px; right:170px; text-align:center; color:#fff; opacity:0;
  font:800 54px/1.45 Cairo; text-shadow:0 3px 0 #000, 0 0 14px #000; }}
.sub span {{ background:#000b; padding:4px 18px 10px; border-radius:10px; box-decoration-break:clone; -webkit-box-decoration-break:clone; }}
{css_subs}
.wm {{ position:absolute; top:40px; left:40px; background:#c8312b; color:#fff; font:800 34px/1 Cairo; padding:10px 18px 16px; border-radius:8px; }}
.wm2 {{ position:absolute; top:880px; left:-100px; width:1280px; text-align:center; transform:rotate(-28deg);
  font:900 120px/1 Cairo; color:#c8312b; opacity:.13; pointer-events:none; }}
.tc {{ position:absolute; top:40px; right:40px; color:#fff; background:#000a; font:700 30px/1 Cairo; padding:8px 14px 12px; border-radius:6px; direction:ltr; }}
.tag {{ position:absolute; bottom:50px; right:40px; color:#1b1b1f; background:#f2b134; font:800 28px/1 Cairo; padding:8px 14px 12px; border-radius:6px; }}
</style></head><body><div class="st">
{html_shots}
<div class="mover fwd"><div class="paper"></div></div>
<div class="mover back"><div class="coinsm"></div></div>
<div class="change"><div class="paper" style="margin:0;width:100px;height:56px"></div><div class="coinsm" style="margin:0;width:60px;height:60px"></div><div class="coinsm" style="margin:0;width:60px;height:60px"></div></div>
<div class="drop"><div class="coinsm" style="margin:0;width:80px;height:80px"></div></div>
<div class="ost">الأجرة هتوصل إزاي؟</div>
{html_subs.replace('<div class="sub sub', '<div class="sub sub').replace('">', '"><span>').replace('</div>', '</span></div>')}
<div class="wm">مسودة · مش للنشر · v01 · كل اللقطات محتاجة تصوير</div>
<div class="wm2">رسم تخطيطي مؤقت</div>
<div class="tc" id="tc">00.0</div>

</div></body></html>'''
(HERE / 'animatic.html').write_text(page, encoding='utf-8')
print('ok', len(svgs), 'shots', len(subs), 'subs')
