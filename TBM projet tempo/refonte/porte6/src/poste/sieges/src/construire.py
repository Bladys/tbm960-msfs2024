# -*- coding: utf-8 -*-
"""construire.py (Python de l'atelier, sans Blender) : tous les noeuds de la zone, forme basse -> travail/noeuds.npz. Option : volumes (sans ranger les textures)."""
import sys, json, math, os, time
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import sans_blender
from assemblage import *
import quincaillerie as Q, matieres as MA, masque as MQ, pose_masque as PM, noeuds_np as NN
from geo import tra, rot, somme, Piece
from formes import rect, adouci, balaye
import geo
from finitions import finitions
T = Z + "travail/"; A = np.load(T + "basses.npz"); J = json.load(open(T + "basses.json")); REP = json.load(open(T + "reperes.json"))
PIV = np.array(REP["pivot"]); INC = REP["incline"]; CH = np.array(REP["charniere"])


def M_D():
    """Repere D (X, h, f) -> S."""
    a = math.radians(INC); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0, PIV[0]], [0, c, s, PIV[1]], [0, -s, c, PIV[2]], [0, 0, 0, 1]])


O_HAUTEUR, O_DOSSIER = (-203.2, -262, 170), (-225.2, -200, -24)      # pivots des leviers : sur le bac, et sur la plaque du dossier


def vise_boucle(p, n):
    """La languette va droit dans son verrou, a mi-hauteur du corps de la boucle : tangente et normale."""
    c, w = np.array(REP["boucle"]), np.array(REP["boucle_n"]); r = p - c; r = r - w * (r @ w); r /= np.linalg.norm(r); t = c + r * 22 - w * 1.5 - p; t /= np.linalg.norm(t); n = n - t * (n @ t); return t, n / np.linalg.norm(n)


def siege():
    """Noeuds du siege gauche, dans S."""
    N = []; ch = Noeud("SIE_005_01", (0, -393.0, 95)); N.append(ch); asi = Noeud("SIE_005_01_ASSISE", (0, -203, 140), "SIE_005_01"); N.append(asi); dos = Noeud("SIE_005_01_DOSSIER", PIV, "SIE_005_01_ASSISE"); N.append(dos)
    asi.cuir(A, J, "assise"); dos.cuir(A, J, "dossier"); dos.cuir(A, J, "tete"); bra = Noeud("SIE_006_01", CH, "SIE_005_01_DOSSIER"); bra.cuir(A, J, "bras"); N.append(bra); san = Noeud("SIE_013_01", REP["boucle"], "SIE_005_01_ASSISE"); san.cuir(A, J, "sangles"); N.append(san); BT = np.mean([np.array(REP["sangles"][k][1][0]) for k in ("harnais_e", "harnais_a")], 0); har = Noeud("SIE_013_01_HARNAIS", BT, "SIE_005_01_ASSISE"); har.cuir(A, J, "harnais"); N.append(har)
    ar, na, bas = Q.dos_rigide(); MD = M_D(); dos.piece(ar, MD, "dos_ar", .55, 30); dos.lots[-1]["n"] = [x @ MD[:3, :3].T for x in na]; dos.piece(bas, MD, "dos_bas", .4)      # normales exactes de la forme
    # chassis, bac, tiges, articulation
    for p, c, d in Q.chariot(): ch.piece(p, None, c, d)
    jc, jb = map(Q.soude_piece, Q.separe(Q.jupe(), (0, 1, 0))); asi.piece(jc, None, "jupe", .50, 13); asi.piece(jb, None, "jupe_bouts", .1)
    for t in Q.tiges(): asi.piece(t, None, "tige", .4)
    for c in (1, -1): asi.piece(Q.patte_flasque(c), None, "cale", .4); asi.piece(Q.flasque(c), None, "flasque", .7); dos.piece(Q.bras_dossier(c), MD, "bras_dossier", 1.0)
    CD = np.array([-251.5, 250.0, 6.0]); dos.piece(Q.moyeu_accoudoir(), MD @ tra(-220.6, CD[1], CD[2]), "moyeu", 1.0); E = np.array([[1, 0, 0, CD[0]], [0, 0, 1, CD[1] + 310.6], [0, -1, 0, CD[2] - 1.5], [0, 0, 0, 1.0]]); bra.piece(Q.bout_accoudoir(), MD @ E, "embout", 1.2)
    # boucle
    co, cr = Q.boucle_ceinture(); bn = np.array(REP["boucle_n"]); Mb = cadre_S(np.array(REP["boucle"]) - bn * 8.6, (1, 0, 0), z=bn); san.piece(co, Mb, "boucle_corps", 1.2); bo = Noeud("SIE_012_01", REP["boucle"], "SIE_013_01"); bo.piece(cr, Mb, "boucle_couronne", 1.25); N.append(bo)
    # languettes et reglages
    for nom in ("harnais_e", "harnais_a", "ventrale_e", "ventrale_a"):
        for k, f, c, dn in ((1, Q.languette, "languette", -1.3), (2, Q.reglage, "reglage", 0.0)): p, t, n, b = map(np.array, REP["sangles"][nom][k]); t, n = vise_boucle(p, n) if c == "languette" else (t, n); Ml = np.eye(4); Ml[:3, 0], Ml[:3, 1], Ml[:3, 2], Ml[:3, 3] = np.cross(t, n), t, n, p + n * (dn + (3.2 if c == "reglage" and "ventrale" in nom else 0)); cible = har if (c == "reglage" and "harnais" in nom) else san; court = c == "reglage" and "ventrale" in nom; cible.piece(f(patte=24.0) if court else f(), Ml, c + ("_court" if court else ""), 1.2 if c == "languette" else 1.05)
    # poignees
    av = Noeud("SIE_002_01", (0, -341, 286.5), "SIE_005_01_ASSISE"); av.piece(Q.poignee_avant(), None, "poignee_av", 1.0); N.append(av)
    for nom, o, ang in (("SIE_003_01", O_HAUTEUR, 12), ("SIE_004_01", O_DOSSIER, 30)):
        a = math.radians(ang); h = Noeud(nom, o, "SIE_005_01_ASSISE"); h.piece(Q.palette(pied=-(-O_HAUTEUR[0] - Q.BAC + .2) if "003" in nom else -8.0), cadre_S(o, (0, math.sin(a), math.cos(a)), z=(-1, 0, 0)), "palette" + nom[6:7], 1.2); N.append(h)
    # chauffage
    c, b = Q.interrupteur_chauffage(); oi = np.array(REP["chauffage"][0]); ni = np.array(REP["chauffage"][1]); Mi = cadre_S(oi, (1, 0, 0), z=ni); asi.piece(c, Mi, "chauff_c", 1.5); r = Noeud("SIE_001_01", oi + ni * 3.0, "SIE_005_01_ASSISE"); r.piece(b, Mi, "chauff_b", 1.5); N.append(r); return N


