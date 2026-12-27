S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
A = open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/capot/avant/pieces_capot.py", encoding="utf-8", newline="").read()
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))
# le bord avant reprend son texte d'origine : ses UV sont maintenant calculees par atlas.peau_capot
def bloc(t, d, f): i = t.index(d); return t[i:t.index(f, i)]
t = open(S + "pieces_capot.py", encoding="utf-8", newline="").read()
rempl("pieces_capot.py", [(bloc(t, "def _nez_capot():", "def exterieur():"), bloc(A, "def _nez_capot():", "def exterieur():")),
('''    KW = dict(souder=1e-4); coque = objet(exterieur(), "COQUE", **KW)
    coque.data.attributes.new("prim", "INT", "FACE").data.foreach_set("value", [900001 + (f.center[0] < 0) for f in coque.data.polygons])      # couture dans l'axe : au bord avant, les UV des deux cotes ne se suivent pas, le nettoyage ne doit pas y fondre les faces ensemble
    creux = ''', '''    KW = dict(souder=1e-4); coque = objet(exterieur(), "COQUE", **KW); creux = '''),
])
rempl("atlas.py", [
('''    for o in objs:
        me = o.data
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; uv = coins(me)["uv"]; reste =''',
'''    # bord avant roule : profil (recul derriere le plan du bord, profondeur sous la peau), du retour interieur a la peau ; il se deplie en un ruban par cote, longueur le long du bord et longueur developpee du profil
    r_ = PC.R_BORD; PROFIL = np.array([(.20, .71), (.12, .69), (.05, .64), (0, .56)] + [(r_ * (1 - math.sin(t)), r_ * (1 - math.cos(t))) for t in np.radians(np.arange(90, -1, -7.5))] + [(3.0, 0)]); PAS = np.diff(PROFIL, axis=0); LP = np.r_[0, np.cumsum(np.linalg.norm(PAS, axis=1))]

    def ruban(n, P, lu):
        """UV d'une face du bord roule ; None si elle est ailleurs, ou si c'est un chant de joint."""
        Q = np.array([(x[0] - float(PC.s_bord(q[0], q[1])), x[3]) for q, x in zip(P, lu)]); t = np.cross(lu[0][5], (0, 0, 1.0))
        if Q[:, 0].max() > r_ + .7 or Q[:, 0].min() < -.05 or Q[:, 1].max() > .75 or abs(float(n @ norme(t))) > .5: return None
        out = []
        for q, x in zip(Q, lu):
            k = np.clip(((q - PROFIL[:-1]) * PAS).sum(1) / (PAS ** 2).sum(1), 0, 1); i = int(np.linalg.norm(PROFIL[:-1] + k[:, None] * PAS - q, axis=1).argmin()); out.append((8000 + 100 * (lu[0][2] > 0) + x[1], LP[i] + k[i] * (LP[i + 1] - LP[i])))
        return out
    for o in objs:
        me = o.data
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN; uv = coins(me)["uv"]; reste ='''),
('''c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]
                if max(x[3] for x in lu) < .22 and''', '''c = P.mean(0); lu = [R.lit(q, R.vers(q, c)) for q in P]; bord = ruban(n, P, lu) if c[2] > -5 else None
                if bord:
                    for li, w in zip(p.loop_indices, bord):
                        autre[li] = w
                elif max(x[3] for x in lu) < .22 and'''),
])
