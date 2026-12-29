"""Shared synthesis toolbox. Everything is deterministic given the rng passed in.
Loops are built on *circular* buffers (notes, reverb and noise wrap around the loop
point), so the seam is continuous by construction and needs no audible crossfade."""
import os, subprocess, zlib
import numpy as np
from scipy import signal, fft as sfft
from scipy.ndimage import gaussian_filter1d as _gf, maximum_filter1d

SR = 44100
CB = 64                       # control block size
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'audio'))
TAU = 2 * np.pi

def gaussian_filter1d(x, s, mode='reflect'):
    """Gaussian smoothing; FFT-based for wide kernels."""
    x = np.asarray(x, float)
    if s < 30: return _gf(x, max(s, 1e-3), mode=mode)
    p = int(5 * s) + 1
    y = x if mode == 'wrap' else np.pad(x, p, mode='edge')
    n = len(y); f = sfft.rfftfreq(n)
    y = sfft.irfft(sfft.rfft(y) * np.exp(-2 * (np.pi * s * f) ** 2), n)
    return y if mode == 'wrap' else y[p:-p]

def rng_for(name): return np.random.default_rng(zlib.crc32(name.encode()))
def N(sec): return int(round(sec * SR))
def T(sec): return np.arange(N(sec)) / SR
def db(x): return 10 ** (x / 20)
def hz(m): return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)

_NN = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(s):
    """'C#4', 'Bb3', optional cents suffix 'F4+30'."""
    cents = 0
    for sg in '+-':
        if sg in s[1:]:
            i = s.index(sg, 1); cents = float(s[i:]); s = s[:i]; break
    v = _NN[s[0]]; s = s[1:]
    while s[0] in '#b': v += 1 if s[0] == '#' else -1; s = s[1:]
    return v + 12 * (int(s) + 1) + cents / 100

# ---------------------------------------------------------------- envelopes
def curve(pts, n, smooth=0.0):
    """Piecewise-linear breakpoints [(sec, val)...] -> n samples."""
    t, v = zip(*pts)
    y = np.interp(np.arange(n) / SR, t, v)
    return gaussian_filter1d(y, smooth * SR, mode='nearest') if smooth else y

def fades(x, a=0.003, r=0.01):
    x = np.array(x, float); na, nr = min(N(a), x.shape[-1]), min(N(r), x.shape[-1])
    if na: x[..., :na] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nr: x[..., -nr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, nr + 1) / nr)
    return x

def wander(n, rate, rng, circ=False):
    """Smooth unit-variance random curve with bandwidth `rate` Hz."""
    m = max(8, int(np.ceil(n / CB)))
    f = sfft.rfftfreq(m, CB / SR)
    X = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * np.exp(-(f / rate) ** 2)
    X[0] = 0
    if not circ:                                     # generate longer, cut
        m2 = m * 2; f = sfft.rfftfreq(m2, CB / SR)
        X = (rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))) * np.exp(-(f / rate) ** 2); X[0] = 0
        c = sfft.irfft(X, m2)[:m]
    else: c = sfft.irfft(X, m)
    c = c / (c.std() + 1e-12)
    p = np.arange(n) * m / n
    return np.interp(p, np.arange(m + 1), np.append(c, c[0] if circ else c[-1]))

# ---------------------------------------------------------------- noise & filters
def fgain(pts):
    """dB-vs-frequency breakpoint curve -> callable gain(f)."""
    f, d = zip(*pts); lf = np.log(np.array(f, float)); d = np.array(d, float)
    return lambda x: 10 ** (np.interp(np.log(np.maximum(x, 1.0)), lf, d) / 20)

def circ_filter(x, g):
    """Zero-phase circular filtering by magnitude curve g(f)."""
    n = x.shape[-1]
    return sfft.irfft(sfft.rfft(x) * g(sfft.rfftfreq(n, 1 / SR)), n)

def filt(x, g, pad=0.25):
    p = N(pad); y = np.concatenate([np.zeros(p), x, np.zeros(p)])
    return circ_filter(y, g)[p:-p]

