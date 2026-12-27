# -*- coding: utf-8 -*-
"""ajoute a Essais.cs : etalonnage des sens de commande, et sens appliques partout"""
f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
change("thC, couple; static bool", "thC; static bool")
change("""        if (tientPal) Evt("AXIS_RUDDER_SET", A(-pal));
        if (tientManche) { Evt("AXIS_ELEVATOR_SET", A(-tan)); Evt("AXIS_AILERONS_SET", A(-rol)); }""", """        if (tientPal) Evt("AXIS_RUDDER_SET", A(-pal * sPal));
        if (tientManche) { Evt("AXIS_ELEVATOR_SET", A(-tan * sTan)); Evt("AXIS_AILERONS_SET", A(-rol * sRol)); }""")
change("    static void Commandes()\n", "    static double sPal = 1, sTan = 1, sRol = 1;      // -1 si le jeu prend la commande dans l'autre sens\n\n    static void Commandes()\n")
change("    static bool Sol()\n    {", """    static bool Etalonne()
    {   // ce que chaque commande fait bouger, freins serres, puis sens du palonnier en roulant
        if (!Depart()) return false; tientManche = true; string[] q = { "palonnier", "gouv_dir", "roue_av", "manche_y", "prof", "manche_x", "ail", "frein_g", "frein_d", "manette", "couple_pct", "frein_parc" };
        Action<string> dit = delegate(string n) { StringBuilder l = new StringBuilder("  " + n.PadRight(24)); foreach (string v in q) l.Append(v + "=" + S(v).ToString("G4", C) + "  "); Console.WriteLine(l); };
        fg = fd = 1; if (!Pendant("neutre", 2, null)) return false; dit("neutre"); pal = .6; if (!Pendant("palonnier +", 1.5, null)) return false; dit("palonnier + .6"); pal = 0; tan = .5; if (!Pendant("tangage +", 1.5, null)) return false; dit("tangage + .5"); tan = 0; rol = .5; if (!Pendant("roulis +", 1.5, null)) return false; dit("roulis + .5");
        rol = 0; fg = 1; fd = 0; if (!Pendant("frein gauche seul", 1.5, null)) return false; dit("frein gauche seul"); fd = 1; gaz = .15; if (!Pendant("manette .15", 2.5, null)) return false; dit("manette .15"); gaz = 0;
        if (!Jusque("avance", 25, delegate { fg = fd = 0; gaz = .22; pal = 0; }, delegate { return S("vsol") > 7; })) return false; double c0 = S("cap"); pal = .5; if (!Pendant("palonnier + en roulant", 1.5, delegate { gaz = .1; })) return false; double d = Ecart(S("cap"), c0); Console.WriteLine("  cap {0:+0.0;-0.0} degres pour palonnier + .5 : {1}", d, Math.Abs(d) < .5 ? "pas d'effet net" : d > 0 ? "sens juste (droite)" : "sens inverse"); pal = 0;
        return Jusque("arret", 20, delegate { gaz = 0; fg = fd = .5; }, delegate { return S("vsol") < .2; }) && Retour();
    }

    static bool Sol()
    {""")
change('bool bien = prog == "sol" ? Sol()', 'if (Opt("spal", 1) < 0) sPal = -1; if (Opt("stan", 1) < 0) sTan = -1; if (Opt("srol", 1) < 0) sRol = -1;\n        bool bien = prog == "etalonne" ? Etalonne() : prog == "sol" ? Sol()')
change("programmes : lire, commande, sol,", "programmes : lire, commande, etalonne, sol,")
open(f, "w", encoding="utf-8").write(t)
