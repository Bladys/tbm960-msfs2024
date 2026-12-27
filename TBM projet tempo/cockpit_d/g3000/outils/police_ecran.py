# -*- coding: utf-8 -*-
"""police_ecran.py : fabrique les deux polices de nos pages a partir de DejaVu Sans Condensed (licence libre,
modification permise si la police change de nom : texte de licence recopie dans la table des noms et dans LICENCE_POLICE.txt).

  TBM960Ecran.ttf      graisse mesuree sur la capture du vrai ecran (30 % du chemin entre maigre et gras)
  TBM960EcranFin.ttf   trait maigre, pour les messages CAS

On ne garde que les signes utiles ; le zero barre des petites echelles est pose sur U+E000.
Aucune bibliotheque de polices : lecture et ecriture directes des tables TrueType."""
import struct, math, os, sys
SRC = "C:/Windows/Fonts/DejaVuSansCondensed.ttf"
OUT = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/greffons/pret/Fonts/"
u16 = lambda b, o: struct.unpack_from(">H", b, o)[0]
i16 = lambda b, o: struct.unpack_from(">h", b, o)[0]
u32 = lambda b, o: struct.unpack_from(">I", b, o)[0]


def lire(p):
    b = open(p, "rb").read(); n = u16(b, 4); T = {}
    for i in range(n):
        tag, _, off, lon = struct.unpack_from(">4sIII", b, 12 + 16 * i); T[tag.decode()] = b[off:off + lon]
    return T


def cmap(T):
    c = T["cmap"]; meilleur = None
    for i in range(u16(c, 2)):
        pl, en, of = struct.unpack_from(">HHI", c, 4 + 8 * i)
        if (pl, en) in ((3, 1), (0, 3)) and u16(c, of) == 4: meilleur = of
    o = meilleur; seg = u16(c, o + 6) // 2; M = {}
    fin, deb, dl, ro = o + 14, o + 16 + 2 * seg, o + 16 + 4 * seg, o + 16 + 6 * seg
    for s in range(seg):
        a, z, d, r = u16(c, deb + 2 * s), u16(c, fin + 2 * s), u16(c, dl + 2 * s), u16(c, ro + 2 * s)
        for ch in range(a, z + 1):
            if ch == 0xFFFF: continue
            g = (ch + d) & 0xFFFF if r == 0 else u16(c, ro + 2 * s + r + 2 * (ch - a))
            if r and g: g = (g + d) & 0xFFFF
            if g: M[ch] = g
    return M


class Police:
    def __init__(s, p):
        s.T = lire(p); s.map = cmap(s.T); T = s.T
        s.em = u16(T["head"], 18); s.long = i16(T["head"], 50); s.ng = u16(T["maxp"], 4)
        s.loca = [u32(T["loca"], 4 * i) if s.long else 2 * u16(T["loca"], 2 * i) for i in range(s.ng + 1)]
        s.nh = u16(T["hhea"], 34)

    def adv(s, g):
        h = s.T["hmtx"]
        return (u16(h, 4 * g), i16(h, 4 * g + 2)) if g < s.nh else (u16(h, 4 * (s.nh - 1)), i16(h, 4 * s.nh + 2 * (g - s.nh)))

    def glyphe(s, g):
        """liste de contours [(x, y, sur_la_courbe), ...], composes developpes"""
        b = s.T["glyf"][s.loca[g]:s.loca[g + 1]]
        if not b: return []
        nc = i16(b, 0); o = 10
        if nc < 0:
            R = []
            while True:
                f, gi = u16(b, o), u16(b, o + 2); o += 4
                if f & 1: dx, dy = i16(b, o), i16(b, o + 2); o += 4
                else: dx, dy = struct.unpack_from(">bb", b, o); o += 2
                a = d = 1.0; bb = cc = 0.0
                if f & 8: a = d = i16(b, o) / 16384; o += 2
                elif f & 0x40: a, d = i16(b, o) / 16384, i16(b, o + 2) / 16384; o += 4
                elif f & 0x80: a, bb, cc, d = (i16(b, o + 2 * k) / 16384 for k in range(4)); o += 8
                assert f & 2, "composant par points"
                for c in s.glyphe(gi): R.append([(x * a + y * cc + dx, x * bb + y * d + dy, q) for x, y, q in c])
                if not f & 0x20: break
            return R
        fins = [u16(b, o + 2 * i) for i in range(nc)]; o += 2 * nc; o += 2 + u16(b, o); n = fins[-1] + 1 if nc else 0
        F = []
        while len(F) < n:
            f = b[o]; o += 1; F.append(f)
            if f & 8: F += [f] * b[o]; o += 1
        def coord(o, court, meme):
            V = []; v = 0
            for f in F:
                if f & court: d = b[o]; o += 1; v += d if f & meme else -d
                elif not f & meme: v += i16(b, o); o += 2
                V.append(v)
            return V, o
        X, o = coord(o, 2, 16); Y, o = coord(o, 4, 32); R = []; a = 0
        for z in fins: R.append([(X[i], Y[i], F[i] & 1) for i in range(a, z + 1)]); a = z + 1
        return R


