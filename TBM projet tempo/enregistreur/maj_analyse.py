f = "analyse_sol.py"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
change('100 * x if q in ("cg", "c0", "c1", "c2") else x)', '100 * x if q in ("c0", "c1", "c2") else x)')
change("""                m = t > .6 * t[-1]; q = nom.replace("virage fond 10", "virage palonnier a fond, 10 kt,").replace("virage serre", "virage serre avec un frein,"); vv""", """                m = t > .6 * t[-1]; q = nom.replace("virage fond", "palonnier a fond, kt :").replace("virage serre", "palonnier et frein, 5 kt,"); vv""")
change("""note(q, "glisse laterale ft/s", med(s["vx"][m]));""", """note(q, "glisse laterale ft/s (+ = vers l'interieur)", med(s["vx"][m]) * (1 if med(r[m]) > 0 else -1)); note(q, "roue avant braquee en s", float(t[np.argmax(np.abs(s["roue_av"]) > .9 * np.nanmax(np.abs(s["roue_av"])))]));""")
change("""            elif nom.startswith("demi palonnier")""", """            elif nom.startswith("contre virage bis"): pass
            elif nom.startswith("contre virage"):
                note(nom, "taux de virage maxi deg/s", float(np.nanmax(np.abs(r)))); note(nom, "roulis maxi deg", float(np.nanmax(np.abs(s["roulis"])))); note(nom, "glisse laterale maxi ft/s", float(np.nanmax(np.abs(s["vx"])))); note(nom, "acceleration laterale maxi g", float(np.nanmax(np.abs(v * KT * np.radians(r)))) / G)
            elif nom.startswith("ailerons a droite"):
                c = np.unwrap(s["cap"], period=360); note(nom, "vitesse kt", med(v)); note(nom, "cap change de deg (+ = droite)", float(c[-1] - c[0])); note(nom, "glisse laterale maxi ft/s", float(np.nanmax(np.abs(s["vx"])))); note(nom, "roulis deg (+ = gauche)", float(s["roulis"][-1] - s["roulis"][0]))
            elif nom.startswith("demi palonnier")""")
open(f, "w", encoding="utf-8").write(t); compile(t, f, "exec"); print("analyse a jour")
