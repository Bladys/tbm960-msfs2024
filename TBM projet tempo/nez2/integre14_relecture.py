# -*- coding: utf-8 -*-
"""Corrections demandees par la relecture (photos, video, manuel) : ferrures des tirants, joint rouge, livree du capot, phare du train, libelles et provenances.
usage : python integre14_relecture.py <dossier des sources>      une seule fois, apres integre12 et integre13 ; chaque remplacement est compte."""
import sys, os, ast
D = sys.argv[1]


class F:
    def __init__(s, n): s.n = n; s.p = os.path.join(D, n); s.t = open(s.p, encoding="utf-8").read().replace("\r\n", "\n"); s.k = 0
    def r(s, a, b, k=1):
        c = s.t.count(a); assert c == k, (s.n, "attendu %d, trouve %d" % (k, c), a[:140]); s.t = s.t.replace(a, b); s.k += k; return s
    def ecrit(s):
        if s.n.endswith(".py"): ast.parse(s.t)
        open(s.p, "w", encoding="utf-8", newline="\n").write(s.t); print("%-28s %d corrections" % (s.n, s.k))


# ------------------------------------------------------------------ 1. capot : rien ne doit depasser de la peau
f = F("pieces_capot.py")
f.r('x = bloc(enveloppe([(0, 0, .36), (1.24, 0, .30)], 14), -.045, .045, .015, "primaire_vert")', 'x = bloc(enveloppe([(0, 0, .36), (.94, 0, .30)], 14), -.045, .045, .015, "primaire_vert")')      # l'oeil s'arrete a la platine, sous la peau
# joint rouge : sur l'avion, il ne se voit que sur 4 cm, au coin avant du bas de la porte gauche (video, 1171 a 1174 s)
f.r('''        for s0, s1, n_ in ((sb + .21, sb + 6.1, 5), (62.2, se - .1, 5)):                                     # il affleure dans la fente, aux deux coins du bas et le long du montant arriere
            r_ = r_ + nappe([[(s, abscisse(s, y=yd(s) + k)) for k in (-.026, .026)] for s in np.linspace(s0, s1, n_)], c, .05, .30, "silicone_rouge")
        r_ = r_ + nappe([[(sb + s, abscisse(sb + s, y=yd(sb + s) + k)) for k in (-h, h + .01)] for s, h in ((.41, .045), (.66, .050), (1.66, .040), (2.76, .012))], c, -.004, .05, "silicone_rouge")
        r_ = r_ + nappe([[(float(sarl(l)) + k, l) for l in np.linspace(abscisse(69.4, x=X_BANDE + .1), abscisse(69.4, y=yd(69.4)), 15)] for k in (-.026, .026)], c, .05, .30, "silicone_rouge")
''', '''        if c == 1:                                                                                          # il affleure dans la fente, au coin avant du bas de la porte gauche seulement, sur 4 cm [V]
            r_ = r_ + nappe([[(sb + s, abscisse(sb + s, y=yd(sb + s) + k)) for k in (-h, h + .01)] for s, h in ((.45, .020), (.62, .046), (1.50, .042), (2.05, .012))], c, -.004, .30, "silicone_rouge")
''')
f.ecrit()

# ------------------------------------------------------------------ 2. livree : diagonale claire et chiffres 960, cales sur la photo de F-HAHF
f = F("peindre_moteur.py")
f.r("DIAG_HAUT = [(5.2, 62.75), (4.9, 66.55), (3.4, 70.65), (1.7, 73.75), (-.3, 78.15)]                          # (y, s) : trainee claire qui part du bas arriere de la porte et passe sur le fuselage ; memes points que decoration.py",
    "DIAG_HAUT = [(63.0, 5.25), (65.27, 5.22), (66.96, 5.01), (68.32, 4.76), (69.68, 4.40), (71.9, 3.65), (73.78, 2.85), (75.83, 1.85), (78.22, .61)]      # (s, y) : bord du haut de la trainee claire qui part de l'arriere de la porte et passe sur le fuselage ; memes points que decoration.py")