def epaissir(C, wx, wy):
    """ecarte chaque point de wx / wy vers l'exterieur de l'encre (en TrueType l'encre est a droite du sens de parcours)"""
    R = []
    for c in C:
        P = [p for i, p in enumerate(c) if (p[0], p[1]) != (c[i - 1][0], c[i - 1][1])]; n = len(P)
        if n < 3: R.append(c); continue
        N = []
        for i in range(n):
            (x0, y0, _), (x1, y1, q), (x2, y2, _) = P[i - 1], P[i], P[(i + 1) % n]
            ax, ay, bx, by = x1 - x0, y1 - y0, x2 - x1, y2 - y1; la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            ax, ay, bx, by = ax / la, ay / la, bx / lb, by / lb
            nx, ny, d = -ay - by, ax + bx, 1 + ax * bx + ay * by
            if d < 0.25: d = 0.25
            sx, sy = nx / d, ny / d; m = min(la, lb)
            l = math.hypot(sx * wx, sy * wy); k = min(1.0, m * 0.9 / l) if l > m * 0.9 and l > 0 else 1.0
            N.append((x1 + sx * wx * k, y1 + sy * wy * k, q))
        R.append(N)
    return R


def coder(C):
    if not C: return b""
    pts = [(int(round(x)), int(round(y)), q) for c in C for x, y, q in c]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    b = struct.pack(">hhhhh", len(C), min(xs), min(ys), max(xs), max(ys)); n = -1
    for c in C: n += len(c); b += struct.pack(">H", n)
    b += struct.pack(">H", 0); F, X, Y = [], b"", b""; px = py = 0
    for x, y, q in pts:
        f = 1 if q else 0; d = x - px; px = x
        if d == 0: f |= 16
        elif -256 < d < 256: f |= 2 | (16 if d > 0 else 0); X += bytes([abs(d)])
        else: X += struct.pack(">h", d)
        d = y - py; py = y
        if d == 0: f |= 32
        elif -256 < d < 256: f |= 4 | (32 if d > 0 else 0); Y += bytes([abs(d)])
        else: Y += struct.pack(">h", d)
        F.append(f)
    b += bytes(F) + X + Y
    return b + b"\0" * (-len(b) % 4)


def noms(T):
    b = T["name"]; n, so = u16(b, 2), u16(b, 4); R = {}
    for i in range(n):
        pl, en, la, ni, lo, of = struct.unpack_from(">HHHHHH", b, 6 + 12 * i)
        if pl == 3 and la == 0x409: R[ni] = b[so + of:so + of + lo].decode("utf-16-be")
    return R


def table_noms(D):
    E = sorted(D.items()); h = struct.pack(">HHH", 0, len(E), 6 + 12 * len(E)); r, s = b"", b""
    for k, v in E:
        v = v.encode("utf-16-be"); r += struct.pack(">HHHHHH", 3, 1, 0x409, k, len(v), len(s)); s += v
    return h + r + s


def table_cmap(M):
    K = sorted(M); S = []
    for c in K:
        if S and c == S[-1][1] + 1 and M[c] - c == S[-1][2]: S[-1][1] = c
        else: S.append([c, c, M[c] - c])
    S.append([0xFFFF, 0xFFFF, 1]); n = len(S); e = int(math.log2(n)); r = 2 * 2 ** e
    b = struct.pack(">HHHH", 2 * n, r, e, 2 * n - r) + b"".join(struct.pack(">H", s[1]) for s in S) + b"\0\0"
    b += b"".join(struct.pack(">H", s[0]) for s in S) + b"".join(struct.pack(">H", s[2] & 0xFFFF) for s in S) + b"\0\0" * n
    b = struct.pack(">HHH", 4, 6 + len(b), 0) + b
    return struct.pack(">HH", 0, 2) + struct.pack(">HHI", 0, 3, 20) + struct.pack(">HHI", 3, 1, 20) + b


