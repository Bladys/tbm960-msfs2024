p = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/matieres.py"; s = open(p, encoding="utf-8").read()
i = s.index("def noeuds(m, p, fin=True):"); j = s.index("def habille(")
neuf = '''def noeuds(m, p, fin=False):
    """Noeuds d'une finition. fin=False : images de travail, rapide. fin=True : aretes adoucies par le noeud Biseau (tres lent au processeur, un gros plan au plus). fin="cuisson" : grains lus dans l'attribut "loc" et masques d'usure."""
    coul, rug, met, vc, vr = p[:5]; gr = p[7]; coul = lin(coul); A = Arbre(m); cuit = fin == "cuisson"
    if cuit: a = A.N("ShaderNodeAttribute"); a.attribute_name = "loc"; A.tc = a.outputs["Vector"]
    ma = A.math; n1, n2 = A.bruit(28, 3, .5), A.bruit(170, 4); var = ma("ADD", ma("MULTIPLY", ma("SUBTRACT", n1, .5), .9), ma("MULTIPLY", ma("SUBTRACT", n2, .5), .7)); c = A.mix(1.0, coul, A.plage(var, -.5, .5, 1 - vc, 1 + vc), "MULTIPLY"); norm = None
    if gr:
        x, teinte = grain(A, *gr); b = A.N("ShaderNodeBump"); b.inputs["Strength"].default_value = 1.0; b.inputs["Distance"].default_value = gr[2] * .001; A.L(x, b.inputs["Height"]); norm = b.outputs["Normal"]
        if teinte is not None: c = A.mix(1.0, c, teinte, "MULTIPLY")
        if m.name == "planche": c = A.mix(A.plage(A.bruit(5200, 1), .74, .80, 0, .35), c, lin((120, 121, 124)))      # petites paillettes vues de pres
    r = ma("ADD", rug, ma("MULTIPLY", ma("ADD", ma("SUBTRACT", n2, .5), ma("MULTIPLY", ma("SUBTRACT", n1, .5), .8)), vr * 2)); r = ma("MINIMUM", ma("MAXIMUM", r, .05), .96); mt = float(met); mq = None
    if fin:
        bv = A.N("ShaderNodeBevel"); bv.samples = 2 if cuit else 6; bv.inputs["Radius"].default_value = .00018 if not gr or gr[0] != "moquette" else .0005
        if norm is not None: A.L(norm, bv.inputs["Normal"])
        norm = bv.outputs["Normal"]
    if cuit:                                             # R : aretes saillantes ; V et B : bruits qui decoupent l'usure et la salete
        dd = A.N("ShaderNodeAmbientOcclusion"); dd.samples = 1; dd.only_local = True; dd.inside = True; dd.inputs["Distance"].default_value = .0014; k = A.N("ShaderNodeCombineColor"); A.L(ma("SUBTRACT", 1.0, dd.outputs["AO"]), k.inputs[0]); A.L(n2, k.inputs[1]); A.L(n1, k.inputs[2]); mq = k.outputs[0]
    cb = A.N("ShaderNodeCombineColor"); cb.inputs[0].default_value = 1.0; A.L(r, cb.inputs[1]); A.met(cb.inputs[2], mt); sorties(A, c, cb.outputs[0], norm, r, mt, mq); return A


def sorties(A, c, orm, norm, r, mt, masques=None):
    pr = A.N("ShaderNodeBsdfPrincipled"); pr.name = "PBR"; A.met(pr.inputs["Base Color"], c); A.met(pr.inputs["Roughness"], r); A.met(pr.inputs["Metallic"], mt)
    if norm is not None: A.L(norm, pr.inputs["Normal"])
    s = A.N("ShaderNodeOutputMaterial"); s.name = "SORTIE"; A.L(pr.outputs[0], s.inputs[0]); em = A.N("ShaderNodeEmission"); em.name = "EMISSION"; im = A.N("ShaderNodeTexImage"); im.name = "CIBLE"; A.nt.nodes.active = im
    for nom, x in (("COULEUR", c), ("ORM", orm), ("MASQUES", masques)):
        if x is None: continue
        if not hasattr(x, "links"): v = A.N("ShaderNodeRGB"); v.outputs[0].default_value = tuple(x[:3]) + (1,); x = v.outputs[0]
        q = A.N("NodeReroute"); q.name = nom; A.L(x, q.inputs[0])


'''
s = s[:i] + neuf + s[j:]; s = s.replace('"""Donne ses noeuds a chaque finition presente dans le fichier. fin=True avant une cuisson ou une image finale. Rend les noms inconnus."""', '"""Donne ses noeuds a chaque finition presente dans le fichier (fin : voir noeuds). Rend les noms inconnus."""'); open(p, "w", encoding="utf-8", newline="\n").write(s); print("matieres.py reecrit")
