import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("construire_train.py", [
('import sys, os, math, json, time, importlib, subprocess\n', 'import sys, os, re, math, json, time, hashlib, importlib, subprocess\n'),
('quittent les pieces avant le rangement des planches.', 'quittent les pieces avant le rangement des planches.', ) if False else ('blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend] [cachees=1]\n',
 'blender --background --python construire_train.py -- <dossier de travail> [brut] [modules=corps,phare,...] [nom=train0.blend] [cachees=1] [reprise=0]\nreprise : un module dont aucune source n\'a change est repris de <dossier de travail>/modules/ au lieu d\'etre refait (les fontes prennent huit minutes) ; reprise=0 refait tout.\n'),
('for m in MODULES:\n    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_train_%s.py" % m)):\n        print("module absent :", m); continue\n    t = time.time(); mod = importlib.import_module("pieces_train_" + m); L = mod.pieces(); n = 0\n    for d in L:\n        o = enregistre(d, m); o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)\n',
'''def empreinte(m):
    """Resume du module et de tout ce qu'il importe dans ce dossier ; finitions.py n'y entre pas : il ne change pas les formes."""
    D = os.path.dirname(os.path.abspath(__file__)); lus, pile = {}, ["pieces_train_" + m]
    while pile:
        n = pile.pop(); f = os.path.join(D, n + ".py")
        if n in lus or n == "finitions" or not os.path.exists(f): continue
        lus[n] = open(f, "rb").read(); pile += re.findall(r"^\\s*(?:from|import)\\s+(\\w+)", lus[n].decode("utf-8"), re.M)
    h = hashlib.md5()
    for n in sorted(lus): h.update(n.encode() + lus[n])
    return h.hexdigest()


def reprend(m):
    """Pieces d'un module inchange, telles qu'elles etaient a la sortie de pieces() ; None s'il faut le refaire."""
    f = os.path.join(SORTIE, "modules", m)
    if OPT.get("reprise", "1") == "0" or not os.path.exists(f + ".txt") or open(f + ".txt").read() != empreinte(m): return None
    with bpy.data.libraries.load(f + ".blend", link=False) as (a, b): b.objects = list(a.objects)
    L = sorted(b.objects, key=lambda o: o["rang"])
    for o in L:
        collection("TRAIN").objects.link(o); del o["rang"]; PIECES.append(o)
        for i, x in enumerate(o.data.materials):                      # une matiere deja presente dans le fichier est renommee .001 a la lecture
            n = x.name.split(".")[0]; y = bpy.data.materials.get(n)
            if y is None: x.name = n
            elif y != x: o.data.materials[i] = y
    return L


def garde(m, L):
    d = os.path.join(SORTIE, "modules"); os.makedirs(d, exist_ok=True); f = os.path.join(d, m)
    for i, o in enumerate(L): o["rang"] = i
    bpy.data.libraries.write(f + ".blend", set(L), compress=True); open(f + ".txt", "w").write(empreinte(m))
    for o in L: del o["rang"]


for m in MODULES:
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_train_%s.py" % m)):
        print("module absent :", m); continue
    t = time.time(); mod = importlib.import_module("pieces_train_" + m); L = reprend(m); n = 0; repris = L is not None
    if not repris: L = [enregistre(d, m) for d in mod.pieces()]; garde(m, L)
    for o in L: o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
'''),
('print("module %-10s %3d objets %7d triangles  %.1f s" % (m, len(L), n, time.time() - t), flush=True)', 'print("module %-10s %3d objets %7d triangles  %.1f s%s" % (m, len(L), n, time.time() - t, " (repris)" if repris else ""), flush=True)'),
])
