# -*- coding: utf-8 -*-
"""Résultats des bancs, lus dans essai/bancs/*.json."""
import collections, json, os


def bancs(ici, ordre):
    """[(banc, contrôles, fautes)] et la liste de ceux qui ont essayé une version plus ancienne que la dernière"""
    L = [json.load(open(ici + "essai/bancs/%s.json" % b, encoding="utf-8")) for b in ordre if os.path.exists(ici + "essai/bancs/%s.json" % b)]
    if not L: return [], []
    der = max(L, key=lambda r: os.path.getmtime(ici + "essai/bancs/%s.json" % r["banc"]))["empreinte"]; return [(r["banc"], r["verifications"], r["fautes"] + r["machine"]) for r in L], [r["banc"] for r in L if r["empreinte"] != der]
