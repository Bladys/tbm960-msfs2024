# -*- coding: utf-8 -*-
"""Listes de pieces par nom : exportateur, cuisson, controle des trous, visionneuse."""


def modifie(nom, paires):
    S = open("src0/" + nom, encoding="utf-8").read()
    for a, b in paires:
        if S.count(a) != 1:
            raise SystemExit("%s : motif trouve %d fois : %s" % (nom, S.count(a), a[:90]))
        S = S.replace(a, b)
    open("src/" + nom, "w", encoding="utf-8", newline="\n").write(S); print(nom, "ecrit", len(S))


modifie("exporter_moteur.py", [
    ('CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR".split()', 'CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR".split()'),
    ('not nom.startswith(("VIS_", "ECHAPP", "LEVRE", "COL_PRISE", "BRIDE", "JONC", "DRAINS"))', 'not nom.startswith(("VIS_", "ECHAPP", "LEVRE", "COL_PRISE", "BRIDE", "JONC", "DRAINS", "OUIES_VENTRE", "GOULOTTE_VENTRE"))')])
modifie("verifier_trous.py", [('CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR ARBRE_HELICE".split()', 'CONDUIT_ADMISSION CONDUIT_BRIDES VOLETS_SEPARATEUR SORTIES_SEPARATEUR ARBRE_HELICE".split()')])
modifie("visionneur_donnees.py", [('"CONDUIT_BRIDES", "VOLETS_SEPARATEUR", "DEGIVRAGE_LEVRE"}', '"CONDUIT_BRIDES", "VOLETS_SEPARATEUR", "SORTIES_SEPARATEUR", "DEGIVRAGE_LEVRE"}'),
                                  ('p["n"] != "DRAINS" and not p["n"].startswith("VIS_")', 'p["n"] not in ("DRAINS", "GOULOTTE_VENTRE", "OUIES_VENTRE") and not p["n"].startswith("VIS_")')])
modifie("cuire_moteur.py", [('o.name not in ("CONDUIT_ADMISSION", "TUYERE_ADMISSION", "CONDUIT_ECHAPPEMENT")', 'o.name not in ("CONDUIT_ADMISSION", "TUYERE_ADMISSION", "CONDUIT_ECHAPPEMENT", "SORTIES_SEPARATEUR")')])
