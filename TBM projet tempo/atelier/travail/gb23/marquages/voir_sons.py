# -*- coding: utf-8 -*-
"""Image de controle des sons : spectrogramme (0 a 6 kHz, 60 dB) et forme d'onde de chaque wav. python voir_sons.py <dossier des wav> <image.png>"""
import sys, os, wave
import numpy as np
from PIL import Image, ImageDraw
D, S = sys.argv[1], sys.argv[2]; NOMS = [f[:-4] for f in sorted(os.listdir(D)) if f.endswith(".wav")]; W = 1500; BL = []
for nom in NOMS:
    with wave.open(os.path.join(D, nom + ".wav"), "rb") as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    n = 1024 if len(x) > sr else 256; pas = max(1, len(x) // W); X = np.concatenate([np.zeros(n // 2), x, np.zeros(n)]); T = np.arange(0, len(x), pas)[:W]; wn = np.hanning(n); M = np.stack([np.abs(np.fft.rfft(X[t:t + n] * wn, 4096))[:int(6000 * 4096 / sr)] for t in T], 1); L = 20 * np.log10(M + 1e-9); L = np.clip((L - L.max() + 60) / 60, 0, 1)[::-1]
    im = Image.fromarray((np.stack([L ** .8 * 255, L ** 1.6 * 255, 255 * (1 - (1 - L) ** 3) * (1 - .3 * L)], -1)).astype(np.uint8)).resize((W, 230)); d = ImageDraw.Draw(im); d.text((6, 4), "%s   %.2f s   0 a 6 kHz" % (nom, len(x) / sr), fill=(255, 255, 255)); [d.line([(0, 230 - f * 230 / 6000), (12, 230 - f * 230 / 6000)], fill=(255, 255, 255)) for f in (400, 1000, 2000, 4000)]
    o = Image.new("RGB", (W, 90), (12, 12, 16)); do = ImageDraw.Draw(o); [do.line([(i, 45 - 44 * x[t:t + pas].max()), (i, 45 - 44 * x[t:t + pas].min())], fill=(120, 220, 160)) for i, t in enumerate(T)]; s_ = [do.line([(k * sr / pas, 80), (k * sr / pas, 90)], fill=(255, 255, 0)) for k in range(int(len(x) / sr) + 1)]; BL += [im, o]
Y = sum(b.height for b in BL); F = Image.new("RGB", (W, Y)); y = 0
for b in BL: F.paste(b, (0, y)); y += b.height
F.save(S); print(S, F.size)
