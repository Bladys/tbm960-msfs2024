# retouches du correcteur, 25/12 apres-midi : chaque remplacement doit etre trouve une seule fois
import json, numpy as np, re, sys
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage/"; f=S+"pieces_fus_porte_pilote.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
def ligne(debut,neuf):
    """remplace la ligne entiere qui commence par debut"""
    global t
    L=t.split("\n"); k=[i for i,l in enumerate(L) if l.startswith(debut)]; assert len(k)==1,(len(k),debut); L[k[0]:k[0]+1]=neuf.split("\n") if neuf is not None else []; t="\n".join(L)
# --- teinte du bas
r('PAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "claire")          # choix du joueur, le meme qu\'en cabine :','PAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "sombre")          # sans reglage, cette porte est sombre, accordee aux parois noires du poste (decision du 25/12, 15 h 36) ; le reglage vaut pour elle comme pour la cabine :')
# --- arete du montant de la coque
B=json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/bord_porte.json"))
T=np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/bord_se.npy")   # s, e, profondeur
tab=", ".join("(%.2f, %.3f, %.3f)"%tuple(v) for v in T)
r('FAC = .16                 ','''# arete du montant de la coque (cockpit_d/zones/coque/sortie/bord_porte.json, 13 h 56), dans le repere de la porte : (abscisse, ecart, profondeur). La levre de la garniture s'arrete a 2,5 mm d'elle, a fleur
BORD_COQUE = ['''+tab+''']
JEU_LEVRE, EP_LEVRE = .098, .138                                                     # 2,5 mm de jeu le long de la face ; 3,5 mm d'epaisseur
FAC = .16                 ''')
r('"db", "dl", "li"); NC = 14','"db", "dl", "li", "le", "pl", "kl"); NC = 17')
r('for t in (FACE_S, FACE_H, FACE_D, BASE_C, BASE_F, PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE,','for t in (FACE_S, FACE_H, FACE_D, BASE_C, BASE_F, PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE, BORD_COQUE,')
r('[PROF, 21]])','[PROF, 21, JEU_LEVRE]])')
r('        self.t2b = np.stack(L + [D, db - .02, dl, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1)','''        bs = np.array(BORD_COQUE).T; fin = 1 - lisse_(s, 94.6, 96.2); le = np.interp(s, bs[0], bs[1]) - JEU_LEVRE * np.interp(s, [92.7, 94.0], [.84, 1.45]) - 1.1 * (1 - fin) - 3.0 * (1 - lisse_(s, 71.6, 72.6)); kl = lisse_(s, 71.4, 74.4) * fin          # bout de la levre, profondeur de l'arete, part de la descente de la face vers elle
        self.t2b = np.stack(L + [D, db - .02, dl, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0]), le, flou(-np.interp(s, bs[0], bs[2]).reshape(f), 2).ravel(), kl], 1)''')
