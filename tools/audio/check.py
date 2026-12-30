"""Decode every OGG and report: length, peak, loudness, silence, seam, spectral balance. --img DIR writes spectrogram sheets."""
import sys, glob, json
from dsp import *
from PIL import Image, ImageDraw
LOOPS = 'reel_loop heartbeat sea_calm sea_rough wind night rain underwater engine tavern theme sail_day sail_night harbor island chase havn_natt havn_skjelvika havn_klokkar havn_flate havn_krogh havn_null havn_umal sjo_morgen sjo_kveld sjo_skodde sjo_storm uro kai brenning furu lyng skrog rigg fabrikk tare'.split()
def load(p):
    ch = int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, '<f4').reshape(-1, ch).T.astype(float)
def spec_img(x, w=620, h=250, fmin=30, fmax=16000):
    m = x.mean(0); nf = 4096 if len(m) > 3 * SR else 1024
    hop = max(1, len(m) // w); m = np.pad(m, nf // 2)
    fr = np.stack([m[i * hop:i * hop + nf] for i in range(w)]) * np.hanning(nf); M = np.abs(np.fft.rfft(fr, nf * 2 if nf < 2000 else nf)) / nf * 4
    f = np.geomspace(fmin, fmax, h)[::-1]; fi = f / (SR / 2) * (M.shape[1] - 1); lo = fi.astype(int)
    D_ = 20 * np.log10(M[:, lo] * (1 - fi % 1) + M[:, np.minimum(lo + 1, M.shape[1] - 1)] * (fi % 1) + 1e-7).T
    v = np.clip((D_ + 95) / 75, 0, 1); rgb = np.stack([v ** .8, v ** 2, .5 * np.sin(np.pi * v) + v ** 6 * .5], -1); im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('uint8'))
    d = ImageDraw.Draw(im)
    for q in (100, 1000, 5000): y = int(h * (1 - np.log(q / fmin) / np.log(fmax / fmin))); d.line([(0, y), (6, y)], fill='white'); d.text((8, y - 5), str(q), fill='white')
    return im
if __name__ == '__main__':
    a = sys.argv[1:]; img = None
    if '--img' in a: i = a.index('--img'); img = a[i + 1]; del a[i:i + 2]
    ids = a or sorted(os.path.basename(p)[:-4] for p in glob.glob(OUT + '/*.ogg')); tiles = []
    for k in ids:
        x = load(f'{OUT}/{k}.ogg'); n = x.shape[1]; m = x.mean(0); P = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); B = [P[(f >= l) & (f < h)].sum() / P.sum() * 100 for l, h in ((0, 60), (60, 250), (250, 1000), (1000, 4000), (4000, 22050))]
        r = np.sqrt((x[:, :n // 2205 * 2205] ** 2).mean(0).reshape(-1, 2205).mean(1)); sil = (r < 10 ** (-60 / 20)).mean() * 100
        s = f'{k:12s} n={n:8d} {n/SR:7.3f}s pk {20*np.log10(np.abs(x).max()):5.1f} L {lufs(x):6.1f} sil {sil:3.0f}% bands ' + ' '.join(f'{b:3.0f}' for b in B)
        if k in LOOPS:
            j = np.abs(x[:, 0] - x[:, -1]).max(); d = np.abs(np.diff(x)); y = np.concatenate([x[:, -4410:], x[:, :4410]], 1)
            hf = np.abs(signal.sosfilt(signal.butter(4, 6000, 'hp', fs=SR, output='sos'), y)); s += f' | seam step {j/np.quantile(d, .999):.2f}x p99.9, HF@seam {hf[:, 4390:4450].max()/ (np.quantile(np.abs(signal.sosfilt(signal.butter(4, 6000, "hp", fs=SR, output="sos"), x)), .999)+1e-9):.2f}x, RMS {20*np.log10(y[:, 4410:].std()/y[:, :4410].std()):+.1f}dB'
        else: s += f' | start {np.abs(x[:, 0]).max():.4f} end {np.abs(x[:, -1]).max():.4f}'
        print(s)
        if img: t = spec_img(x); ImageDraw.Draw(t).text((60, 4), f'{k} {n/SR:.1f}s', fill='white'); tiles.append(t)
    for s in range(0, len(tiles), 9):
        S = Image.new('RGB', (3 * 625, 3 * 255))
        for i, t in enumerate(tiles[s:s + 9]): S.paste(t, (i % 3 * 625, i // 3 * 255))
        S.save(f'{img}/spec{s//9}.png')