f.r("DIAG_BAS = [(5.2, 62.75), (4.0, 65.15)", "DIAG_BAS = [(5.2, 62.75), (4.0, 65.15)")
f.r("diag = cov(np.minimum(cote_diag(DIAG_BAS) * -1, cote_diag(DIAG_HAUT))) * ((y < 5.2) & (s > 62.7) & (y > -5.4))", "diag = cov(np.minimum(cote_diag(DIAG_BAS), -au_dessus(DIAG_HAUT, s, y))) * ((y < 5.3) & (s > 62.7) & (y > -5.4))")
f.r("q = 120; e = .42; W, H = 2.25, 2.40; r = .55; pas = 3.42; M = Image.new", "q = 120; e = .41; W, H = 2.67, 2.33; r = .65; pas = 3.22; M = Image.new")
f.r("H - e / 2; m = 1.36\n", "H - e / 2; m = 1.15\n")
f.r('"""Couverture du 960 : meme place des deux cotes, toujours lisible, incline comme le bas de la bande rouge."""', '"""Couverture du 960, cale sur la photo du cote gauche [P] ; cote droit par symetrie [E] : meme place, toujours lisible."""')
f.r("L = 9.6; ds = np.where(x > 0, s - 51.6, 63.2 - s); pente = np.where(x > 0, .062, -.040); v = y - np.where(x > 0, 2.36, 2.78) - pente * ds; u = ds - .40 * v;",
    "L = 9.5; ds = np.where(x > 0, s - 51.72, 61.50 - s); pente = np.where(x > 0, .080, -.080); v = y - np.where(x > 0, 2.286, 3.068) - pente * ds; u = ds - .287 * v;")
f.r('    nor[peau | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau, np.minimum(ao / .9, 1), ao)',
    '    nor[peau | e | est("echappement_int")] = (.5, .5, 1); ao = np.where(peau, np.minimum(ao / .9, 1), ao); f_ = ND.grey_closing(ao, size=(13, 13)); ao = np.where(peau & (ao > .5) & (f_ > .95), np.maximum(ao, f_), ao); del f_      # trait fin et sombre laisse par le pli du ventre, absent des photos : ferme\n    ao = ao')
f.ecrit()

# ------------------------------------------------------------------ 3. libelles et provenances
f = F("construire_moteur.py")
f.r("Caisson habillé d'une feuille d'inox gaufrée", "Caisson de la batterie, habillé d'une feuille d'inox gaufrée"); f.r("Ourlets, prises et ferrures du caisson\"", "Ourlets, prises et ferrures du caisson de la batterie\""); f.r('"Alternateur de secours"', '"Génératrice de secours"')
f.r('et bagues des deux sorties rondes du séparateur", "[P] [V]"', 'et bagues des deux sorties rondes du séparateur", "[A] [V]"'); f.r('son conduit et son volet", "[P] [V]"', 'son conduit et son volet", "[A] [V]"'); f.r('à gauche sous le ventre", "[P]"', 'à gauche sous le ventre", "[A]"')
f.ecrit()
f = F("finaliser_moteur.py")
f.r('PORTE_D="Porte supérieure droite : deux loquets affleurants, une attache et un évent"', 'PORTE_D="Porte supérieure droite : deux loquets affleurants et une attache"'); f.r('VIS_PORTE_D="Loquets, attache et évent de la porte droite"', 'VIS_PORTE_D="Loquets et attache de la porte droite"')
f.ecrit()
f = F("finitions.py"); f.r('"alliage d\'aluminium forgé, peinture blanche brillante"', '"alliage d\'aluminium, peinture blanche brillante"'); f.ecrit()
f = F("pieces_train_corps.py"); f.r("Corps de l'atterrisseur : pièce moulée en alliage léger qui porte toute la jambe", "Corps de l'atterrisseur : la grosse pièce d'alliage léger qui porte toute la jambe"); f.ecrit()