def rails():
    n = Noeud("SIE_RAILS", (0, 0, 0)); n.noms = ("SIE_RAILS_G", "SIE_RAILS_D")
    for x in (-184.15, 72.39):
        for p, c in Q.rails(x): n.piece(p, None, c, .75)
    return [n]


def _rigide(M):
    """Repere (u, v, w) d'une piece mobile du masque -> S, pose d'aplomb sur la garniture a l'endroit ou elle est."""
    g = PM.garniture(); o = M[:3, 3]; P0, n = g(o[0], o[1], 0.0); h, _ = g(o[0], o[1] + .5, 0.0); b, _ = g(o[0], o[1] - .5, 0.0); W = -n; V = h - b; V = V - (V @ W) * W; V /= np.linalg.norm(V); U = np.cross(W, V); F = np.eye(4); F[:3, 0], F[:3, 1], F[:3, 2] = U, V, W; F[:3, 3] = PM.vers_S(P0) + W * o[2]; R = np.eye(4); R[:3, :3] = M[:3, :3]; return F @ R


AIL = 34.2                                                  # ecart des ailettes a l'axe du masque


def rigide_masque(M):
    """Corps du masque : un seul repere rigide, tangent a la garniture au milieu du masque ; toutes les commandes tombent ainsi exactement sur leur face."""
    o = MQ.plan_axe(105, 0); return _rigide(tra(o[0], o[1], 0)) @ tra(-o[0], -o[1], 0) @ M