def bp(f0, q):  return lambda f: 1 / np.sqrt(1 + (q * (np.maximum(f, 1) / f0 - f0 / np.maximum(f, 1))) ** 2)
def lp(fc, o=4): return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * o))
def hp(fc, o=4): return lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, .01)) ** (2 * o))
def mul(*gs):
    def h(f):
        r = 1.0
        for g in gs: r = r * g(f)
        return r
    return h

def noise(n, rng): return rng.normal(size=n)

def tvshape(x, S, circ=False, nfft=1024):
    """Time-varying spectral shaping. S(f[:,None], t[None,:]) -> gain."""
    n = len(x); p = nfft * 2; hop = nfft // 4
    y = np.concatenate([x[-p:], x, x[:p]]) if circ else np.concatenate([np.zeros(p), x, np.zeros(p)])
    extra = (-len(y)) % hop; y = np.append(y, np.zeros(extra))
    f, t, X = signal.stft(y, SR, nperseg=nfft, noverlap=nfft - hop)
    tt = t - p / SR
    tt = tt % (n / SR) if circ else np.clip(tt, 0, n / SR)
    _, z = signal.istft(X * S(f[:, None], tt[None, :]), SR, nperseg=nfft, noverlap=nfft - hop)
    return z[p:p + n]

def at(arr):
    """Sample-rate curve -> callable usable inside S."""
    return lambda t: np.interp(t, np.arange(len(arr)) / SR, arr)

# ---------------------------------------------------------------- additive core
def _up(c, n):
    d = np.diff(np.append(c, c[-1]))
    r = np.arange(CB, dtype=np.float32) / CB
    return (c[:, None].astype(np.float32) + d[:, None].astype(np.float32) * r).ravel()[:n]

def additive(f0, amp, spec, rng, kmax=64, bright=None, fmax=13000, tilt=1.0):
    """Band-limited harmonic oscillator. spec(f) = resonator gain sampled at the
    instantaneous partial frequency, so vibrato produces natural timbral AM."""
    n = len(f0); ph = (TAU * (np.cumsum(f0) / SR % 1.0)).astype(np.float32)   # harmonics are integer multiples
    m = int(np.ceil(n / CB)); idx = np.arange(m) * CB
    fc = f0[idx]; ac = amp[idx]; b = np.ones(m) if bright is None else bright[idx]
    out = np.zeros(n, np.float32)
    lowest = max(float(f0.min()), 8)
    for k in range(1, min(kmax, int(fmax / lowest)) + 1):
        fk = fc * k
        a = ac * k ** (-tilt) * spec(fk) * np.exp(-(k - 1) * 0.22 * (1 - b))
        a = a * np.clip((fmax - fk) / 2500, 0, 1)
        if a.max() < 1e-6: continue
        out += _up(a, n) * np.sin(ph * np.float32(k) + np.float32(rng.uniform(0, TAU)))
    return out.astype(float)

def ripple(g, seed, depth=3.0):
    """Adds many narrow body modes to a smooth gain curve."""
    r = np.random.default_rng(seed)
    lf = np.linspace(np.log(60), np.log(16000), 260)
    d = gaussian_filter1d(r.normal(size=260), 1.6); d = d / d.std() * depth
    return lambda f: g(f) * 10 ** (np.interp(np.log(np.maximum(f, 1)), lf, d) / 20)

VIOLIN = ripple(fgain([(100, -25), (200, -9), (280, 0), (380, -5), (460, 1), (600, -2), (900, -4), (1300, -4),
                       (2000, -3), (2700, -1), (3500, -5), (5000, -15), (8000, -30), (14000, -55)]), 11, 2.6)
CELLO = ripple(fgain([(40, -14), (65, -4), (100, 0), (180, 1), (260, -2), (420, 0), (700, -5), (1200, -7), (2000, -9),
                      (3000, -14), (5000, -26), (9000, -45)]), 12, 2.4)
REED = ripple(fgain([(60, -8), (150, -1), (400, 0), (800, 1), (1300, -2), (2200, -4), (3200, -9), (5000, -18),
                     (8000, -32), (14000, -55)]), 13, 1.5)
ORGAN = ripple(fgain([(40, 0), (200, 0), (500, -3), (1000, -8), (2000, -17), (4000, -32), (9000, -55)]), 14, 1.5)