# ------------------------------------------------------------------ 4. phare : les huit optiques entieres s'allument, a tous les niveaux de detail, avec l'intensite reelle
f = F("msfs.py")
f.r('"""Lettres des atlas du train, plus V (glace du phare) et L (diodes : materiau LIGHTS, que le simulateur allume)."""', '"""Lettres des atlas du train, plus V (glace du phare) et L (optiques : materiau LIGHTS, que le simulateur allume ; memes images que le train, l\'emission est reglee a l\'export)."""')
f.r('M["L"] = uni("LIGHTS", (.86, .77, .16), .30, 0.0, 1.0, (1.0, .97, .90), 60.0); return M', 'M["L"] = materiau("LIGHTS", "msfs_standard", tex, *J("TBM960_TRAIN")); return M')
f.ecrit()
f = F("finaliser_train.py")
f.r("i = [k for k, m in enumerate(o.data.materials) if m.name == fin]", "i = [k for k, m in enumerate(o.data.materials) if m.name in fin]")
f.r('separe(o, "phare_glace", "_GLACE", "V", "Glace du phare"); separe(o, "phare_diode", "_DIODES", "L", "Diodes du phare")',
    'separe(o, ("phare_glace",), "_GLACE", "V", "Glace du phare"); separe(o, ("phare_optique", "phare_filet", "phare_facette", "phare_fond", "phare_diode"), "_DIODES", "L", o["libelle"])\nbpy.data.objects["PHARE_OPTIQUES"]["libelle"] = "Monture noire des huit optiques du phare"')
f.ecrit()
f = F("exporter_train.py")
f.r("import msfs, cotes_train as K, mouvement_train as MV\n", "import msfs, cotes_train as K, mouvement_train as MV, pieces_train_phare as PH\n")
f.r('''def flou(q):
''', '''PHARE_CD = 136000.0                                          # intensite du phare en candelas [Daher] : valeur d'emission du materiau LIGHTS


def optiques_simples(o):
    """Phare vu de loin : les huit optiques en hexagones plats, places et plaques comme les vraies (meme ilot de texture, retrouve sur le maillage detaille)."""
    B = [K.T2H @ PH.ML @ PH.tra(*PH.vise(x, y, PH.Z_DIODE), 0) for x, y in PH.OPTIQUES]; I = [np.linalg.inv(A_ @ m) for m in B]; me = o.data; n = len(me.loops); vi = np.zeros(n, int); me.loops.foreach_get("vertex_index", vi); v = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))][vi]
    uv = np.zeros(2 * n); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); q = np.stack([v @ m.T for m in I]); k = np.argmin(np.hypot(q[..., 0], q[..., 1]), 0); q = q[k, np.arange(n)]; plat = np.abs(q[:, 2] - PH.Z_OPT) < .004; X = np.c_[q[plat, :2], np.ones(plat.sum())]; U = uv[plat]
    for _ in range(6):                                       # les flancs ont leur propre plan : moindres carres repris sans eux
        C, *_r = np.linalg.lstsq(X, U, rcond=None); e = np.linalg.norm(X @ C - U, axis=1); g = e <= max(3 * np.median(e), 1e-6); X, U = X[g], U[g]
    assert len(X) > 200 and e[g].max() < 2e-4, ("plan des optiques introuvable", len(X), float(e[g].max()))
    r = (PH.PAS_X / 2 - .0012) * 2 / math.sqrt(3) * .985; H = [(r * math.sin(math.radians(60 * j)), r * math.cos(math.radians(60 * j))) for j in range(6)][::-1]; V_, F_, T_ = [], [], []
    for m in B:
        F_.append(tuple(range(len(V_), len(V_) + 6))); V_ += [tuple((A_ @ m @ np.array([x, y, PH.Z_OPT, 1.0]))[:3]) for x, y in H]; T_ += [np.array([x, y, 1.0]) @ C for x, y in H]
    me = bpy.data.meshes.new("t_optiques"); me.from_pydata(V_, [], F_); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array(T_).ravel()); me.materials.append(o.data.materials[0]); msfs.couleur_blanche(me); me.update()
    a = (A_ @ K.T2H @ PH.ML)[:3, 2]; assert all(np.dot(p.normal, a) > 0 for p in me.polygons), "optiques retournees"; return me


def flou(q):
''')
f.r('for q in range(5):\n    coll, R = E.modele("TBM960_TRAIN", q)', 'DIODES = next(o for o in E.SRC.values() if o["atlas"] == "L"); m_ = DIODES.data.materials[0]; assert m_.name == "LIGHTS"; m_.msfs_emissive_factor = (.96, .98, 1.0); m_.msfs_emissive_scale = PHARE_CD; OPT_ME = optiques_simples(DIODES); DIODES["niv"] = 5; DIODES["garde"] = 10.0\nfor q in range(5):\n    coll, R = E.modele("TBM960_TRAIN", q)')
f.r('''        if diodes: E.groupe(diodes, "PHARE_TRAIN_DIODES", coll, V[g], q, NIV)
''', '''        if diodes and q < 2: E.groupe(diodes, "PHARE_TRAIN_DIODES", coll, V[g], q, NIV)
        elif diodes: x = bpy.data.objects.new("t_optiques", OPT_ME.copy()); E.TMP.objects.link(x); E.groupe([], "PHARE_TRAIN_DIODES", coll, V[g], q, NIV, [x])      # presentes a tous les niveaux : une lampe qui manque a un niveau s'eteint d'un coup
''')
f.r('''    if q < 3:                                                      # lumiere du phare : axe Z du noeud (glTF) dans le sens du faisceau, Y vers le haut
        d, u = K.dt(0, -.218, .976), K.dt(0, .976, .218); E.vide(''', '''    d, u = K.dt(0, -.218, .976), K.dt(0, .976, .218); E.vide(''')
