# corrections du module equipement : « remplace ou s'arrête »
import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
# --- sonde : 25 mm (les 42 mm de la cote commune comptaient le reflet dans la peau)
r('''# ================================================================== SONDE DE TEMPERATURE (aile gauche)
def sonde():
    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, float(o["h"]);''',
'''# ================================================================== SONDE DE TEMPERATURE (aile gauche)
H_SONDE = float(mm(25.0))                                                      # [M] F-HAHF EBACE 651, caméra calée : 15 px à 15,3 px/in ; la cote commune (42 mm) comptait aussi le reflet dans la peau brillante


def sonde():
    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, H_SONDE;''')
r('ref="[M] tige de 7,5 mm, haute de 42 mm"', 'ref="[M] F-HAHF EBACE 651 : tige de 7,5 mm, haute de 25 mm"')
# --- mise a l'air libre : posee sur la plaque de visite, 4 in de long
r('''def mise_a_l_air():
    """demi-ogive creuse, pointe vers l'avant, ouverte vers l'arrière [P] D-FBNV, F-HAHF EBACE"""
    m_ = G.MISE_A_L_AIR; af, ar = m_["a"]; L = af - ar; w, h = float(m_["l"]) / 2, float(m_["h"]); D = Decale(m_["x"], af, "b");''',
'''EVENT = dict(x=206.0, a=(-150.4, -154.4), h=1.02)                              # [M] N850BN (carte de l'intrados calée sur quatre plaques et deux purges, à .15 in près) : vissée SUR la plaque de visite de x 205,1, un peu vers le bout d'aile ; longueur 4,0 in sur N850BN et sur F-HAHF EBACE 651, hauteur 1,0 in sur EBACE 651


def mise_a_l_air():
    """demi-ogive creuse, pointe vers l'avant, ouverte vers l'arrière [M] N850BN, F-HAHF EBACE 651 ; [P] D-FBNV"""
    m_ = G.MISE_A_L_AIR; af, ar = EVENT["a"]; L = af - ar; w, h = float(m_["l"]) / 2, EVENT["h"]; D = Decale(EVENT["x"], af, "b");''')
r('for s in (.34, .84): k = float(np.interp(s, st, f)); t = .24;', 'for s in (.28, .865): k = float(np.interp(s, st, f)); t = .24;')
r('ref="[M] D-FBNV, F-HAHF", eclate=(0, -6, 0)', 'ref="[M] N850BN, F-HAHF EBACE 651 ; [P] D-FBNV", eclate=(0, -6, 0)')
# --- purges : cercles plus ronds
r('cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 20)),', 'cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 26)),')
r('(.018, .40)], 20, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .545), (.02, .49)], 16, "joint_noir")', '(.018, .40)], 26, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .545), (.02, .49)], 20, "joint_noir")')
# --- ferrure d'amarrage
i0 = s.index("def amarrage():"); i1 = s.index("def pieces():"); s = s[:i0] + '''FERRURE = dict(x=172.6, a=-163.3, l=1.50, h=1.33, trou=.39)                      # [M] place : N850BN (carte de l'intrados, à .15 in près). Forme : F-HAHF EBACE 651 (11,3 px/in) et N961PG : bout en demi-cercle, trou ROND de 20 mm, de même centre ; les photos montrent la ferrure et son reflet dans la peau, d'où les 45 mm et le trou allongé de la cote commune


def amarrage():
    """ferrure plate dans le sens de la corde, bout en demi-cercle percé d'un trou rond ; semelle mince peinte, à peine visible sous l'aile"""
    m_ = FERRURE; x, a, l, h = m_["x"], m_["a"], m_["l"], m_["h"]; D = Decale(x, a, "b"); o = PEAU.point(uv(x, a, "b"))[0]; M = F.repere(o, NA, (0, 0, 1)); Mp = M @ F.repere((0, 0, 0), (0, -1, 0), (1, 0, 0))      # plan (a, profondeur)
    q = np.linspace(0, PI, 13); C = [(-l / 2, -.25), (l / 2, -.25)] + [(l / 2 * math.cos(t), h - l / 2 + l / 2 * math.sin(t)) for t in q]; lug = F.bloc(C, -.125, .125, .035, "acier_nu", bas=.035, trous=[cercle(0, h - l / 2, m_["trou"], 20)]).T(Mp)
    emb = semelle("EQ_AMARRAGE_EMBASE", D, F.rect(2.45, 1.10, .26), d0=-.05, d1=.035, biseau=.015, maille=(1.4, 1.4)); vis = T.seme(vis_plate(.26, 10, .004, fin="vis_peinte"), D.reperes([(sx, sy) for sx in (1.00, -1.00) for sy in (.33, -.33)], .035))
    return [dict(p=lug, nom="EQ_AMARRAGE", libelle="Ferrure d'amarrage et de mise sur vérin, percée d'un trou rond", ref="[M] F-HAHF EBACE 651, N961PG, N850BN ; [E] épaisseur", eclate=(0, -7, 0), atlas="X", densite=1.2), dict(p=emb, nom="EQ_AMARRAGE_EMBASE", libelle="Semelle peinte de la ferrure d'amarrage", ref="[E] contour ; [P] N850BN : aucune semelle nue visible", eclate=(0, -4, 0), atlas="Y"),
            dict(p=garde_sens(vis), nom="EQ_AMARRAGE_VIS", libelle="Quatre vis de la ferrure d'amarrage", ref="[E]", eclate=(0, -10, 0), atlas="X", niv=1, ouvert=1)]


''' + s[i1:]
r('e("eq_amarrage", G.AMARRAGE["x"] + 1.75, G.AMARRAGE["a"], "b",', 'e("eq_amarrage", FERRURE["x"] + 1.55, FERRURE["a"], "b",')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok")