def formants(fs, bws=(80, 100, 140, 200, 260), gains=(0, -6, -12, -18, -26)):
    def g(f):
        r = 0
        for F, B, G in zip(fs, bws, gains): r = r + db(G) / np.sqrt(1 + ((f - F) / (B * 0.75)) ** 2)
        return r
    return g
VOW = dict(a=(700, 1150, 2600, 3300, 4200), o=(430, 780, 2500, 3200, 4200), u=(320, 700, 2300, 3200, 4200),
           e=(480, 1750, 2500, 3400, 4300), i=(290, 2150, 2950, 3500, 4400), oe=(430, 1500, 2300, 3200, 4200),
           y=(280, 1800, 2300, 3200, 4200), s=(300, 1600, 2600, 3500, 4600))

# ---------------------------------------------------------------- scores
def parse(score, beat, t0=0.0, vel=1.0):
    """'A4:1.5 B4/A4:1 -:1 | F4:2!' ; X/Y = grace note X before Y, '-' rest, '!' accent.
    -> [(t, dur, midi, vel)], '|' ignored."""
    ev, b = [], 0.0
    for tok in score.replace('|', ' ').split():
        acc = tok.endswith('!'); tok = tok.rstrip('!')
        nm, d = tok.split(':'); d = float(d)
        if nm != '-':
            v = vel * (1.25 if acc else 1.0)
            parts = nm.split('/'); t = b * beat; D = d * beat
            for g in parts[:-1]:
                gd = min(0.085, D * .2); ev.append((t0 + t, gd, midi(g), v * .85)); t += gd; D -= gd
            ev.append((t0 + t, D, midi(parts[-1]), v))
        b += d
    return ev, b * beat

