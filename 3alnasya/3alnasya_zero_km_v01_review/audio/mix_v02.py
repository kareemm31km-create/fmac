"""صفر كيلو v02 — موسيقى إيقاعية خفيفة (جيتار نقر + إيقاع) ومؤثرات (ووش، بوب، دبوس) مولّدة هنا.
python3 audio/mix_v02.py → audio/music_sfx_v02.wav (من غير صوت) + audio/mix_v02_tempvo.wav (بأصوات vidIQ المؤقتة)"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
SR = 48000; HERE = Path(__file__).parent
tl = json.load(open(HERE.parent / 'timeline_v02.json')); DUR = tl['dur']; n = int(DUR * SR)
rng = np.random.default_rng(11)
def place(tr, c, at, g=1.0):
    i = int(at * SR); j = min(len(tr), i + len(c));
    if i < len(tr): tr[i:j] += g * c[:j - i]
def ks(freq, dur=1.2, damp=.996):  # Karplus-Strong نقرة وتر
    N = int(SR / freq); buf = rng.uniform(-1, 1, N); out = np.empty(int(dur * SR))
    for i in range(len(out)):
        out[i] = buf[i % N]; buf[i % N] = damp * .5 * (buf[i % N] + buf[(i + 1) % N])
    return out * np.exp(-np.arange(len(out)) / SR * 2.2)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 104; beat = 60 / BPM; e8 = beat / 2
prog = [[57, 64, 69, 72], [53, 60, 65, 69], [48, 55, 64, 67], [55, 62, 67, 71]]  # Am F C G
cache = {}
def note(m):
    if m not in cache: cache[m] = ks(mf(m))
    return cache[m]
mus = np.zeros(n); t = 0.0; k = 0
pattern = [0, 2, 1, 3, 2, 1, 3, 2]
while t < DUR:
    ch = prog[(k // 8) % 4]; place(mus, note(ch[pattern[k % 8]]), t, .5)
    if k % 8 == 0: place(mus, note(ch[0] - 12), t, .6)
    t += e8; k += 1
perc = np.zeros(n); L = int(.25 * SR); tt = np.arange(L) / SR
kick = np.sin(2 * np.pi * 55 * tt * (1 + 3 * np.exp(-30 * tt))) * np.exp(-14 * tt)
sh = rng.normal(0, 1, int(.06 * SR)); sh = np.diff(np.r_[0, sh]) * np.exp(-np.arange(len(sh)) / SR * 60)
t = 0.0; k = 0
while t < DUR:
    if k % 4 in (0, 3) and k % 8 != 7: place(perc, kick, t, .7)
    place(perc, sh, t + e8 / 2, .12); t += e8; k += 1
music = mus / np.abs(mus).max() * .8 + perc / np.abs(perc).max() * .5
music[:int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def whoosh():
    L = int(.45 * SR); x = band(rng.normal(0, 1, L), 400, 7000); e = np.sin(np.pi * np.arange(L) / L) ** 2; return .4 * x * e / np.abs(x).max()
def pop():
    L = int(.18 * SR); tt = np.arange(L) / SR; return .5 * np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * np.exp(-25 * tt)
def tick():
    L = int(.08 * SR); tt = np.arange(L) / SR; return .18 * np.sin(2 * np.pi * 1800 * tt) * np.exp(-60 * tt)
fx = np.zeros(n)
for a, b, _ in tl['shots'][1:]: place(fx, whoosh(), a - .2)
for s in tl['stamps']: place(fx, pop(), s)
for grp in tl['pins']:
    for p in grp: place(fx, tick(), p + .2)
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(HERE / 'vo' / f), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)
vo = np.zeros(n)
for name, at in tl['lines']: place(vo, load(name + '.mp3'), at)
fade = np.ones(n); s0 = int((DUR - .7) * SR); fade[s0:] = np.linspace(1, 0, n - s0)
def write(p, x):
    with wave.open(str(p), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def norm(x, out, lufs):
    write(HERE / '_p.wav', x / np.abs(x).max() * .7)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / '_p.wav'), '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=9', '-ar', str(SR), str(out)], check=True)
    (HERE / '_p.wav').unlink()
(HERE / 'stems_v02').mkdir(exist_ok=True)
write(HERE / 'stems_v02/music.wav', .25 * music); write(HERE / 'stems_v02/sfx.wav', fx)
norm((.25 * music + fx) * fade, HERE / 'music_sfx_v02.wav', -16)
env = np.convolve((np.abs(vo) > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), 'same')
norm((vo + .14 * music * (1 - .45 * np.clip(env * 2, 0, 1)) + .8 * fx) * fade, HERE / 'mix_v02_tempvo.wav', -14)
print('ok')
