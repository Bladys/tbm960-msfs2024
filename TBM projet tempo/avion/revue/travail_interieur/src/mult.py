# plusieurs vues en un seul lancement : la liste src/liste.json est relue apres chaque vue ; une vue deja prise (fichier .pris) est sautee ; arret apres 390 s ou quand la liste est vide
import sys, os, json, math, time
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
T_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_interieur"
DEBUT = time.time()
src = open(R, encoding="utf8").read().split("\nOUVERT = dict(")[0]
exec(compile(src, R, "exec"))
os.makedirs(T_ + "/pris", exist_ok=True)
inv = T_ + "/inventaire.tsv"
if not os.path.exists(inv):
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        try:
            mw = o.matrix_world; P = [VB.transposed() @ (mw @ Vector(c)) / IN for c in o.bound_box]
            lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
            out.append("%s\t%s\t%d\t%s\t%s\tcache=%s parent=%s" % (o.name, ",".join((g.material.name if g.material else "-") for g in o.material_slots), len(o.data.polygons), " ".join("%.1f" % v for v in lo), " ".join("%.1f" % v for v in hi), o.hide_render, o.parent.name if o.parent else "-"))
        except Exception as ex: out.append("%s ERR %s" % (o.name, ex))
    open(inv, "w", encoding="utf8").write("\n".join(out)); print("INVENTAIRE", len(out), flush=True)
LAMPE = bpy.data.objects.new("LAMPE_REVUE", bpy.data.lights.new("LAMPE_REVUE", "POINT")); LAMPE.data.shadow_soft_size = .06; SC.collection.objects.link(LAMPE)
W0 = LARGEUR
while time.time() - DEBUT < 380:
    L = json.load(open(T_ + "/src/liste.json", encoding="utf8")); v = None
    for q in L:
        try: os.mkdir(T_ + "/pris/" + q["nom"]); v = q; break
        except FileExistsError: continue
    if v is None: print("LISTE FINIE", flush=True); break
    v = dict(v); nom = v.pop("nom"); et = v.pop("etat", {}); lampe = v.pop("lampe", 0); pq = v.pop("quoi", None); expo = v.pop("expo", 0); LARGEUR = v.pop("largeur", W0); cache = v.pop("cache", [])
    if "oeil" in v:      # position de l'oeil et direction du regard
        oe = v.pop("oeil"); re_ = v.pop("regard"); fo = v.get("focale", 18); v["large"] = 1.0; n = math.sqrt(sum(q * q for q in re_)); d = [-q / n for q in re_]; v["d"] = d; v["centre"] = [oe[i] - d[i] * fo / 36 for i in range(3)]; v["focale"] = fo
    else: v["d"] = v.pop("dir")
    fo = v.get("focale", 70); d = Vector(v["d"]).normalized(); pos = Vector(v["centre"]) + d * v["large"] * fo / 36
    LAMPE.location = VB @ (pos + Vector((0, 1.0, 0))) * IN; LAMPE.data.energy = lampe; LAMPE.hide_render = lampe <= 0
    SC.view_settings.exposure = expo; cc = []
    for n_ in cache:
        for o in bpy.data.objects:
            if o.name.startswith(n_) and not o.hide_render: o.hide_render = True; cc.append(o)
    try:
        if pq:
            Q["quoi"] = pq; print("VUE", nom, flush=True); vue(nom, v.pop("centre"), v.pop("d"), v.pop("large"), **v, **et); Q.pop("quoi")
        else: vue(nom, v.pop("centre"), v.pop("d"), v.pop("large"), **v, **et)
    except Exception as ex: print("ERREUR", nom, repr(ex), flush=True); Q.pop("quoi", None)
    for o in cc: o.hide_render = False
print("FIN %.0f s" % (time.time() - DEBUT), flush=True)
