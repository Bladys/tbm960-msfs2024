# -*- coding: utf-8 -*-
"""suite de la temperature de turbine dans un essai : python suite_itt.py <csv> <pas en s> [debut de phase, ...]"""
import csv, sys
L = [l for l in open(sys.argv[1], encoding="utf-8-sig") if not l.startswith("#")]; pas = float(sys.argv[2]); ph = sys.argv[3:]; d, prec, der = None, -99, None
for r in csv.DictReader(L):
    t = float(r["t"]); f = lambda k: float(r[k])
    if r["phase"] != d: d, t0, prec, der = r["phase"], t, -99, None
    if ph and not any(d.startswith(x) for x in ph): continue
    if t - t0 - prec >= pas:
        i = f("itt"); print("   %-22s t %5.1f  ng %5.1f  debit %4.0f  itt %6.1f %s  couple %5.1f  np %5.0f  tas %4.0f  alt %6.0f  air %5.1f" % (d[:22], t - t0, f("ng"), f("debit"), i, "      " if der is None else "%+5.2f/s" % ((i - der) / (t - t0 - prec)), f("couple") / 24.42, f("np"), f("tas"), f("alt"), f("temp"))); prec, der = t - t0, i
