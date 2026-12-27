# -*- coding: utf-8 -*-
"""Mesure des textures : en-tete KTX2 du paquet installe (lecture seule) et taille des PNG du paquet source.
Ecrit textures.json et textures.txt dans ce dossier."""
import os, struct, json, collections
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit"
INS = "C:/Users/Rays/AppData/Local/Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalCache/Packages/Community2024/rays-aircraft-tbm960-cockpit/SimObjects/Airplanes/Rays_TBM960_Cockpit"
VK = {131: ("BC1 RGB", 4), 132: ("BC1 RGB sRVB", 4), 133: ("BC1 RGBA", 4), 134: ("BC1 RGBA sRVB", 4), 135: ("BC2", 8), 136: ("BC2 sRVB", 8), 137: ("BC3", 8), 138: ("BC3 sRVB", 8), 139: ("BC4", 4), 140: ("BC4 s", 4),
      141: ("BC5", 8), 142: ("BC5 s", 8), 143: ("BC6H", 8), 144: ("BC6H s", 8), 145: ("BC7", 8), 146: ("BC7 sRVB", 8), 37: ("RGBA8", 32), 43: ("RGBA8 sRVB", 32), 9: ("R8", 8), 16: ("RG8", 16)}


def ktx2(f):
    b = open(f, "rb").read(80 + 24 * 16)
    if b[1:7] != b"KTX 20": return None
    vk, ts, w, h, d, lay, fac, lev, sup = struct.unpack("<9I", b[12:48])
    return dict(vk=vk, nom=VK.get(vk, ("vk%d" % vk, 0))[0], bpp=VK.get(vk, ("", 0))[1], w=w, h=h, niveaux=lev, sup=sup, octets=os.path.getsize(f))


def png(f):
    b = open(f, "rb").read(33)
    if b[1:4] != b"PNG": return None
    w, h, bits, ct = struct.unpack(">IIBB", b[16:26]); return dict(w=w, h=h, bits=bits, canaux={0: 1, 2: 3, 3: 3, 4: 2, 6: 4}[ct], octets=os.path.getsize(f))


def parcourt(racine, ext, lit):
    R = {}
    for d, _, fs in os.walk(racine):
        for n in fs:
            if n.lower().endswith(ext):
                r = lit(os.path.join(d, n))
                if r: R[os.path.relpath(os.path.join(d, n), racine).replace("\\", "/")] = r
    return R


if __name__ == "__main__":
    K = parcourt(INS, ".ktx2", ktx2); S = parcourt(SRC, ".png", png)
    json.dump(dict(installe=K, source=S), open(os.path.join(ICI, "textures.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    L = []; M = collections.OrderedDict()
    for f, r in sorted(K.items()):
        mod = f.split("/")[2] if f.startswith("attachments") else ("LIVREE " + f.split("/")[2] if f.startswith("liveries") else f.split("/")[0])
        M.setdefault(mod, []).append((os.path.basename(f), r))
    T = 0
    for mod, l in M.items():
        t = sum(r["octets"] for _, r in l); T += t
        L.append("== %s : %d textures, %.1f Mo" % (mod, len(l), t / 1e6))
        for n, r in l: L.append("   %-44s %5d x %-5d %-14s %2d bits/px %2d niveaux %7.2f Mo" % (n[:-5], r["w"], r["h"], r["nom"], r["bpp"], r["niveaux"], r["octets"] / 1e6))
    L.append("TOTAL %d textures %.1f Mo" % (len(K), T / 1e6))
    open(os.path.join(ICI, "textures.txt"), "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
