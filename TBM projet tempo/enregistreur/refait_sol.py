# -*- coding: utf-8 -*-
"""Essais.cs : allure tenue au frein, virages a cinq vitesses, essai des ailerons au roulage"""
import re
f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
change('Evt("AXIS_LEFT_BRAKE_SET", A(2 * fg - 1)); Evt("AXIS_RIGHT_BRAKE_SET", A(2 * fd - 1));', 'Evt("AXIS_LEFT_BRAKE_SET", A(2 * Courbe(fg) - 1)); Evt("AXIS_RIGHT_BRAKE_SET", A(2 * Courbe(fd) - 1));')
change("    static void Place(", "    static double Courbe(double p) { return p <= 0 ? 0 : p >= 1 ? 1 : Math.Pow(p, 1 / 1.8); }      // le jeu adoucit l'axe des freins : 0,35 y donne 0,16 ; on demande la position voulue\n\n    static void Place(")
a = t.index("    static void Allure(double kt)"); b = t.index("    static bool Arrete("); t = t[:a] + """    static double iFrein, gazR, tA;
    static void Allure(double kt)
    {   // moteur au ralenti (un peu plus s'il ne suffit pas), vitesse tenue aux freins : la turbine est trop lente pour ca
        double e = S("vsol") - kt, d = S("t") - tA; tA = S("t"); if (d < 0 || d > .5) { d = 0; iFrein = 0; gazR = Opt("gazroul", 0); }
        if (e < -1.2 && S("az") < .5) gazR = Math.Min(.4, gazR + .03 * d); else if (e > .5) gazR = Math.Max(0, gazR - .05 * d); gaz = gazR; iFrein = e > -1 ? Math.Max(0, Math.Min(.5, iFrein + .06 * e * d)) : 0; fg = fd = Math.Max(0, Math.Min(.7, .12 * e + iFrein));
    }
""" + t[b:]
a = t.index("        // 1. ralenti, freins laches"); b = t.index("    static bool Frein()"); t = t[:a] + """        // 1. ralenti, freins laches
        if (!Pendant("ralenti freins laches", 16, delegate { fg = fd = 0; gaz = 0; ToutDroit(); }) || !Arrete(20, .5)) return false;
        // 2. palonnier a fond a plusieurs vitesses ; au-dela de 12 kt, un S court pour rester sur la piste
        foreach (double[] e in new double[][] { new double[] { 5, 9, 1 }, new double[] { 10, 6, 1 }, new double[] { 10, 6, -1 }, new double[] { 15, 1.8, 1 }, new double[] { 20, 1.7, 1 }, new double[] { 30, 1.5, 1 } })
        {
            double v = e[0], s_ = e[2]; string q = v + (s_ > 0 ? " droite" : " gauche"); if (!Retour()) return false; O["gazmax"] = .5; bool vite = v > 12;
            if (!Jusque("allure " + v, 40, delegate { if (S("vsol") < v - 1) { gaz = v > 18 ? .5 : 0; fg = fd = 0; } else Allure(v); ToutDroit(); }, delegate { return S("vsol") > v - .3; }) || !Pendant("stable " + v, 2.5, delegate { Allure(v); ToutDroit(); })) return false;
            if (!Pendant("virage fond " + q, e[1], delegate { Allure(v); pal = s_; })) return false;
            if (vite && (!Pendant("contre virage " + v, e[1] * 1.6, delegate { Allure(v); pal = -1; }) || !Pendant("contre virage bis " + v, e[1] * .8, delegate { Allure(v); pal = 1; }))) return false;
            if (!Pendant("sortie de virage " + q, 3, delegate { Allure(v); pal = 0; }) || !Arrete(20, .6)) return false;
        }
        // 3. a 5 kt, palonnier et frein du meme cote
        if (!Retour()) return false;
        if (!Jusque("allure 5 bis", 30, delegate { fg = fd = 0; Allure(5); ToutDroit(); }, delegate { return S("vsol") > 4.8; }) || !Pendant("virage serre droite", 12, delegate { Allure(5); fg = 0; fd = .5; pal = 1; }) || !Arrete(15, .6)) return false;
        // 4. a 30 kt, manche a fond a droite 2,5 s, palonnier au neutre : l'avion doit rester sur son cap
        if (!Retour()) return false;
        if (!Jusque("allure 32", 40, delegate { fg = fd = 0; gaz = S("vsol") < 26 ? .5 : 0; ToutDroit(); }, delegate { return S("vsol") > 32; }) || !Pendant("avant ailerons", 1, delegate { gaz = 0; fg = fd = 0; ToutDroit(); })) return false; tientManche = true; tan = 0;
        bool ok = Pendant("ailerons a droite 30", 2.5, delegate { rol = 1; pal = 0; gaz = 0; }) && Pendant("ailerons neutres", 2, delegate { rol = 0; pal = 0; }); rol = 0; Commandes(); tientManche = false;
        return ok && Arrete(20, .7);
    }

""" + t[t.index("    static bool Chute()"):]
open(f, "w", encoding="utf-8").write(t)
