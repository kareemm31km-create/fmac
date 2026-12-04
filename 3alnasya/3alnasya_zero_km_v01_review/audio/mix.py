"""صفر كيلو — مكس الصوت: أصوات vidIQ + موسيقى خفيفة ومؤثرات مولّدة هنا (NumPy)."""
import json, subprocess, wave
from pathlib import Path
import numpy as np
SR = 48000; HERE = Path(__file__).parent
tl = json.load(open(HERE.parent / 'timeline.json')); DUR = tl['dur']; n = int(DUR * SR)
rng = np.random.default_rng(3)

def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(HERE / 'vo' / f), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)

def place(tr, c, at, g=1.0):
    i = int(at * SR); j = min(len(tr), i + len(c)); tr[i:j] += g * c[:j - i]

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))

vo = np.zeros(n)
for name, at in tl['lines']: place(vo, load(name + '.mp3'), at)

# موسيقى: باد هادي (لا صغير ← فا ← دو ← صول)، 4 ثواني لكل كورد
t = np.arange(n) / SR; mus = np.zeros(n)
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
for k in range(int(DUR // 4) + 1):
    s, e = k * 4.0, min(DUR, k * 4.0 + 4.6)
    i, j = int(s * SR), int(e * SR); tt = t[i:j] - s
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (e - s - tt) / 0.8)
    for m in chords[k % 4] + [chords[k % 4][0] - 12]:
        fr = 440 * 2 ** ((m - 69) / 12)
        mus[i:j] += env * (np.sin(2 * np.pi * fr * tt) + .3 * np.sin(4 * np.pi * fr * tt)) * .2
# نبض خفيف (بلاك) كل نص ثانية
for b in np.arange(0, DUR, 0.5):
    m = chords[int(b // 4) % 4][1] + 12; fr = 440 * 2 ** ((m - 69) / 12); L = int(.35 * SR); tt = np.arange(L) / SR
    place(mus, np.sin(2 * np.pi * fr * tt) * np.exp(-9 * tt) * .25, b)
mus = mus / np.abs(mus).max()

# مؤثرات: ووش على كل قطع + ضربة على النص الكبير
fx = np.zeros(n)
def whoosh():
    L = int(.5 * SR); x = band(rng.normal(0, 1, L), 300, 6000); e = np.sin(np.pi * np.arange(L) / L) ** 2; return .35 * x * e / np.abs(x).max()
def hit():
    L = int(.6 * SR); tt = np.arange(L) / SR; return .6 * np.sin(2 * np.pi * 60 * tt * (1 + 2 * np.exp(-20 * tt))) * np.exp(-6 * tt)
for a, b, _ in tl['shots'][1:]: place(fx, whoosh(), a - .25)
for at in (3.9, 11.5, 14.2, 29.4): place(fx, hit(), at)
place(fx, whoosh() * .6, 21.2)
def chime():
    L = int(1.6 * SR); tt = np.arange(L) / SR
    return sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-3 * tt) for f, a in [(1318.5, .35), (1975.5, .2), (2637, .12)])
place(fx, chime(), 31.15)

env = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same')
mix = vo + .16 * mus * (1 - .5 * np.clip(env * 2, 0, 1)) + fx
fade = np.ones(n); s = int((DUR - .6) * SR); fade[s:] = np.linspace(1, 0, n - s); mix *= fade

def write(p, x):
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
(HERE / 'stems').mkdir(exist_ok=True)
write(HERE / 'stems/vo.wav', vo); write(HERE / 'stems/music.wav', .16 * mus); write(HERE / 'stems/sfx.wav', fx)
write(HERE / '_pre.wav', mix / np.abs(mix).max() * .7)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / '_pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(SR), str(HERE / 'mix_v01.wav')], check=True)
(HERE / '_pre.wav').unlink(); print('ok')
