"""ع الناصية · الأجرة في الميكروباص — مكس الصوت (~24 ث)
أصوات: vidIQ (ElevenLabs) — مؤثرات مولّدة هنا بالكامل (NumPy)، بلا مكتبات خارجية.
python3 mix.py  →  mix_v01.wav · mix_v01_phone_sim.wav · stems/ · timeline.json
"""
import json, subprocess, wave
from pathlib import Path
import numpy as np

SR = 48000
DUR = 24.0
HERE = Path(__file__).parent
rng = np.random.default_rng(7)


def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(HERE / 'vo' / name), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def fft_band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def coin(strength=1.0):
    """نقرة عملة معدنية: نغمات غير متناسقة بتخمد بسرعة."""
    n = int(0.45 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    base = rng.uniform(2800, 3600)
    for ratio, amp, dec in [(1, 1, 18), (1.47, .6, 22), (2.09, .45, 26), (2.78, .3, 30), (3.9, .2, 40)]:
        y += amp * np.sin(2 * np.pi * base * ratio * t + rng.uniform(0, 6)) * np.exp(-dec * t)
    click = rng.normal(0, 1, n) * np.exp(-400 * t)
    return strength * (0.5 * y / 2.5 + 0.25 * click)


def coins(times, strength=1.0):
    n = int((max(times) + 0.5) * SR); y = np.zeros(n)
    for tt in times:
        c = coin(strength * rng.uniform(.7, 1)); i = int(tt * SR); y[i:i + len(c)] += c[:n - i]
    return y


def paper(dur=0.35):
    """خشخشة ورقة: ضوضاء مفلترة بنبضات."""
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.clip(np.sin(np.pi * t / dur), 0, 1) ** 0.6
    crackle = (rng.random(n) < 0.02) * rng.normal(0, 1, n)
    y = fft_band(rng.normal(0, 1, n) * 0.25 + crackle, 1500, 9000) * env
    return 0.5 * y / (np.abs(y).max() + 1e-9)


def idle_bed():
    """موتور ميكروباص واقف + جو شارع بعيد."""
    n = int(DUR * SR); t = np.arange(n) / SR
    rpm = 13.5 + 0.4 * np.sin(2 * np.pi * 0.23 * t)  # ~800 لفة/د
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    eng = sum(a * np.sin(k * ph) for k, a in [(2, 1), (4, .5), (6, .25), (8, .12)])
    eng *= 1 + 0.25 * np.sin(ph)
    eng += fft_band(rng.normal(0, 1, n), 40, 220) * 0.6
    street = fft_band(rng.normal(0, 1, n), 120, 2500)
    street *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t + 1)
    return 0.05 * eng / np.abs(eng).max() + 0.025 * street / np.abs(street).max()


def place(track, clip, at, gain=1.0):
    i = int(at * SR); j = min(len(track), i + len(clip)); track[i:j] += gain * clip[:j - i]


# ---- التايملاين ----
LINES = [  # (الوقت, الملف, الشخصية, النص)
    (0.12, 'adam_01.mp3', 'آدم', 'واحد لحدّ آخر الخط'),
    (2.90, 'salma_01.mp3', 'سلمى', 'آدم قاعد ورا. شوف الورقة هتمشي إزاي.'),
    (9.00, 'pax_front.mp3', 'راكب قدّام', 'واحد لآخر الخط'),
    (15.00, 'pax_change.mp3', 'راكب', 'باقي آخر الخط يا جماعة'),
    (21.10, 'adam_02.mp3', 'آدم', 'أيوه، بتاعي. تسلم.'),
]
SFX = [  # (الوقت, النوع, الوصف)
    (0.00, 'paper', 'الورقة في إيد آدم (أول فريم)'),
    (3.10, 'paper', 'إيد ← إيد'), (4.60, 'paper', 'إيد ← إيد'), (6.20, 'paper', 'إيد ← إيد'),
    (8.40, 'paper', 'الورقة توصل للراكب اللي قدّام'),
    (11.50, 'coins', 'السواق يرجّع الباقي: فكة في الإيد'),
    (17.40, 'coins_soft', 'الباقي راجع لورا'), (18.80, 'paper', 'إيد ← إيد'), (20.20, 'coins_soft', 'إيد ← إيد'),
    (23.45, 'coins_end', 'الفكة تنزل في كفّ آدم (القفلة)'),
]

n = int(DUR * SR)
vo, fx, bed = np.zeros(n), np.zeros(n), idle_bed()
timeline = []
for at, f, who, text in LINES:
    c = load(f); place(vo, c, at)
    timeline.append({'start': round(at, 2), 'end': round(at + len(c) / SR, 2), 'speaker': who, 'text': text, 'file': f'vo/{f}'})
for at, kind, desc in SFX:
    if kind == 'paper': place(fx, paper(), at, .55)
    elif kind == 'coins': place(fx, coins([0, .07, .16, .22, .31]), at, .9)
    elif kind == 'coins_soft': place(fx, coins([0, .09, .2], .6), at, .7)
    elif kind == 'coins_end': place(fx, coins([0, .05, .12, .2]), at, 1.0)
    timeline.append({'start': at, 'sfx': kind, 'desc': desc})

# الجو بيوطى تحت الكلام (ducking)
env = lowpass((np.abs(vo) > 0.02).astype(float), 3.0)
bed_d = bed * (1 - 0.55 * np.clip(env * 3, 0, 1))
# قطع في الآخر: الجو يقفل مع آخر فكة
fade = np.ones(n); s = int(23.6 * SR); fade[s:] = np.linspace(1, 0, n - s)
mix = (vo * 1.0 + fx + bed_d) * fade


def write(path, x):
    x = np.clip(x, -1, 1); d = (x * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())


stems = HERE / 'stems'; stems.mkdir(exist_ok=True)
write(stems / 'vo.wav', vo); write(stems / 'sfx.wav', fx); write(stems / 'bed.wav', bed_d)
write(HERE / '_premix.wav', mix / (np.abs(mix).max() + 1e-9) * 0.7)
# ضبط اللاودنس: ‎-14 LUFS، ‏True peak ‎-1.5
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / '_premix.wav'),
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(SR), str(HERE / 'mix_v01.wav')], check=True)
# محاكاة سماعة موبايل: 300 هرتز–4 ك، مونو
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'mix_v01.wav'),
                '-af', 'highpass=f=300,highpass=f=300,lowpass=f=4000,lowpass=f=4000', str(HERE / 'mix_v01_phone_sim.wav')], check=True)
(HERE / '_premix.wav').unlink()
json.dump(timeline, open(HERE / 'timeline.json', 'w'), ensure_ascii=False, indent=1)
print('ok')
