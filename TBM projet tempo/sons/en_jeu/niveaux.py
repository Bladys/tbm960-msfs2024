# -*- coding: utf-8 -*-
"""Niveau par tranche d'une demi-seconde et raies principales d'un enregistrement. usage : niveaux.py fichier.wav [raies]"""
import wave,sys,numpy as np
w=wave.open(sys.argv[1]); n=w.getnframes(); sr=w.getframerate(); ch=w.getnchannels(); sw=w.getsampwidth()
b=w.readframes(n)
x=(np.frombuffer(b,dtype={2:np.int16,4:np.int32}[sw]).astype(float)/(2**(8*sw-1))).reshape(-1,ch)
print("%d Hz, %d voies, %.1f s"%(sr,ch,len(x)/sr))
p=sr//2
print(" ".join("%.0f"%(20*np.log10(max(1e-6,np.sqrt((x[i:i+p]**2).mean())))) for i in range(0,len(x)-p+1,p)))
if "raies" in sys.argv:
    m=x.mean(1); N=min(len(m),sr*4); f=np.abs(np.fft.rfft(m[-N:]*np.hanning(N)))
    fr=np.fft.rfftfreq(N,1/sr); g=20*np.log10(f/N*4+1e-9); ordre=[]
    for i in np.argsort(-g):
        if all(abs(fr[i]-fr[j])>15 for j in ordre): ordre.append(i)
        if len(ordre)>=10: break
    print("raies :"," ; ".join("%.0f Hz %.0f dB"%(fr[i],g[i]) for i in ordre))