f.r('+ .4 * np.array(d), (1, 0, 0), u), .08)', '+ .4 * np.array(d), (1, 0, 0), u), .08)      # lumiere du phare, a tous les niveaux : axe Z du noeud (glTF) dans le sens du faisceau, Y vers le haut')
f.ecrit()
f = F("verifier_export_train.py")
f.r('''    # matieres
''', '''    # phare : lampe et surface lumineuse presentes a tous les niveaux, intensite reelle, axe vers l'avant
    ma = {p["material"] for n in g.N if n["name"] == "PHARE_TRAIN_DIODES" and "mesh" in n for p in g.j["meshes"][n["mesh"]]["primitives"]}; lum = [g.j["materials"][i] for i in ma]
    dit({"PHARE_TRAIN_DIODES", "PHARE_TRAIN_LUMIERE"} <= set(noms) and [m["name"] for m in lum] == ["LIGHTS"] and max(lum[0].get("emissiveFactor", [0])) >= 9e4, "phare : optiques et lampe presentes, emission %.0f cd" % max(lum[0].get("emissiveFactor", [0]) if lum else [0]))
    if "PHARE_TRAIN_LUMIERE" in g.id and "PHARE_TRAIN_DIODES" in g.id:
        L_ = M0[g.id["PHARE_TRAIN_LUMIERE"]]; vp, ix_, uv_ = g.sommets("PHARE_TRAIN_DIODES"); c_ = (vp.min(0) + vp.max(0)) / 2; dit(L_[2, 2] > .95 and np.linalg.norm(L_[:3, 3] - c_) < .05 and (vp.max(0) - vp.min(0)).max() > .075, "phare : lampe a %.0f mm des optiques, faisceau vers l'avant (%.2f), optiques larges de %.0f mm" % (1000 * np.linalg.norm(L_[:3, 3] - c_), L_[2, 2], 1000 * (vp.max(0) - vp.min(0)).max()))
    # matieres
''')
f.ecrit()

