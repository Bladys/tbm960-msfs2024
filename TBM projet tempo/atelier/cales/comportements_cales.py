# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 des cales de roue.

L'etat est celui du simulateur : (A:COVER ON:0, Bool), 1 = cales en place [D] page Aircraft Miscellaneous Variables. C'est lui qui retient l'avion, sans rien declarer de plus [D] page Preflight, et c'est lui que
manient la commande « Quick Preflight », la fenetre de mise au point « Covers And Chocks » et l'inspection a pied. Un seul etat pour les trois roues : les trois jeux se posent et se retirent ensemble.
Clic sur une cale : les cales s'en vont. Clic au pied d'une roue sans cale, avion arrete au sol : elles reviennent. La variable s'ecrit directement (permis de partout depuis la mise a jour 4 du simulateur, sauf pour poser
en vol) ; l'evenement COVER_SET est envoye en plus, dans l'ordre etat puis numero [D] Helpers.xml du SDK. Ecrit d'apres la documentation, a essayer dans le simulateur."""

import comportements as C      # C.REGLAGES : sans ces reglages communs, le compilateur refuse les gabarits de clic

ROUE = {"TBM960_CALES_AVANT": (0, "AVANT"), "TBM960_CALES_GAUCHE": (1, "GAUCHE"), "TBM960_CALES_DROITE": (2, "DROITE")}       # numero du train dans GEAR POSITION : 0 avant, 1 gauche, 2 droit [D] Landing.xml
EN_PLACE = "(A:COVER ON:0, Bool) (A:SIM ON GROUND, Bool) and (A:GEAR POSITION:%d, percent) 99 &gt; and"                       # jamais visibles en vol ni train rentre
A_POSER = "(A:COVER ON:0, Bool) ! (A:SIM ON GROUND, Bool) and (A:GROUND VELOCITY, knots) 0.5 &lt; and"


# titre d'infobulle en texte libre : ecriture donnee par Asobo, devsupport 14125 ; TOOLTIPS_TITLE_ID n'accepte qu'un identifiant de traduction
INFOBULLE = "\t\t\t\t<SaveParameters ID=\"Interaction_Parameters\">\n\t\t\t\t\t<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>\n\t\t\t\t\t<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>\n\t\t\t\t</SaveParameters>\n"


def gabarit(nom, **q): return "\t\t\t<UseTemplate Name=\"%s\">\n%s\t\t\t</UseTemplate>\n" % (nom, "".join(INFOBULLE % x.replace("'", "’") if k == "TITRE" else "\t\t\t\t<%s>%s</%s>\n" % (k, x, k) if x is not None else "\t\t\t\t<%s/>\n" % k for k, x in q.items()))


def visible(noeud, code): return gabarit("ASOBO_GT_Component_Visibility_Template", NODE_ID=noeud, COMPONENT_ID="VISIBILITE_" + noeud, VISIBILITY_CODE=code)


def clic(zone, ie, code, titre, montre=None):
    q = dict(IN_BASE_NAME=zone, IE_NAME=ie, ON_EVENT=code, TITRE=titre, IE_TOOLTIP_DESCRIPTION_ID="@TT_Package.ACTION.TOGGLE", NO_TOOLTIP_VALUE=None)
    if montre: q["MOUSERECT_HIGHLIGHT_NODE_ID"] = montre
    return gabarit("ASOBO_CT_Simple_Interaction_Template", **q)


def texte(modele, noeuds, anims):
    k, nom = ROUE[modele]; M = "CALES_DE_ROUE_MESH"; assert M in noeuds, noeuds; T = C.REGLAGES + "\t\t<!-- Cales montrées avion au sol, train sorti, quand l'état « cales » du simulateur est à 1 ; zones de clic invisibles pour les retirer et les remettre -->\n\t\t<Component ID=\"CALES_%s\">\n" % nom
    T += visible(M, EN_PLACE % k) + visible("CALES_RETIRER", EN_PLACE % k) + visible("CALES_POSER", A_POSER)
    T += clic("CALES_RETIRER", "CALES_%s_RETIRER" % nom, "0 (&gt;A:COVER ON:0, Bool) 0 0 (&gt;K:2:COVER_SET)", "Cales de roue : retirer", M) + clic("CALES_POSER", "CALES_%s_POSER" % nom, "1 (&gt;A:COVER ON:0, Bool) 1 0 (&gt;K:2:COVER_SET)", "Cales de roue : poser")
    if k == 0: T += "\t\t\t<!-- Sécurité : en vol, l'état repasse à 0 ; le seuil de vitesse évite un faux retrait pendant le chargement -->\n" + gabarit("ASOBO_Update_Template", UPDATE_FREQUENCY="1", UPDATE_CODE="(A:SIM ON GROUND, Bool) ! (A:AIRSPEED TRUE, knots) 40 &gt; and (A:COVER ON:0, Bool) and if{ 0 (&gt;A:COVER ON:0, Bool) }")
    return T + "\t\t</Component>\n"


if __name__ == "__main__":
    import re, xml.dom.minidom as X, rpn
    for m, (k, nom) in ROUE.items():
        t = texte(m, {"CALES_DE_ROUE_MESH"}, set()); X.parseString("<a>%s</a>" % t); codes = dict(zip(re.findall(r"<NODE_ID>(.*?)</NODE_ID>", t), re.findall(r"<VISIBILITY_CODE>(.*?)</VISIBILITY_CODE>", t))); D = lambda c: c.replace("&gt;", ">").replace("&lt;", "<"); ev = [D(c) for c in re.findall(r"<ON_EVENT>(.*?)</ON_EVENT>", t)]
        for sol, train, v, cale, att in ((1, 100, 0, 1, (1, 1, 0)), (1, 100, 0, 0, (0, 0, 1)), (1, 100, 8, 0, (0, 0, 0)), (0, 100, 90, 1, (0, 0, 0)), (0, 0, 200, 1, (0, 0, 0)), (1, 60, 0, 1, (0, 0, 0))):
            S = {"A:COVER ON:0": cale, "A:SIM ON GROUND": sol, "A:GEAR POSITION:%d" % k: train, "A:GROUND VELOCITY": v}; R = tuple(int(bool(rpn.Rpn(dict(S)).execute(D(codes[n]))[-1])) for n in ("CALES_DE_ROUE_MESH", "CALES_RETIRER", "CALES_POSER")); assert R == att, (m, S, R, att)
        for c, w in zip(ev, (0, 1)): r = rpn.Rpn({}); r.execute(c); assert r.v.get("A:COVER ON:0") == w, (c, r.v)
        print(m, "XML correct,", t.count("<UseTemplate"), "gabarits, six situations justes, deux clics justes ;", r.k)
