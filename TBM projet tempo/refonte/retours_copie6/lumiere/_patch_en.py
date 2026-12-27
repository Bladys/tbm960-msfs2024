f="cockpit_d/socle/ensemble.py"; s=open(f,encoding="utf-8",newline="").read(); crlf="\r\n" in s; s=s.replace("\r\n","\n")
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
i=s.index("def exterieur():"); j=s.index("def ciel():")
s=s[:i]+'''FIXES_PORTE = ("PP_CADRE", "PP_SEUIL", "PP_POCHES")            # pieces PP_ qui restent sur le fuselage quand la porte pilote s'ouvre
ECRANS6 = os.environ.get("TBM_ECRANS") or os.path.join(os.path.dirname(D), "refonte", "porte6", "montage", "ecrans6.npz")            # pieces interieures ACTUELLES du fuselage, portes fermees (refonte/porte6/src/ensemble_fus.py ecrans)


def _objet(nom, V, F, c=(.45, .45, .43)):
    import bpy
    me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist() if V else [], [], F); m = bpy.data.materials.new(nom); simple(m, c); me.materials.append(m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def peau(sauf=()):
    """Peau de l'avion autour du poste, vitres ouvertes, en deux objets : fuselage, porte pilote. sauf : pieces fournies autrement (jamais deux fois la meme)."""
    import repere as R
    z = np.load(EXT); L = ([], [], [0]), ([], [], [0])
    for n in sorted({x[:-2] for x in z.files if x.endswith("|v")}):
        if n.startswith(SANS) or n in VITRES or n.startswith(("VITRE_HUBLOT_F", "VITRE_HUBLOT_R")) or n in sauf: continue
        V, F, k = L[n.startswith(("PP_", "VITRE_PILOTE")) and not n.startswith(FIXES_PORTE)]; v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k[0]).tolist(); k[0] += len(v)
    return _objet("PEAU", *L[0][:2]), _objet("PEAU_PORTE", *L[1][:2])


def fond():
    """Fond de cabine faiblement eclaire a a = -170."""
    import bpy, repere as R
    q = bpy.data.meshes.new("FOND"); q.from_pydata([tuple(x) for x in R.h_vers_blender(np.array([(27, -28, -170), (-27, -28, -170), (-27, 37, -170), (27, 37, -170)], float))], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("FOND"); simple(m, (1, .98, .94), emet=.12); q.materials.append(m); f = bpy.data.objects.new("FOND", q); bpy.context.scene.collection.objects.link(f); return f


def exterieur():
    """Ce qui entoure les zones du poste : peau, interieur du fuselage, fond de cabine."""
    import repere as R
    if os.path.exists(ECRANS6):
        z = np.load(ECRANS6); N = sorted({x[:-2] for x in z.files if x.endswith("|v")}); C = {}
        for n in N: V, F, k = C.setdefault(tuple(np.round(z[n + "|c"], 3).tolist()), ([], [], [0])); v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k[0]).tolist(); k[0] += len(v)
        print("  ecrans du fuselage : %d pieces de %s (%s)" % (len(N), os.path.basename(ECRANS6), time.strftime("%d/%m %H:%M", time.localtime(os.path.getmtime(ECRANS6)))), flush=True); return [*peau(set(N)), *(_objet("PEAU_%02d" % i, V, F, c) for i, (c, (V, F, _)) in enumerate(C.items())), fond()]
    V, F, k = [], [], 0; s6 = os.path.join(os.path.dirname(D), "refonte", "porte6", "montage", "semis6.npz")            # ancien chemin : garde pour refaire la lumiere de la copie 6
    if os.path.exists(s6):
        z = np.load(s6)
        for n in sorted({x[:-2] for x in z.files if x.endswith("|v")}):
            if not n.startswith(("PP6_MONTANT", "PP6_PAROI", "PP6_PARE", "PP6_ACCOU", "CABINE_GARNI", "CABINE_MUR", "CABINE_PLAFOND")) or n == "CABINE_PLAFONNIERS": continue
            v = z[n + "|v"]; V.append(R.h_vers_blender(v)); F += (z[n + "|t"] + k).tolist(); k += len(v)
    return [*peau(), _objet("PEAU_INT", V, F), fond()]


'''+s[j:]
r('''    S = bpy.context.scene; S.render.engine = "CYCLES"; RE.gpu(); com = set(A.COMMUNES); AS.finitions(Z, True); ciel(); exterieur(); os.makedirs(SORT, exist_ok=True); defaut''','''    S = bpy.context.scene; S.render.engine = "CYCLES"; RE.gpu(); com = set(A.COMMUNES); AS.finitions(Z, True); ciel(); matieres_simples(Z); autour = exterieur() if "PEAU" not in bpy.data.objects else [o for o in bpy.data.objects if o.name.startswith("PEAU") or o.name == "FOND"]; os.makedirs(SORT, exist_ok=True); cache_annexes(Z, autour)
@@D defaut''')
i=s.index("@@D"); j=s.index("    B = S.render.bake; B.use_clear")
s=s[:i]+s[j:]
i=s.index("def cuit(Z, zones")
s=s[:i]+'''def matieres_simples(Z):
    """Toutes les matieres deviennent des couleurs mates, vitres et gravures transparentes."""
    import bpy, atelier as A, matieres as MA
    defaut = dict(coque=(150, 143, 128), planche_centre=(38, 39, 42), planche_cotes=(38, 39, 42), console=(120, 120, 118), volants=(32, 32, 34), plafond=(60, 60, 62), sieges=(150, 128, 100))
    for m in list(bpy.data.materials):
        n = m.name.split(".")[0].split("__")[0]
        if n == "FOND" or n.startswith("PEAU"): continue
        z = next((z for z, v in A.ZONES.items() if v == n), None); c = MA.F[n][0] if n in MA.F else defaut[z] if z else (12, 12, 13) if n.startswith(("TBM960_ECRAN", "CKP_VOYANTS")) else (110, 105, 98); simple(m, MA.lin(c), clair=n in ("CKP_VERRE", "CKP_GRAVURES"))


def cache_annexes(Z, autour=()):
    """Formes hautes, lampes, camera, voyants et textes ne font pas d'ombre."""
    import bpy
    dedans = {o.name for O in Z.values() for o in O} | {o.name for o in autour}
    for o in bpy.data.objects:
        if o.name not in dedans: o.hide_render = True
    for O in Z.values():
        for o in O: o.hide_render = "LUM_" in o.name or o.name.endswith(("_LUM", "_GRAV", "_GRAVURES")) or o.name == "COQ_ARRIERE_PROVISOIRE"


'''+s[i:]
r('taille, taille, alpha=False, float_buffer=True); im.generated_color = (0, 0, 0, 1)','taille, taille, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0)')
r('''a = a.reshape(taille, taille, 4)[::-1, :, :3].mean(2); f =''','''a = a.reshape(taille, taille, 4)[::-1]; plein = a[..., 3] > 0; a = np.where(plein, np.maximum(a[..., :3].mean(2), SOL), 0); f =''')
r('v = a[a > 0]\n','v = a[a > SOL]\n')
r('MINI, GAMMA = .16, .75;','MINI, GAMMA = .16, .75; SOL = 2e-4;')
open(f,"w",encoding="utf-8",newline="").write(s.replace("\n","\r\n") if crlf else s)
