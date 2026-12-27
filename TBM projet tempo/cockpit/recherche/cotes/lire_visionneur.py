# -*- coding: utf-8 -*-
"""Lit la geometrie par piece du visionneur (repere H, pouces) et garde l'interieur et l'avant du fuselage dans interieur.npz"""
import base64, zlib, json, re, numpy as np
s = open("H:/TBM 980/TBM 960/VISIONNEUR_TBM960.html", encoding="utf-8", errors="replace").read()
i = s.find('id="geo">') + len('id="geo">'); j = s.find("</script>", i)
d = np.frombuffer(zlib.decompress(base64.b64decode(s[i:j].strip())), np.uint8)
k = s.find("const META = "); M, _ = json.JSONDecoder().raw_decode(s[k + 13:]); P = M["pieces"]; n, m = M["sommets"], M["indices"]
print(len(d), 16 * n + 2 * m)
out = {}; inv = []
def voulu(p):
    lo = p["lo"]; hi = [lo[q] + p["t"][q] for q in range(3)]
    return p["os"].startswith(("F_",)) and hi[2] > -262 and lo[2] < -73.0
for p in P:
    if p.get("mi") is not None or not voulu(p): continue
    a, c = p["v"]; V = np.zeros((c, 3))
    for q in range(3):
        o = 2 * n * q; z = d[o + a:o + a + c].astype(np.int64) | (d[o + n + a:o + n + a + c].astype(np.int64) << 8); w = np.cumsum((z >> 1) ^ -(z & 1)) & 65535; V[:, q] = p["lo"][q] + p["t"][q] * w / 65535
    b, e = p["i"]; c_ = d[16 * n + b:16 * n + b + e].astype(np.int64) | (d[16 * n + m + b:16 * n + m + b + e].astype(np.int64) << 8); I = np.zeros(e, np.int64); h = 0
    for q in range(e):
        I[q] = h - c_[q]
        if c_[q] == 0: h += 1
    out[p["n"] + "|v"] = V.astype(np.float32); out[p["n"] + "|i"] = I.reshape(-1, 3).astype(np.int32); lo = V.min(0); hi = V.max(0); inv.append(dict(nom=p["n"], groupe=p["g"], os=p["os"], libelle=p["l"], source=p.get("so") or p.get("r"), lo=lo.round(2).tolist(), hi=hi.round(2).tolist(), triangles=p["tri"]))
np.savez_compressed("interieur.npz", **out); json.dump(inv, open("inventaire_pieces.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(len(inv))
