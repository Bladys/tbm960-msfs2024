# -*- coding: utf-8 -*-
"""Mesure des feuilles de texture du niveau 0 (projet source, livree de base) : remplissage, recouvrement, densite, relief reel des normales, variation de la rugosite.
Usage : mesure_matieres.py MODULE [MODULE...]   (ajoute au fichier matieres.json)"""
import sys, os, json, time
ICI = os.path.dirname(os.path.abspath(__file__)); T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src")
import numpy as np
from gltf_np import Modele
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
P = T + "cockpit_d/integration/projet/"; G = 1024


def image(j, t):
    x = j["textures"][t]; s = x.get("source"); s = next(iter(x["extensions"].values()))["source"] if s is None else s; return os.path.basename(j["images"][s]["uri"].replace("\\", "/"))


def uvs(d, p, n):
    j = d.j; a = j["accessors"][p["attributes"]["TEXCOORD_0"]]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); ct = {5126: np.float32, 5123: np.uint16, 5131: np.float16}[a["componentType"]]; q = np.frombuffer(d.b, ct, a["count"] * 2, o).reshape(-1, 2); return q.astype(float)


def mesure(mod):
    d = Modele(P + "model/TBM960_%s_LOD0.gltf" % mod); j = d.j; M = {}
    for n, (i, k), ma, X, I in d.morceaux():
        p = j["meshes"][d.N[i]["mesh"]]["primitives"][k]; b = ma.get("pbrMetallicRoughness", {})
        if "TEXCOORD_0" not in p["attributes"] or "baseColorTexture" not in b: continue
        U = uvs(d, p, len(X))[I]; V = X[I]; m = M.setdefault(ma["name"], dict(U=[], V=[], alb=image(j, b["baseColorTexture"]["index"]), comp=image(j, b["metallicRoughnessTexture"]["index"]) if "metallicRoughnessTexture" in b else None, norm=image(j, ma["normalTexture"]["index"]) if "normalTexture" in ma else None)); m["U"].append(U); m["V"].append(V)
    R = {}
    for nom, m in M.items():
        U, V = np.concatenate(m["U"]), np.concatenate(m["V"]); aire = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        im = Image.new("1", (G, G)); dr = ImageDraw.Draw(im); Q = (U - np.floor(U.min(1, keepdims=True))) * G
        for q in Q.reshape(-1, 6).tolist(): dr.polygon(q, fill=1, outline=1)
        C = np.asarray(im); f = P + "texture/"; r = dict(module=mod, triangles=len(U), aire=float(aire.sum()), couverture=float(C.mean()), somme_uv=float(au.sum()), feuille=m["alb"])
        w, h = Image.open(f + m["alb"]).size; r["taille"] = w; ok = (aire > 1e-10) & (au > 1e-14); de = np.sqrt(au[ok] / aire[ok]) * np.sqrt(w * h) / 1000; o = np.argsort(de); c = np.cumsum(aire[ok][o]); c /= c[-1]; r["densite"] = [float(de[o][np.searchsorted(c, q)]) for q in (.1, .5, .9)]
        def lit(n, mode="RGB"):
            if not n or not os.path.exists(f + n): return None
            return np.asarray(Image.open(f + n).convert(mode).resize((G, G), Image.NEAREST))[C]
        a = lit(m["alb"]); r["albedo_moy"] = a.mean(0).round(0).tolist() if a is not None else None; r["albedo_ecart"] = float(a.mean(1).std()) if a is not None else None
        c = lit(m["comp"]); 
        if c is not None: r["occl"] = np.percentile(c[:, 0], (5, 50, 95)).tolist(); r["rug"] = np.percentile(c[:, 1], (5, 50, 95)).tolist(); r["metal"] = float((c[:, 2] > 127).mean())
        n = lit(m["norm"])
        if n is not None: x = np.hypot(n[:, 0].astype(float) - 127.5, n[:, 1].astype(float) - 127.5) / 127.5; r["relief"] = float((x > .05).mean()); r["relief_fort"] = float((x > .2).mean()); r["norm_taille"] = Image.open(f + m["norm"]).size[0]
        R[nom] = r
    return R


if __name__ == "__main__":
    fj = ICI + "/matieres.json"; D = json.load(open(fj, encoding="utf-8")) if os.path.exists(fj) else {}
    for mod in sys.argv[1:]:
        t0 = time.time(); D[mod] = mesure(mod)
        for n, r in D[mod].items(): print("%-13s %-26s %7d t %6.2f m2 | feuille %4d remplie %3.0f %% (somme %3.0f %%) | px/mm %.2f %.2f %.2f | relief %4.1f %% fort %4.1f %% | rugosite %s metal %.0f %% | occl %s | couleur %s ecart %.0f" % (mod, n, r["triangles"], r["aire"], r["taille"], 100 * r["couverture"], 100 * r["somme_uv"], *r["densite"], 100 * r.get("relief", 0), 100 * r.get("relief_fort", 0), r.get("rug"), 100 * r.get("metal", 0), r.get("occl"), r["albedo_moy"], r["albedo_ecart"]))
        print("   ", mod, round(time.time() - t0, 1), "s")
    json.dump(D, open(fj, "w", encoding="utf-8"), ensure_ascii=False)
