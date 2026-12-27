import sys; f=sys.argv[1]; s=open(f,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('def _essai(M, G, m):\n    """pose les ilots un a un, au plus bas puis au plus a gauche ; None si l\'un ne rentre pas."""','def _essai(M, G, m, cl=None, loin=3):\n    """pose les ilots un a un, au plus bas puis au plus a gauche ; None si l\'un ne rentre pas. cl : matiere de chaque ilot ; m cases entre deux ilots de meme matiere, loin * m entre deux matieres (sinon les images reduites melent le noir d\'un joint au bord d\'une peinture)."""')
r('O = [plein if y < b or y >= G - b else bord for y in range(G)]; P = []; bas = {}; memo = [{} for _ in range(G)]','CL = sorted(set(cl.values())) if cl else [0]; OO = {k: [plein if y < b or y >= G - b else bord for y in range(G)] for k in CL}; P = []; bas = {}; MM = {k: [{} for _ in range(G)] for k in CL}; e = (loin - 1) * m if len(CL) > 1 else 0')
r('    def barre(y, n):','    def barre(O, memo, y, n):')
r('    for i, R in M:\n        best = None\n','    for i, R in M:\n        best = None; ki = cl[i] if cl else 0; O, memo = OO[ki], MM[ki]\n')
r('c = (w, h, len(S)); libre0','c = (ki, w, h, len(S)); libre0')
r('barre(y + d, n)','barre(O, memo, y + d, n)')
r('''            if 0 <= t < G: O[t] |= ((v << x) >> m) & plein; memo[t] = {}
''','''            if 0 <= t < G: O[t] |= ((v << x) >> m) & plein; memo[t] = {}
        if e:
            F = []
            for v in E:                                                          # couronne plus large pour les autres matieres
                z = v; n = 1; f = 2 * e + 1
                while n < f: q = min(n, f - n); z |= z << q; n += q
                F.append(z)
            for d in range(len(E) + 2 * e):
                t = y + d - m - e
                if not 0 <= t < G: continue
                z = 0
                for j in range(max(0, d - 2 * e), min(len(E), d + 1)): z |= F[j]
                z = ((z << x) >> (m + e)) & plein
                for k in CL:
                    if k != ki and z & ~OO[k][t]: OO[k][t] |= z; MM[k][t] = {}
''')
r('def range_image(I, marge, G=2048, tours=7, dit=True):','def range_image(I, marge, G=2048, tours=7, dit=True, cl=None):')
r('for i in o], G, m)','for i in o], G, m, cl)')
r('marge : distance entre deux ilots, en part du cote.','marge : distance entre deux ilots de meme matiere (cl), en part du cote ; le triple entre deux matieres.')
open(f,"w",encoding="utf-8").write(s)
