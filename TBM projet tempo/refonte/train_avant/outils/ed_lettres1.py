import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("cuire_train.py", [
('Les etiquettes et les textes (ETIQUETTE_*, PHARE_MARQUAGE) recoivent l\'ombre des pieces mais n\'en font aucune : poses a un quart de millimetre, ils laissaient autour d\'eux un cadre\nde lignes claires sur la peinture."""',
 'Les etiquettes et les textes (ETIQUETTE_*, PHARE_MARQUAGE) recoivent l\'ombre des pieces mais n\'en font aucune : poses a un quart de millimetre, ils laissaient autour d\'eux un cadre\nde lignes claires sur la peinture. De meme les grandes lettres et les barbes du pneu : elles disparaissent au premier niveau allege, leur ombre restait en lettres noires (constat 25)."""'),
('def marque(o): return o.name.startswith("ETIQUETTE_") or o.name == "PHARE_MARQUAGE"', 'def marque(o): return o.name.startswith("ETIQUETTE_") or o.name in ("PHARE_MARQUAGE", "ROUE_LETTRES_PNEU", "ROUE_BARBES")'),
])
edite("peindre_train.py", [
('import patine as PA\n', 'import patine as PA\nimport pieces_train_lettres as PL\n'),
('\n    def compose(teinte):\n', '''
    if nom == "roue":                                    # inscriptions de la jante et du flanc, repere rouge de glissement : dans la planche, donc a tous les niveaux [constat 25]
        p_ = np.load(os.path.join(T, nom + "_position.npy"))[::-1]; vd_ = p_.min(2) < -99; t_ = time.time(); r_ = PL.grave(np.stack([p_[..., 0], p_[..., 2], -p_[..., 1]], -1), num, ORDRE, nor, c0, orm0, K, vd_); print("   inscriptions : %d pixels de relief, %d de peinture rouge, %.0f s" % (*r_, time.time() - t_), flush=True); del p_

    def compose(teinte):
'''),
('ecris(nor, sortie, "NORM", SORTIE, fond if L == "S" else None)', 'ecris(nor, sortie, "NORM", SORTIE, fond if L in "SR" else None)'),
])
edite("pieces_train_corps.py", [
('def marque_bras(): return relief("SU4624 22553-000-00", 1.72, .105, lambda x, y, z: (X_BRAS + z, 17.95 - x, -3.14 - y), .024, .016)\n\n\n', ''),
('        d(marque_bras(), "CORPS_MARQUE_BRAS", "Référence en relief du bras arrière", "[C]", _ecl(Z=-5), niv=1, ouvert=1),                       # meme raison\n', ''),
])