# --- face qui descend vers l'arete, levre
r('def tronc(r, clair):','''def face_c(r):
    """profondeur de la face claire, qui s'arrondit d'un seul galbe vers l'arete du montant de la coque ; et facteur de pente"""
    de = np.maximum(r[15] - r[10], 0) * r[16]; L = 1.05 + .45 * np.clip(de - .4, 0, .8); t = np.clip((r[3] - r[14] + L) / L, 0, 1); return r[10] + de * t * t, np.sqrt(1 + (2 * de * t / L) ** 2)


def levre_(r):
    """levre moulee au bord de la garniture claire, le long du montant de la coque : (face, bout, dos), positifs dehors"""
    D, m = face_c(r); return (D - r[2]) / m, (r[3] - r[14]) * .85, (r[2] - D) / m - EP_LEVRE


def tronc(r, clair):''')
r("    return ch, D - d, d - db\n","    if clair: D, m = face_c(r); return ch, (D - d) / m, d - db\n    return ch, D - d, d - db\n")
# --- poignee de maintien : bossage moule
i=t.index("# poignee de maintien, dans son repere"); j=t.index("FENTE_AIR = np.array"); t=t[:i]+'''# prise de main du montant oblique : bossage moule dans la garniture, sans arete rapportee, et creux pour les doigts du cote de la glace [M] place et longueur : t980_pilote_z, hahf_pilote ; galbe fondu demande par le joueur le 25/12
PM_H, PM_C, PM_Q = .30, .17, (1.95, 2.20, 1.05)                                       # saillie du bossage, creux derriere lui ; milieu le long du montant, demi-longueur, dont fondu


def bosse_pm(P, r):
    """saillie de la prise de main sur la paroi de l'embrasure, vers la glace ; negative dans le creux"""
    q, v = qv(P); b = np.zeros(len(P)); k = np.nonzero((np.abs(q - PM_Q[0]) < PM_Q[1]) & (v > -3.5) & (r[2] > -3.2) & (r[2] < -1.2) & (P[:, 2] > -141))[0]
    if len(k): c = lambda x, l: np.where(np.abs(x) < l, np.cos(np.clip(x / l, -1, 1) * PI_ / 2) ** 2, 0.0); d = r[2, k]; b[k] = (1 - lisse_(np.abs(q[k] - PM_Q[0]), PM_Q[1] - PM_Q[2], PM_Q[1])) * (PM_H * c(d + 2.36, .80) - PM_C * c(d + 1.66, .44))
    return b


def paroi_m(P, r):
    """paroi de l'embrasure avec sa prise de main moulee"""
    return paroi(r) - bosse_pm(P, r)


'''+t[j:]
i=t.index("def f_ouv(P, r, p):"); j=t.index("def f_haut(P, nu=0):"); t=t[:i]+t[j:]
r("f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.28, .32])); q = paroi(r)\n",'''f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.28, .32])); q = paroi_m(P, r); k = np.nonzero((r[14] > -1.2) & (r[3] > -1.6))[0]
    if len(k): A, B_, C_ = levre_(r[:, k]); f[k] = u2(f[k], np.maximum(np.maximum(c2(A, B_, .045), C_), -1.35 - r[3, k]), np.clip(-A - .05, 0, .09))          # la levre prolonge la face ; conge derriere elle
''')
r("h = f_ouv(P, r, q); f = i2(f, q,","f = i2(f, q,")
r("i2(i2(f, -h, .02), -fente_air(P, q), .02)","i2(f, -fente_air(P, q), .02)")
r("ch, fa, dos = tronc(r, True); q = paroi(r); g =","ch, fa, dos = tronc(r, True); q = paroi_m(P, r); g =")
r("[(nu, lambda P: (lambda r: f_ouv(P, r, paroi(r)))(REL(P)), 0), (lambda P: paroi(REL(P)),","[(lambda P: levre_(REL(P))[0], lambda P: levre_(REL(P))[1], .045), (lambda P: levre_(REL(P))[2], lambda P: levre_(REL(P))[1], 0), (lambda P: paroi(REL(P)),")
r("(lambda P: paroi(REL(P)), lambda P: np.where((P[:, 1] > 17.0)","(lambda P: paroi_m(P, REL(P)), lambda P: np.where((P[:, 1] > 17.0)")
r("sur = np.abs(paroi(r)) < .02;","sur = (np.abs(paroi(r)) < .02) & (np.abs(bosse_pm(V, r)) < 1e-4);")
i=t.index("def pt_qvd(q, v, d):"); j=t.index("def bord5(L, d, dl, c):"); t=t[:i]+t[j:]
i=t.index("def poignee_maintien():"); j=t.index("PLAC = (-129.76"); t=t[:i]+t[j:]
r("\n    p = p + poignee_maintien()\n","\n")
r(", bague et fond noir de la fente d'air courbe, doublure noire de la fente de la poignee de maintien",", bague et fond sombre de la fente d'air courbe")
r("fente d'air courbe du montant avant, poignée de maintien du montant oblique et son ouverture","fente d'air courbe du montant avant")
r("((-.215, -.05), (-.17, .008), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.07))","((-.30, -.012), (-.12, .004), (-.02, .012), (.025, .008), (.045, -.02), (.045, -.07))")          # le bord nait dans la paroi en pente tres douce : plus de ligne
r('((-.105, -.105), (.105, -.105), (.105, -.085), (-.105, -.085))], 1), "noir_mat")','((-.105, -.105), (.105, -.105), (.105, -.085), (-.105, -.085))], 1), "gris_boitier")')
# --- joint de la glace : un pied de largeur constante pose sur la glace
r("((0, -.035), (.10, .034), (.30, .066), (.60, .064), (.88, .030), (1.0, -.004)): d = dl + .015 + (-.345 - dl - .015) * t;","((0, -.035), (.12, .040), (.45, .058), (.72, .075), (.86, .145), (.955, .205), (1.0, .212)): d = dl + .015 + (-.345 - dl - .015) * t;")
# --- voyants
r("VO_P, VO_G = (.246, .283, .11), (.404, .456, .12)","VO_P, VO_G = (.180, .200, .055), (.250, .272, .060)")
t=re.sub(r"(VO_P, VO_G = \(\.180.*?\)) {2,}#[^\n]*",r"\1                                    # reperes : rayon vu (9 et 12,7 mm), rayon du logement, profondeur du disque ; presque a fleur, bague fine [P] principe du 930, refus du joueur du 25/12",t,count=1)
i=t.index("    e = R_ + .036; c = "); j=t.index("    return garde_sens(p).T(M), rond_([(-.016, r), (-.016, 0)], n, \"vitre\").T(M)"); t=t[:i]+'''    e = R_ + .030; c = "garniture_claire" if not grand else FIN_BAS; p = coque(np.array([an(e + .003, zs(e) - .015), an(e, zs(e) + .006), an(e - .012, zs(e - .012) + .012), an(r + .014, zs(r + .014) + .009), an(r + .002, .004)]), c, bouts=False) + coque(np.array([an(r + .002, .004), an(r - .001, -.022 - z)]), "noir_mat", bouts=False)
'''+t[j:]
r('puits noir, repere vert au fond ; rend aussi','puits court ; le disque vert ou raye glisse au fond (reperes_) ; rend aussi')
r("def voyant_(M, V, f, grand=False):",'''def coupe_(P, n, c):
    """polygone convexe P (plan) garde du cote n.p <= c"""
    R = []
    for a, b in zip(P, P[1:] + P[:1]):
        u, v = a[0] * n[0] + a[1] * n[1] - c, b[0] * n[0] + b[1] * n[1] - c
        if u <= 0: R.append(a)
        if u * v < 0: k = u / (u - v); R.append((a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])))
    return R


def reperes_(L):
    """disques des reperes de verrouillage, un seul groupe qui glisse derriere les fenetres quand le levier tourne : vert au repos, rouge raye de blanc en biais des que le levier part. L : [(repere de la fenetre, cotes)]"""
    p = Piece(); G = np.array(MV.REPERES_GLISSE)

    def pose(M, Q, fin): q = np.array([(M @ [*v, 1])[:3] for v in Q]); p.ajoute(q, [tuple(range(len(Q)))], [[(v[0], v[1]) for v in Q]], fin)
    for M, (r, R_, z) in L:
        c = r + .035; g = M[:3, :3].T @ G; s = math.sqrt(.5); rot2 = lambda P, o=(0, 0): [(x + o[0], y + o[1], -z - .004) for x, y in P]; a = [(c * math.cos(v * RAD), c * math.sin(v * RAD)) for v in range(0, 360, 20)]; pose(M, rot2(a), "vert_vif"); l = .115 * c / .215
        for k in range(-4, 4):                                                        # rayures a 45 degres, sur le disque range a cote ; il arrive a la place du vert quand le groupe glisse de G
            q = coupe_(coupe_(a, (s, s), (k + 1) * l), (-s, -s), -k * l)
            if len(q) > 2: pose(M, [(x - g[0], y - g[1], -z - .004 - g[2]) for x, y in q], "rouge_vif" if k % 2 else "plastique_blanc")
    return dict(p=p, nom="PP_REPERES", os_="PP_REPERES", atlas="P", densite=1.6, ouvert=1, eclate=(-12, 0, 0), ref="[E] couleurs et rayures, principe du 930 ; places [O] figure du manuel", libelle="Repères des verrous : verts levier verrouillé, rouges rayés de blanc dès que le levier tourne")


def voyant_(M, V, f, grand=False):''')
r('    L.append(dict(p=garde_sens(ve), nom="PP_VOYANTS_VERRE"','    L.append(reperes_([(m, VO_P) for m in R["voyants"]] + [(R["voyant_levier"], VO_G)]))\n    L.append(dict(p=garde_sens(ve), nom="PP_VOYANTS_VERRE"')
r("trois fenêtres de 16 mm et une de 25 mm près du levier, repère vert ; vis des garnitures","trois petites fenêtres rondes à bague fine et une près du levier ; vis des garnitures")
# --- levier, bague, etiquettes
r("LI_L, LI_R, LI_B = 5.98, .66, .53","LI_L, LI_R, LI_B = 5.82, .66, .53")
i=t.index("(zb - .10, .975), (zb + .012, .975)"); r("(zb - .10, .975), (zb + .012, .975), (zb + .090, .885), (zb + .148, .80)","(zb - .10, .90), (zb + .012, .90), (zb + .090, .845), (zb + .148, .785)")
i=t.index("    R_, Z_ = np.array([(.605, .05), (.655, .135)"); j=t.index('    L.append(dict(p=q.T(rep_int(MV.BOUTON)), nom="PP_BAGUE_BOUTON"'); t=t[:i]+t[j:]
r("Cuvette moulée autour du bouton de déverrouillage, avec la pointe rouge de l'étiquette HOLD TO UNLOCK","Cuvette moulée autour du bouton de déverrouillage")
# --- plaque des limites
r('p = coque(np.array(S_), "plaque_alu"); B_ = np.array(B_)','p = coque(np.array(S_), "garniture_noire"); B_ = np.array(B_)')
# --- seuil
r('p = coque(np.stack(V, 1), "alu_brosse"); V = []','p = coque(np.stack(V, 1), "z_alu_rail"); V = []          # aluminium anodise : la patine commune gribouillait l\'alu brosse de rayures blanches')
# --- rivets visibles
r('r = .075; riv = rond_([(-.012, r * 1.62), (.036, 0)], 8, "fond_vis")','r = .075; riv = rond_([(-.012, r * 1.62), (.030, r * .95), (.044, 0)], 8, "gris_boitier")')
# --- gaches
r("y0, yp, y1, y2 = -1.28, -.46, .12, yt + .42","y0, yp, y1, y2 = -1.28, -.60, .0, yt + .42")
r("(.17, -.60), (.135, y2 - .30)","(.17, -.70), (.135, y2 - .30)"); r("(-.135, y2 - .30), (-.17, -.60)]","(-.135, y2 - .30), (-.17, -.70)]"); r("-.60 + .17 * math.sin(a * RAD)","-.70 + .17 * math.sin(a * RAD)")
r("tra(-.66, -.93, z1)","tra(-.66, -.95, z1)"); r("tra(.66, -.93, z1)","tra(.66, -.95, z1)"); r("A @ tra(-.69, .33, 0)","A @ tra(-.69, .30, 0)"); r("A @ tra(.69, .33, 0)","A @ tra(.69, .30, 0)")
r("DEMI_REC = (78.14, 90.65), 1.30","DEMI_REC = (78.14, 90.65), 1.20"); r("DEMI_BANDE, RANG_BANDE = .90, 4.8","DEMI_BANDE, RANG_BANDE = 1.06, 4.8")
r("np.linspace(ec[1], ec[2], max(2, math.ceil((ec[1] - ec[2]) / .15) + 1))","ec[1] - (ec[1] - ec[2]) * COIN"); r("np.linspace(DEMI_REC, DEMI_BANDE, max(2, math.ceil((DEMI_REC - DEMI_BANDE) / .15) + 1))","DEMI_REC - (DEMI_REC - DEMI_BANDE) * COIN")
r("def pas_clair():","COIN = np.array([0, .06, .30, 1.0])                                                  # points d'un bord d'echancrure : il tombe franc, avec un petit coin rond\n\n\ndef pas_clair():")
r("(demi - fond), 0.0), 1.0)\n","(demi - fond), 0.0), 1.0); t = math.sqrt(1 - (1 - t) ** 2)          # quart de rond : bord net au lieu d'un biais en dents\n")
r('PR[..., 1]); p = p + file_(z, PR, "fond_vis")          # il s\'enfonce','PR[..., 1]); p = p + file_(z, PR, "garniture_claire")          # fond clair de l\'echancrure [P] ref_gache ; il s\'enfonce')
r("(.03, -2.15), (.18, -2.45), (.40, -2.66), (.70, -2.78), (1.10, -2.79)","(.03, -2.16), (.18, -2.50), (.40, -2.71), (.70, -2.79), (1.10, -2.80)")          # bande voulue par la coque : 5 mm sous l'arete
open(f,"w",encoding="utf-8",newline="\n").write(t); print("ok",t.count("\n"))
