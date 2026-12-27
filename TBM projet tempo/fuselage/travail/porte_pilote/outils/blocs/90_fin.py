# ================================================================== assemblage
def pieces():
    L = []; q = os.environ.get("PP"); q = q.split(",") if q else None; DECORS[:], LIGNES[:], FEUX[:] = [], [], []
    for nom, f in (("tole", porte_tole), ("tole", caisson), ("cadre", cadre), ("cadre", habillage), ("cadre", seuil), ("charnieres", charnieres), ("poignee", poignee), ("phare", phare), ("leviers", levier_int),
                   ("haut", lambda: garnitures(("haut",))), ("bas", lambda: garnitures(("bas",))), ("acc", lambda: garnitures(("acc",))), ("details", details_porte), ("cadre", details_cadre), ("bas", etiquettes)):
        if q is None or nom in q: L += f()
    return L