def masques():
    """Masque de la paroi gauche (place droite, _02) ; son miroir a la paroi droite est celui du pilote (_01)."""
    E = PM.epouse; O = []
    def noeud(nom, M, parent): n = Noeud(nom + "_01", _rigide(M)[:3, 3] if M is not None else PM.cadre()[:3, 3], parent and parent + "_01" if parent and not parent.endswith("MASQUE") else parent); n.noms = (nom + "_02", nom + "_01"); O.append(n); return n
    c = noeud("SIE_023", None, None); RG = rigide_masque; c.piece(E(MQ.coupelle()), None, "coupelle", .38); c.piece(E(MQ.boitier()), None, "boitier_masque", .38); m = Noeud("SIE_023_01_MASQUE", PM.cadre()[:3, 3], "SIE_023_01"); m.noms = ("SIE_023_02_MASQUE", "SIE_023_01_MASQUE"); O.append(m); m.piece(MQ.visage(), RG(np.eye(4)), "visage", .72, 60); m.piece(MQ.regulateur(), RG(np.eye(4)), "regulateur", 1.0); m.piece(MQ.curseur_nez(), RG(MQ._M(26, 0, 17, -12)), "nez", 1.0)
    for i, (p, k) in enumerate(MQ.fils()): m.piece(E(p), None, "%s%d" % (k, i), 1.0 if k != "tuyau_noir" else .8, 60)
    tc, tb, tM = MQ.temoin(); m.piece(tc, _rigide(tM), "temoin_corps", 1.0, 40); n = noeud("SIE_021", tM, "SIE_023_01_MASQUE"); n.piece(tb, _rigide(tM), "temoin_bague", 1.0, 40)
    b = MQ.pose_boite_bruit(); m.piece(E(MQ.boite_bruit().T(b)), None, "bruit", 1.2); K = "SIE_023_01_MASQUE"
    for i, sg in enumerate((1, -1)): M = MQ._M(150, sg * AIL, 20); n = Noeud("SIE_016_0%d" % (i + 1), RG(M)[:3, 3], K); n.noms = ("SIE_016_0%d" % (i + 3), "SIE_016_0%d" % (i + 1)); n.piece(MQ.ailette(sg), RG(M), "ailette%d" % i, 1.1); O.append(n)
    for nom, p, M in (("SIE_017", MQ.languette_n(), MQ._M(146, 16.5, 36 + 26 / 36 + .12, -math.degrees(math.atan(1 / 36)))), ("SIE_018", MQ.molette_urgence(), MQ._M(122, -8, 36 + 2 / 36 + .12, -math.degrees(math.atan(1 / 36)))), ("SIE_019", MQ.bouton_test(), MQ._M(122, -8, 36 + 2 / 36 + 1.6, -math.degrees(math.atan(1 / 36)))), ("SIE_020", MQ.glissiere_lunettes(), MQ._M(76, 0, 31)), ("SIE_022", MQ.curseur(8, 7, 2.6), b @ tra(0, 5, 13.15))): n = noeud(nom, None if nom != "SIE_022" else M, K); F = RG(M) if nom != "SIE_022" else _rigide(M); n.pivot = F[:3, 3]; n.piece(p, F, nom, 1.3)
    return O


CASQUE_H = (18.75, 25.9, -146.4)                            # ou l'arceau repose sur sa patere (H, cote gauche ; le vrai est a droite) [E]


def casque():
    """Casque pendu a sa patere, paroi droite, entre la vitre et la coupe du masque (photo 2206t_03)."""
    import casque as CQ
    o = PM.vers_S(np.array(CASQUE_H)); t = math.radians(6.0); M = np.eye(4); M[:3, 0] = (0, 0, -1); M[:3, 1] = (-math.sin(t), math.cos(t), 0); M[:3, 2] = (math.cos(t), math.sin(t), 0); M[:3, 3] = o; n = Noeud("SIE_CASQUE", o); n.noms = ("SIE_CASQUE_G", "SIE_CASQUE"); n.cotes = (-1,)
    for p, k, d in CQ.tout(): n.piece(p, M, k, d, 40)
    g = PM.garniture(); uu = (PM.A0 - CASQUE_H[2]) * 25.4; vs = np.linspace(-120, 60, 181); P, N_ = g(np.full(181, uu), vs, np.zeros(181)); i = int(np.argmin(np.abs(P[:, 1] - CASQUE_H[1] - .25))); m, nn = PM.vers_S(P[i]), N_[i]; F = cadre_S(m, (0, 0, 1), z=-nn); n.piece(Q.plaque([(-9, -15), (9, -15), (9, 13), (5, 17), (-5, 17), (-9, 13)], 3.2, .8, "noir_satin"), F @ tra(0, 0, .3), "patere_plaque", 1.0)
    b = o + np.array([0, -3.4, 0]); n.piece(balaye(np.array([m - nn * 2.6, b + np.array([9, 0, 0]), b + np.array([-9, .6, 0]), b + np.array([-14, 8, 0])]), 3.2, 8, "noir_satin", lg=1e9), None, "patere_tige", 1.0); return [n]


def tris(n): return sum(sum(len(f) - 2 for f in l["f"]) for l in n.lots)


def tous():
    S = siege(); return S + rails() + masques() + casque()


if __name__ == "__main__":
    arg = sys.argv[1:]; finitions(); N = tous()
    if "volumes" in arg:
        class Rien(dict):
            def __missing__(s, k): return (np.eye(2) * .0005, np.zeros(2))
        UV = Rien()
    elif "relit" in arg: import rangement; UV = rangement.relit()      # meme rangement : la peinture reste valable
    else: import rangement; UV = rangement.range_tout(N)
    J = NN.ecrit(N, UV, T + "noeuds"); tot = 0
    for n in N: k = tris(n); c = len(getattr(n, "cotes", (1, -1))); tot += c * k; print("%-22s %5d x%d" % (n.nom, k, c))
    print("TOTAL", tot, "triangles")