# ------------------------------------------------------------------ 5. visionneur : phare qui eblouit, provenances
f = F("visionneur_donnees.py")
f.r('"H": "manuel Hartzell"}', '"H": "manuel Hartzell", "A": "photos de TBM 960"}\nHELICE_SANS_REPERE = {"PALE_86DB01B": "Manuel du pilote et certificat EASA ; contour relevé sur photos, épaisseur et vrillage estimés", "CONE_HELICE": "Photo officielle et vidéo", "VIS_CONE": "Vidéo du démontage ; nombre et place relevés sur photo", "CONTREPOIDS": "Manuel Hartzell ; forme estimée",\n                      "BAGUE_DEGIVRAGE": "Manuel Hartzell ; dessin estimé"}')
f.r('dict(n=o.name[:-2] if par_pale else o.name, l=o["libelle"], r=o["ref"], g=o["groupe"]', 'dict(n=o.name[:-2] if par_pale else o.name, l=o["libelle"], r=o["ref"], so="Planches du manuel Hartzell ; dimensions en partie estimées" if o["ref"] and o["ref"][0].isdigit() and not o["ref"].startswith("86DB") else HELICE_SANS_REPERE.get(o.name[:-2] if par_pale else o.name, "Forme déduite des planches Hartzell, dessin estimé"), g=o["groupe"]')
f.r('g="TRAIN", os="T_" + o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a=o["atlas"], f=', 'g="TRAIN", os="T_" + o["os"], e=[round(float(x), 2) for x in o["eclate"]], pale=0, c=0, a="T" if o["atlas"] == "L" else o["atlas"], lu=int(o["atlas"] == "L"), f=')
f.ecrit()
f = F("visionneur_modele.html")
f.r("x=d+e*F+k.rgb*uLueur;", "x=d+e*F+mix(k.rgb,vec3(1.,.985,.95),.6)*uLueur;")
f.r('["Source", h ? "" : p.r]', '["Source", h ? p.so : p.r]')
f.r('gl.uniform1f(u.uLueur, p.a === "L" || p.a === "Z" ? 5 * etat.phare : 0) } gl.uniform1f(u.uChoix, teinte(i));', '} const lu = p.lu || p.a === "L" || p.a === "Z" ? 5 * etat.phare : 0; if (lu !== lueur) gl.uniform1f(u.uLueur, lueur = lu); gl.uniform1f(u.uChoix, teinte(i));')
f.r("let jeu; gl.useProgram(q.p);", "let jeu, lueur = 0; gl.useProgram(q.p);")
f.r("const programme = (v, f) => {", '''/* halo d'un phare allume : carre tourne vers l'oeil, ajoute a l'image, cache par ce qui passe devant */
const COIN = `#version 300 es
uniform mat4 uVP; uniform vec3 uC,uX,uY; uniform float uR; out vec2 q; void main(){q=vec2(float(gl_VertexID&1)*2.-1.,float(gl_VertexID>>1)*2.-1.);gl_Position=uVP*vec4(uC+(uX*q.x+uY*q.y)*uR,1.);}`;
const HALO = `#version 300 es
precision highp float; in vec2 q; out vec4 o; uniform float uI;
void main(){float r=length(q);if(r>=1.)discard;float b=1.-r;o=vec4(vec3(1.,.985,.95)*uI*(.85*exp(-r*r*26.)+.16*b*b*b/(.05+r)),0.);}`;

const programme = (v, f) => {''')
f.r("range: programme(PLEIN, RANGE) };", "range: programme(PLEIN, RANGE), halo: programme(COIN, HALO) };")
f.r("  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.POLYGON_OFFSET_FILL);\n", '''  if (etat.phare > .01) P.forEach((p, i) => {
    if (!p.lu || !visible(i)) return; const [m] = matrices(p, 0), c = app(m, p.lo.map((x, j) => x + p.t[j] / 2)).slice(0, 3), d = uni(app(m, TR.faisceau, 0)), w = uni(sous(K.o, c)), k = borne(sca(d, w), 0, 1); if (k < .05) return;
    const h = prog.halo, x = [K.v[0], K.v[4], K.v[8]], y = [K.v[1], K.v[5], K.v[9]]; gl.useProgram(h.p); gl.uniformMatrix4fv(h.u.uVP, false, K.vp); gl.uniform3fv(h.u.uC, plus(c, w, 1.6)); gl.uniform3fv(h.u.uX, x); gl.uniform3fv(h.u.uY, y);
    gl.uniform1f(h.u.uR, 4 + 9 * k * k); gl.uniform1f(h.u.uI, etat.phare * k * k); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.bindVertexArray(vide); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.depthMask(true); gl.disable(gl.BLEND);
  });
  gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.POLYGON_OFFSET_FILL);
''')
f.ecrit()