def somme(b):
    b += b"\0" * (-len(b) % 4); return sum(struct.unpack(">%dI" % (len(b) // 4), b)) & 0xFFFFFFFF


def ecrire(chemin, T):
    ordre = sorted(T); n = len(ordre); e = int(math.log2(n)); r = 16 * 2 ** e
    h = struct.pack(">IHHHH", 0x00010000, n, r, e, 16 * n - r); o = 12 + 16 * n; d, c = b"", b""
    T = dict(T); T["head"] = T["head"][:8] + b"\0\0\0\0" + T["head"][12:]
    for t in ordre:
        b = T[t]; d += struct.pack(">4sIII", t.encode(), somme(b), o + len(c), len(b)); c += b + b"\0" * (-len(b) % 4)
    f = h + d + c; adj = (0xB1B0AFBA - somme(f)) & 0xFFFFFFFF; i = ordre.index("head"); of = u32(d, 16 * i + 8)
    f = f[:of + 8] + struct.pack(">I", adj) + f[of + 12:]
    open(chemin + ".neuf", "wb").write(f); os.replace(chemin + ".neuf", chemin); return len(f)


def fabriquer(P, nom, fichier, wx, wy):
    garder = set(range(0x20, 0x7F)) | set(range(0xA0, 0x180)) | {0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2212, 0x2103,
              0x2190, 0x2191, 0x2192, 0x2193, 0x21E6, 0x21E8, 0x2264, 0x2265, 0x2248, 0x25B2, 0x25B6, 0x25BC, 0x25C0, 0x25CF, 0x25CB, 0x2713, 0x2715}
    K = sorted(c for c in garder if c in P.map); cap = 1493.0; ky = cap / (cap + 2 * wy)
    G, A, M = [b""], [P.adv(0)], {}
    def ajoute(C, adv):
        if wx or wy:
            C = epaissir(C, wx, wy); C = [[(x, (y + wy) * ky if y > 0 else y * 1.0 if y < -60 else (y + wy) * ky, q) for x, y, q in c] for c in C]
        g = coder(C); G.append(g); A.append((adv, i16(g, 2) if g else 0)); return len(G) - 1
    C0 = P.glyphe(0); g = coder(C0); G[0] = g; A[0] = (P.adv(0)[0], i16(g, 2) if g else 0)
    for c in K: M[c] = ajoute(P.glyphe(P.map[c]), P.adv(P.map[c])[0])
    # zero barre : le zero, plus une barre dans le creux, du bas a gauche au haut a droite
    z = P.glyphe(P.map[0x30]); creux = min(z, key=lambda c: max(p[0] for p in c) - min(p[0] for p in c))
    x0, x1 = min(p[0] for p in creux), max(p[0] for p in creux); y0, y1 = min(p[1] for p in creux), max(p[1] for p in creux)
    e = 62; ax, ay, bx, by = x0 + 10, y0 + (y1 - y0) * 0.20, x1 - 10, y0 + (y1 - y0) * 0.80; l = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / l * e, (bx - ax) / l * e
    barre = [(ax + nx, ay + ny, 1), (bx + nx, by + ny, 1), (bx - nx, by - ny, 1), (ax - nx, ay - ny, 1)]
    M[0xE000] = ajoute(z + [barre], P.adv(P.map[0x30])[0])
    T = P.T; glyf, loca = b"", []
    for g in G: loca.append(len(glyf)); glyf += g
    loca.append(len(glyf)); boites = [struct.unpack_from(">hhhh", g, 2) for g in G if g]
    bx0, by0, bx1, by1 = min(b[0] for b in boites), min(b[1] for b in boites), max(b[2] for b in boites), max(b[3] for b in boites)
    head = bytearray(T["head"]); struct.pack_into(">hhhh", head, 36, bx0, by0, bx1, by1); struct.pack_into(">h", head, 50, 1); struct.pack_into(">H", head, 16, u16(T["head"], 16) & ~0x001C)
    hhea = bytearray(T["hhea"]); struct.pack_into(">H", hhea, 34, len(G)); struct.pack_into(">H", hhea, 10, max(a[0] for a in A))
    pts = max(sum(1 for _ in ()) or 0, 1); maxp = bytearray(T["maxp"]); struct.pack_into(">H", maxp, 4, len(G))
    struct.pack_into(">HHHHHHHHHHHHH", maxp, 6, 700, 40, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0)
    os2 = bytearray(T["OS/2"]); struct.pack_into(">H", os2, 4, 500 if wx else 400); struct.pack_into(">HH", os2, 64, min(K), 0xE000)
    N = noms(T); lic = N.get(13, "") ; copy = N.get(0, "")
    D = {0: copy + " Modified and renamed for the TBM 960 project (Raystudio).", 1: nom, 2: "Regular", 3: nom + " 1.0", 4: nom, 5: "Version 1.0", 6: nom.replace(" ", ""), 13: lic}
    if 14 in N: D[14] = N[14]
    S = {"head": bytes(head), "hhea": bytes(hhea), "maxp": bytes(maxp), "OS/2": bytes(os2), "hmtx": b"".join(struct.pack(">Hh", *a) for a in A), "cmap": table_cmap(M),
         "glyf": glyf, "loca": b"".join(struct.pack(">I", v) for v in loca), "name": table_noms(D), "post": struct.pack(">IIhhIIIII", 0x00030000, 0, -213, 143, 0, 0, 0, 0, 0)}
    t = ecrire(OUT + fichier, S); print(fichier, len(G), "signes,", t // 1024, "Ko"); return copy, lic


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); P = Police(SRC)
    # graisse : 0,30 du chemin vers le gras (fut 181 -> 346 et traverse 170 -> 299 unites sur 2048, soit +50 et +39 au total)
    fabriquer(P, "TBM960 Ecran", "TBM960Ecran.ttf", 25, 19)
    c, l = fabriquer(P, "TBM960 Ecran Fin", "TBM960EcranFin.ttf", 0, 0)
    open(OUT + "LICENCE_POLICE.txt", "w", encoding="utf-8").write("TBM960 Ecran et TBM960 Ecran Fin sont tir\u00e9es de DejaVu Sans Condensed, modifi\u00e9es et renomm\u00e9es comme sa licence le demande.\n\n" + c + "\n\n" + l + "\n")
