# -*- coding: utf-8 -*-
"""images_utiles.py : ce que chaque image de l'avion apporte vraiment, sur les modules accroches (TBM960_COPIE=final pour la refonte). Pour chaque jeu : part de la planche couverte par les pieces, pixels par mm ;
pour chaque image : doublon exact, image unie, et ce qui change si on la divise par deux, AU REGLAGE DU JOUEUR (le jeu divise deja par deux : on compare donc la moitie au quart). Ne modifie rien. Ecrit <travail>/images_utiles.json"""
import sys, json, os, io, re, hashlib, contextlib, collections
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]; os.chdir(ICI + "/..")
import numpy as np, lieux, gltf_ecrit
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; a0 = sys.argv; sys.argv = ["x"]; g = {"__name__": "m", "__file__": os.path.abspath("controle.py")}; exec(compile(open("controle.py", encoding="utf-8").read(), "controle.py", "exec"), g)
P = g["P"] + "/texture/"; U = {}; J = collections.defaultdict(set)
for al, m, x in g["attaches"]():
    f = g["gltfs"](x)[0]; d = gltf_ecrit.Doc(f); j = d.j; im = [os.path.basename(i["uri"]) for i in j.get("images", [])]; tx = [im[t.get("source", t.get("extensions", {}).get("MSFT_texture_dds", {}).get("source", 0))] for t in j.get("textures", [])]
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            q = j["materials"][p["material"]]; fs = {tx[int(i)] for i in re.findall(r'"index": (\d+)', json.dumps(q))}
            if not fs or "TEXCOORD_0" not in p["attributes"]: continue
            uv = np.asarray(d.D[p["attributes"]["TEXCOORD_0"]]); uv = uv.view(np.float16) if uv.dtype == np.uint16 else uv; uv = uv.astype(float).reshape(-1, 2); I = np.asarray(d.D[p["indices"]]).reshape(-1, 3).astype(int); X = np.asarray(d.D[p["attributes"]["POSITION"]], float) * 1000; t = uv[I]; t = t - np.floor(t.mean(1))[:, None]; k = re.sub(r"_(ALBD|COMP|NORM|EMIS)\.png$", "", sorted(fs)[0]); J[k] |= fs; U.setdefault(k, []).append((t, X[I]))
S = {}; H = {}
for k in sorted(U):
    im = Image.new("L", (1024, 1024)); dr = ImageDraw.Draw(im); den = []
    for t, x in U[k]:
        for q in t: dr.polygon([(a * 1024, b * 1024) for a, b in q], fill=1)
        a = .5 * abs(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); b = .5 * np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1); ok = (a > 0) & (b > 1e-3); den.append(np.c_[np.sqrt(a[ok] / b[ok]) * 4096, b[ok]])
    D = np.vstack(den); o = np.argsort(D[:, 0]); c = np.cumsum(D[o, 1]) / D[:, 1].sum(); M = np.asarray(im) > 0; r = S[k] = {"occupe": round(100 * M.mean(), 1), "px_mm_a_4096": [round(float(D[o, 0][min(len(o) - 1, np.searchsorted(c, v))]), 2) for v in (.1, .5, .9)], "images": {}}
    for f in sorted(J[k]):
        if not os.path.exists(P + f): continue
        a = Image.open(P + f); mo = g["poids"](P + f)[0]; a = a.convert("RGBA" if "A" in a.getbands() else "RGB"); w = a.size[0]; h = hashlib.md5(a.tobytes()).hexdigest(); e = r["images"][f] = {"taille": w, "Mo": round(mo, 1), "double_de": H.get(h)}; H.setdefault(h, f)
        if w < 1024: continue
        n = 1024; m = a.resize((w // 2, w // 2), Image.BOX); b = m.resize((w // 4, w // 4), Image.BOX).resize((w // 2, w // 2), Image.BILINEAR); z = np.abs(np.asarray(m).astype(np.int16) - np.asarray(b)); K = np.asarray(im.resize((w // 2, w // 2), Image.NEAREST)) > 0; v = np.asarray(m)[K]; z = z[K]
        e["etendue_par_canal"] = [int(x) for x in np.ptp(np.percentile(v, (1, 99), axis=0), axis=0)] if len(v) else []; e["ecart_moyen"] = round(float(z.max(1).mean()), 2) if len(z) else 0; e["pc_plus_de_12"] = round(100 * float((z.max(1) > 12).mean()), 2) if len(z) else 0
    print("%-24s occupe %5.1f %%  px/mm %s" % (k, r["occupe"], r["px_mm_a_4096"])); [print("      %-34s %4d %5.1f Mo  ecart %5.2f  >12 : %5.2f %%  etendue %s %s" % (f, e["taille"], e["Mo"], e.get("ecart_moyen", 0), e.get("pc_plus_de_12", 0), e.get("etendue_par_canal", ""), "DOUBLE DE " + e["double_de"] if e["double_de"] else "")) for f, e in r["images"].items()]; sys.stdout.flush()
json.dump(S, open(lieux.TRAVAIL + "/images_utiles.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("FINI")