def bowed(notes, rng, body=VIOLIN, vib=16, glide=0.022, stacc=1.0, attack=0.06, release=0.14, kmax=56,
          detune=0.0, bow=0.035, bright=0.85, tail=0.5, jitter=0.012, dip=0.35):
    """Phase-continuous bowed line: portamento, delayed vibrato, bow changes, rosin noise.
    Returns (start_time, signal)."""
    t0 = notes[0][0] - 0.05; end = max(a + d for a, d, _, _ in notes) + tail
    n = N(end - t0); m = int(np.ceil(n / CB)) + 1; cr = SR / CB
    pit = np.full(m, float(notes[0][2])); am = np.zeros(m); vb = np.zeros(m); prev_end = -9
    for i, (t, d, p, v) in enumerate(notes):
        t = t - t0 + rng.normal(0, jitter) * (d > .15); a = max(0, int(t * cr)); z = min(m, int((t + d * stacc) * cr))
        if z <= a + 1: z = a + 2
        pit[a:] = p + rng.normal(0, .025)
        x = np.linspace(0, 1, z - a)
        shape = 0.72 + 0.28 * np.sin(np.pi * x ** 0.8)
        am[a:z] = v * shape * (1 + rng.normal(0, .05))
        if d > .15 and a > 0 and t - prev_end < .05:             # bow change
            w = int(.035 * cr); am[max(0, a - w // 2):a + w] *= 1 - dip * rng.uniform(.5, 1)
        tt = np.arange(z - a) / cr
        vb[a:z] = np.clip((tt - .22) / .5, 0, 1) * (d > .45)
        prev_end = t + d * stacc
    pit = gaussian_filter1d(pit, glide * cr, mode='nearest')
    ke = np.concatenate([np.zeros(int(.4 * cr)), 1 - np.exp(-np.arange(int(.4 * cr)) / cr / (attack / 2.2))]);
    # asymmetric smoothing: fast attack, slower release
    env = np.zeros(m); e = 0.0; ca = np.exp(-1 / (cr * attack / 2.2)); cr_ = np.exp(-1 / (cr * release / 2.2))
    for i in range(m):
        c = ca if am[i] > e else cr_
        e = am[i] + (e - am[i]) * c; env[i] = e
    x = np.arange(m) * CB
    up = lambda c: np.interp(np.arange(n), x, c)
    env = up(env) * (1 + .06 * wander(n, 7, rng)); env = np.maximum(env, 0)
    vph = TAU * np.cumsum(5.3 + .35 * wander(n, 1.2, rng)) / SR
    cents = up(gaussian_filter1d(vb, .08 * cr)) * vib * np.sin(vph) + 4 * wander(n, 1.5, rng) + 1.5 * wander(n, 22, rng) + detune
    f = hz(up(pit)) * 2 ** (cents / 1200)
    br = np.clip(bright * (0.72 + .35 * env / (env.max() + 1e-9)), 0, 1)
    y = additive(f, env, body, rng, kmax, br)
    if bow:
        ph = np.cumsum(f) / SR % 1
        nz = filt(noise(n, rng), mul(hp(700, 2), body, lp(6500, 2)))
        nz /= nz.std() + 1e-9
        y += nz * env * bow * (0.45 + 0.55 * ph) * y.std() / (env.std() + env.mean() + 1e-9) * 1.6
    return t0, fades(y, .002, .02)

def ensemble(notes, rng, voices=4, spread=9, **kw):
    """Several players; returns (t0, stereo)."""
    L = []
    for v in range(voices):
        s = np.random.default_rng(rng.integers(1 << 31))
        L.append(bowed(notes, s, detune=(v - (voices - 1) / 2) * spread * 2 / max(1, voices - 1) + s.normal(0, 1.5), jitter=.022, **kw))
    t0 = L[0][0]; n = max(len(y) for _, y in L); out = np.zeros((2, n))
    for v, (_, y) in enumerate(L):
        p = 0 if voices == 1 else (v / (voices - 1) - .5) * 1.2
        out[0, :len(y)] += y * np.cos((p + 1) * np.pi / 4); out[1, :len(y)] += y * np.sin((p + 1) * np.pi / 4)
    return t0, out / np.sqrt(voices)

def reed(f, dur, rng, vel=1.0, ranks=((0, 1), (8, .7)), body=REED, attack=.07, release=.16, kmax=40, bellows=.05, tilt=.85, breath=.012):
    """Free reed (accordion / pump organ): detuned ranks, slow-speaking attack, bellows."""
    n = N(dur + release + .05); t = np.arange(n) / SR
    env = np.clip(t / attack, 0, 1) ** 1.3 * np.clip((dur + release - t) / release, 0, 1) ** 1.6
    env = env * (1 + bellows * wander(n, 3, rng)) * vel
    y = np.zeros(n)
    for c, g in ranks:
        fr = f * 2 ** ((c + rng.normal(0, 1) - 12 * np.exp(-t / .035) + 1.5 * wander(n, 1, rng)) / 1200)
        y += g * additive(fr, env, body, rng, kmax, .7 + .3 * env / (env.max() + 1e-9), tilt=tilt)
    if breath: y += filt(noise(n, rng), mul(hp(400, 1), lp(3000, 1))) * env * breath
    return fades(y, .002, .01)

def pluck(f, dur, rng, bright=.5, t60=3.0, pos=.17, body=None, detune=1.5):
    """Karplus-Strong with Lagrange fractional delay, two slightly detuned polarisations."""
    n = N(dur); out = np.zeros(n)
    for c, g, tm in ((0, 1, 1), (detune, .55, .6)):
        ff = f * 2 ** (c / 1200); a = .02 + .2 * (1 - bright) * min(1, 300 / ff + .2)
        P = SR / ff - 1.0                      # minus the FIR group delay
        M = int(P) - 1; d = P - M              # d in [1,2)
        L = np.array([-(d-1)*(d-2)*(d-3)/6, d*(d-2)*(d-3)/2, -d*(d-1)*(d-3)/2, d*(d-1)*(d-2)/6])
        h = np.convolve(L, [a, 1 - 2 * a, a]) * 10 ** (-3 / (ff * t60 * tm))
        den = np.zeros(M + 6); den[0] = 1; den[M:M + 6] = -h
        p = int(SR / ff); e = rng.normal(size=p); e -= e.mean()
        e = np.convolve(e, signal.windows.hann(max(3, int(3 + (1 - bright) * 14))), 'same')
        x = np.zeros(n); x[:min(p, n)] = e[:n]
        q = max(1, int(pos * p)); x[q:] -= .9 * x[:-q].copy()
        out += g * signal.lfilter([1.0], den, x)
    if body: out = filt(out, body)
    out = signal.sosfilt(signal.butter(2, 50, 'hp', fs=SR, output='sos'), out)
    out /= np.abs(out).max() + 1e-9
    return fades(out, .0008, .08)
LANGELEIK = ripple(fgain([(60, -18), (150, -5), (240, 1), (500, 0), (900, 1), (1800, -1), (3500, -5), (6000, -12), (12000, -30)]), 21, 3)
HARP = ripple(fgain([(50, -6), (110, 0), (400, 0), (1200, -5), (3000, -13), (7000, -28), (14000, -50)]), 22, 2)

CHURCH = [(.5, .6, 1.0), (1, .8, .72), (1.193, .75, .6), (1.506, .4, .45), (2.0, 1, .5), (2.51, .3, .28), (2.66, .28, .25),
          (3.01, .4, .22), (4.17, .28, .15), (5.43, .18, .1), (6.79, .1, .07)]
def bell(f, dur, rng, t60=6.0, strike=.5, partials=CHURCH, warble=1.2, bright=1.0):
    n = N(dur); t = np.arange(n) / SR; y = np.zeros(n)
    for i, (r, a, d) in enumerate(partials):
        fr = f * r * (1 + rng.normal(0, .002))
        if fr > 14000: continue
        a = a * bright ** i; dec = np.exp(-6.9 * t / (t60 * d))
        dt = rng.uniform(.3, 1) * warble
        y += a * dec * (np.sin(TAU * fr * t + rng.uniform(0, TAU)) + .6 * np.sin(TAU * (fr + dt) * t + rng.uniform(0, TAU)))
    # FM clang at the strike
    y += strike * np.exp(-t / .06) * np.sin(TAU * f * 2.76 * t + 3 * np.exp(-t / .03) * np.sin(TAU * f * 3.73 * t))
    return fades(y / np.abs(y).max(), .0015, .3)

def drum(f, rng, dur=1.4, tone=.5, drop=.7, snap=.2):
    n = N(dur); t = np.arange(n) / SR; y = np.zeros(n)
    for r, a, d in ((1, 1, 1), (1.59, .45, .5), (2.14, .3, .4), (2.3, .22, .35), (2.92, .12, .25)):
        ph = TAU * np.cumsum(f * r * (1 + drop * np.exp(-t / .028))) / SR
        y += a * np.exp(-t / (tone * d)) * np.sin(ph + rng.uniform(0, 1))
    y += snap * filt(noise(n, rng), mul(hp(150, 1), lp(1600, 2))) * np.exp(-t / .03) * 2
    return fades(np.tanh(1.3 * y), .001, .1)

def choir(notes_f, dur, rng, vowel='o', voices=3, attack=1.2, release=1.8, vib=22):
    n = N(dur + release); t = np.arange(n) / SR; out = np.zeros((2, n)); g = formants(VOW[vowel])
    env0 = np.clip(t / attack, 0, 1) ** 1.5 * np.clip((dur + release - t) / release, 0, 1) ** 1.5
    for f in notes_f:
        for v in range(voices):
            c = rng.normal(0, 9) + vib * np.sin(TAU * np.cumsum(rng.uniform(4.6, 5.6) + .3 * wander(n, 1, rng)) / SR + rng.uniform(0, 6)) + 7 * wander(n, 1.5, rng)
            y = additive(f * 2 ** (c / 1200), env0 * (1 + .1 * wander(n, 2, rng)), g, rng, 40, fmax=6000, tilt=1.1)
            y += filt(noise(n, rng), g) * env0 * .015
            p = rng.uniform(.15, .85) * np.pi / 2; out[0] += y * np.cos(p); out[1] += y * np.sin(p)
    return out / np.sqrt(len(notes_f) * voices)

def modal(freqs, decs, amps, dur, rng):
    t = T(dur); y = np.zeros(len(t))
    for f, d, a in zip(freqs, decs, amps): y += a * np.exp(-t / d) * np.sin(TAU * f * t + rng.uniform(0, .5))
    return y

def bubble(f, d, rise=.6):
    t = T(min(d * 7, .4)); return np.sin(TAU * f * np.cumsum(1 + rise * t / d * .3) / SR) * np.exp(-t / d) * np.minimum(1, t / .0012)

def put(buf, y, t, g=1.0):
    """Linear add with clipping at buffer end."""
    i = N(t); e = min(len(buf), i + len(y))
    if e > i: buf[i:e] += g * y[:e - i]

def cput(buf, y, t, g=1.0):
    """Circular add."""
    n = len(buf); i = N(t) % n
    while len(y):
        k = min(len(y), n - i); buf[i:i + k] += g * y[:k]; y = y[k:]; i = 0

# ---------------------------------------------------------------- reverb
def make_ir(t60=2.8, seed=5, pre=.018, damp=.35, size=1.0, low=1.15, dur=None):
    """Stereo IR: sparse early reflections + dense velvet-ish tail with per-band decay."""
    r = np.random.default_rng(seed); n = N(dur or t60 * 1.25); t = np.arange(n) / SR; ir = np.zeros((2, n))
    bands = [(60, 250, low), (250, 800, 1.0), (800, 2200, .85), (2200, 5000, .85 * (1 - damp)), (5000, 11000, .6 * (1 - damp) ** 1.5)]
    for c in range(2):
        for lo, hi, k in bands:
            b = signal.sosfiltfilt(signal.butter(2, [lo, hi], 'bp', fs=SR, output='sos'), r.normal(size=n))
            ir[c] += b * np.exp(-6.9 * t / (t60 * k)) * (1 - np.exp(-t / (.03 * size)))
        for i in range(14):
            d = N(.007 + .075 * size * r.random() ** 1.3); ir[c, d:d + 40] += r.choice([-1, 1]) * 2.2 * np.exp(-i * .1) * signal.windows.hann(40) * .3
    ir = np.concatenate([np.zeros((2, N(pre))), ir], 1)[:, :n]
    ir *= .5 + .5 * np.cos(np.pi * np.clip((t - t[-1] * .8) / (t[-1] * .2), 0, 1))
    return ir / np.sqrt((ir ** 2).sum() / 2)

def circ_conv(x, ir):
    n = x.shape[-1]; h = np.zeros((ir.shape[0], n))
    for c in range(ir.shape[0]):
        for s in range(0, ir.shape[1], n):
            seg = ir[c, s:s + n]; h[c, :len(seg)] += seg
    return sfft.irfft(sfft.rfft(x) * sfft.rfft(h), n)

def verb(x, wet=.25, t60=1.6, seed=5, extra=None, **kw):
    """Mono one-shot reverb, extends the tail."""
    ir = make_ir(t60, seed, **kw)[0]; e = N(extra if extra is not None else t60 * .9)
    y = np.append(x, np.zeros(e)); w = signal.fftconvolve(x, ir)[:len(y)]
    y[:len(w)] += wet * w * 1.0
    return fades(y, 0, min(.25, e / SR))

class Mix:
    """Stereo circular mixer with a reverb send."""
    def __init__(s, dur): s.n = N(dur); s.dry = np.zeros((2, s.n)); s.wet = np.zeros((2, s.n))
    def add(s, y, t=0.0, g=1.0, pan=0.0, send=.4):
        a = (pan + 1) * np.pi / 4
        st = np.stack([y * np.cos(a), y * np.sin(a)]) if y.ndim == 1 else y * np.array([[np.cos(a)], [np.sin(a)]]) * 1.414
        for c in range(2):
            cput(s.dry[c], st[c], t, g); cput(s.wet[c], st[c], t, g * send)
    def render(s, ir, sympathetic=None):
        w = circ_conv(s.wet, ir)
        return s.dry + w
def sympathetic(x, freqs, t60=2.5, g=.05):
    """Hardanger under-strings: ring a bank of tuned resonators with the dry signal."""
    t = T(t60); ir = np.zeros(len(t))
    r = np.random.default_rng(3)
    for f in freqs:
        for k in (1, 2, 3, 4): ir += np.exp(-6.9 * t * (1 + .3 * k) / t60) * np.sin(TAU * f * k * t + r.uniform(0, 6)) / k
    ir /= np.sqrt((ir ** 2).sum())
    w = signal.fftconvolve(x, ir); y = np.append(x, np.zeros(len(w) - len(x)))
    return y + g * w * (x.std() / (w[:len(x)].std() + 1e-9)) * 4

# ---------------------------------------------------------------- mastering / IO
def lufs(x):
    x = np.atleast_2d(x)
    s1 = [1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585]
    s2 = [1.0, -2.0, 1.0, 1, -1.99004745483398, .99007225036621]   # 48k coefs: <0.1 LU off at 44.1k
    y = signal.sosfilt([s1, s2], x, axis=-1); h = N(.1); m = y.shape[-1] // h
    p = (y[:, :m * h] ** 2).reshape(len(y), m, h).mean(2).sum(0)
    b = np.convolve(p, np.ones(4) / 4, 'valid') if m >= 4 else np.array([p.mean()])
    L = -.691 + 10 * np.log10(b + 1e-12); g = b[L > -70]
    if not len(g): return -99
    th = -.691 + 10 * np.log10(g.mean()) - 10; g = g[-.691 + 10 * np.log10(g) > th]
    return -.691 + 10 * np.log10(g.mean())

def limit(x, ceil=-3.0, look=.004, rel=.12):
    """Look-ahead limiter, circular so loop seams survive."""
    x = np.atleast_2d(x); c = db(ceil); pk = np.abs(x).max(0); w = N(look)
    g = np.minimum(1, c / np.maximum(pk, 1e-9)); red = 1 - g
    red = maximum_filter1d(red, 2 * w + 1, mode='wrap')
    if red.max() <= 0: return x
    red = np.maximum(red, gaussian_filter1d(maximum_filter1d(red, N(rel), mode='wrap'), N(rel) / 5, mode='wrap') * .9)
    red = gaussian_filter1d(red, w / 2.5, mode='wrap')
    y = x * (1 - red); return np.clip(y, -c * 1.03, c * 1.03)

def _encode(p, x):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(len(x)), '-i', '-', '-c:a', 'libvorbis',
                    '-q:a', '4', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', p],
                   input=x.T.astype('<f4').tobytes(), check=True)
def _seam(p, ch):
    """Codec-induced discontinuity at the loop point of an encoded file (2nd difference, absolute)."""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(b, '<f4').reshape(-1, ch); z = np.concatenate([y[-8:], y[:8]]); d = np.abs(np.diff(z, 2, axis=0))
    return d[5:9].max()

def save(name, x, loud=None, peak=-3.0, drive=0.0, loop=False, roll=False):
    """loud: target LUFS (with limiter); None = peak normalise. drive: dB pushed into the limiter to
    tame spiky transients. loop: no edge fades. roll: start point is arbitrary, so rotate the loop to
    wherever the Vorbis edge error is smallest."""
    x = np.atleast_2d(np.asarray(x, float)); assert np.isfinite(x).all(), name
    if loop or loud is not None: x = x - x.mean(-1, keepdims=True)
    else: x = np.stack([fades(filt(c, hp(24, 2)), .0007, .012) for c in x])
    if loud is None:
        x = x / np.abs(x).max() * db(peak)
        if drive: x = limit(x * db(drive), peak, .0015, .04); x = x / np.abs(x).max() * db(peak)
    else:
        for _ in range(3): x = limit(x * db(loud - lufs(x)), peak)
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + '.ogg'); _encode(p, x)
    if roll:
        n = x.shape[1]; q = np.abs(x).max(0); q = gaussian_filter1d(q, 400, mode='wrap'); best = (_seam(p, len(x)), 0)
        for i in range(8):
            seg = q[i * n // 8:(i + 1) * n // 8]; k = i * n // 8 + int(seg.argmin())
            _encode(p, np.roll(x, -k, 1)); best = min(best, (_seam(p, len(x)), k))
        x = np.roll(x, -best[1], 1); _encode(p, x)
    print(f'{name:12s} {x.shape[1]/SR:7.2f}s ch{len(x)} peak {20*np.log10(np.abs(x).max()):6.1f} LUFS {lufs(x):6.1f}', flush=True)

def run(table, argv):
    import time
    for k in (argv or table):
        t = time.time(); table[k](); print(f'   ({time.time()-t:.1f}s)', flush=True)
