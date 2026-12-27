"""courbes a remesurer avec des bouts imposes"""
import re, os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mes2.py"), encoding="utf-8").read(); _ns = {}; exec("CB" + _src.split("CB", 1)[1].split("\nO = {}")[0], _ns); CB = _ns["CB"]
def liste(R):
    g = lambda n, dx=0, dy=0, ds=0: (R[n][0] + dx, R[n][1] + dy, R[n][2] + ds); L = {}
    L["tube_haut"] = (CB["tube_haut"][0], [g("bride_rouge"), (10.5, 9.9, 42.5), (12.8, 9.6, 39.5), (14.2, 8.8, 37), g("coll_sup")], g("bride_rouge"), g("coll_sup", .4))
    L["coude_u"] = (CB["coude_u"][0], [(17.45, 2.0, 34.8), (17.6, .4, 34.5), g("u_bas"), (17.6, -1.2, 38.0), (17.2, .1, 41)], (17.45, 1.7, 34.75), (17.1, .1, 41.0))
    L["gros_tube"] = (CB["gros_tube"][0], [g("collier_v"), (21.1, 5.1, 60.4), (20.6, 5.45, 62.0), (19.3, 5.55, 63.2), g("coupelle")], g("collier_v"), (17.3, 5.52, 63.9))
    L["venturi"] = (CB["venturi"][0], [(18.6, 2.75, 50.7), (19.5, 3.4, 53.2), (20.3, 4.05, 55.8), g("collier_v")], (18.6, 2.75, 50.7), g("collier_v"))
    c = dict(CB["bras_bas"][0]); c["906"] = c["906"] + [(690, 965), (855, 895)]; c["873"] = c["873"] + [(470, 745), (548, 715)]; c["874"] = c["874"] + [(550, 945), (650, 885)]; c["877"] = c["877"] + [(365, 1020)]
    L["bras_bas"] = (c, [g("blanc_bas_av"), g("ruban_bas"), (17.4, 5.0, 57.1), g("collier_875"), (20.9, 9.2, 66.5)], None, None)
    L["gaine_rouge"] = (CB["gaine_rouge"][0], [(14.0, -6, 38.5), g("sous_vanne_rouge"), (15.2, 1.5, 44.5), (14.6, 4.4, 46.6), (13.8, 6.8, 48.8), (12.6, 8.6, 51.0), (10.6, 10.0, 53.4)], None, (10.6, 10.0, 53.4))
    L["gaine_noire"] = (CB["gaine_noire"][0], [g("gaine_b"), (15.6, 1.9, 34.5), (14.8, 1.2, 38), (14.4, 1.8, 41.5), (14.2, 3.4, 45), (14.1, 4.4, 49), (13.6, 4.7, 53)], g("gaine_b"), (13.6, 4.7, 53.0))
    L["branche_basse"] = (CB["branche_basse"][0], [(18.6, -.3, 50.4), g("soufflet"), g("tube_desc"), g("coude_bas2"), g("coude_bas"), g("manchon_bas"), g("coll_clapet"), g("clapet2"), g("tube_monte1"), g("tube_monte2"), (17.6, -.5, 37.2)], (18.6, -.3, 50.4), None)
    L["jambe_verte"] = (CB["jambe_verte"][0], [(18.6, -.8, 51.6), g("collier_vert"), (18.0, -8.2, 50.6), (17.8, -10.7, 50.2)], None, None)
    L["ligne_inox"] = CB["ligne_inox"] + (None, None)
    L["faisceau_vert"] = CB["faisceau_vert"] + (None, None)
    L["verticale_av"] = (CB["verticale_av"][0], [(19.6, 7.4, 66.6), g("lien_vert"), g("coll_noir_vert"), (21.4, 1.9, 66.8)], None, None)
    L["verticale_ar"] = (CB["verticale_ar"][0], [(19.7, 7.4, 68.0), (20.9, 5.6, 68.1), (21.3, 3.7, 68.1), (21.4, 1.9, 68.1)], None, None)
    L["bord_boite"] = (CB["bord_boite"][0], [g("coin_boite"), (22.9, 1.5, 59.5), (22.8, 1.5, 63.5), g("boite_ar_haut", .6)], g("coin_boite"), None)
    return L
