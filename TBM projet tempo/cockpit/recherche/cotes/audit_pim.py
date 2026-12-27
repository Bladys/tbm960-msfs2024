# -*- coding: utf-8 -*-
"""Audit : les chiffres officiels cites sont-ils bien dans le manuel du 960 ?"""
import pymupdf, re
d = pymupdf.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/pim960/pim960.pdf"); T = [p.get_text() for p in d]
def vu(p, *mots): t = re.sub(r"\s+", " ", T[p - 1]); print("pdf", p, {m: m in t for m in mots})
vu(16, "1.21 m", "4.05 m", "1.22 m", "1.08 m"); vu(17, "1.19 m", "0.70 m", "0.97 m"); vu(598, "34.06", "46.25", "289.53", "278.62"); vu(582, "3.250", "4.534", "5.710", "6.785", "7.695", "4.820", "3,470", "3,454", "3,225", "2,836")
for m in ("compass", "loudspeaker", "speaker", "USB", "LEMO", "MC10", "Smartmike", "extinguisher"): L = [i + 1 for i, t in enumerate(T) if re.search(m, t, re.I)]; print(m, len(L), L[:12])
t = " ".join(re.sub(r"\s+", " ", T[i]) for i in range(674, 683)); print("sieges, valeurs chiffrees :", re.findall(r"[\d.,]+ ?(?:mm|cm|in\b|°)", t)[:20])
