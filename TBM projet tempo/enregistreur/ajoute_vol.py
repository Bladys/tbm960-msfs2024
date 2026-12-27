# -*- coding: utf-8 -*-
"""ajoute a Essais.cs : test de chute au sol, pilotage en vol et programme d'essais en vol"""
import os
f = "Essais.cs"; t = open(f, encoding="utf-8").read()
def change(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
change("""    static bool Frein()
    {""", """    static bool Chute()
    {   // lache de 18 cm, moteur au ralenti : l'avion rebondit sur ses amortisseurs, on note leur frequence et leur amortissement
        if (!Depart() || !Retour()) return false; double z = S("alt"), tg = S("tangage"), rl = S("roulis");
        foreach (double pied in new double[] { .3, .6 })
        {
            Place(lat0, lon0, z + pied, tg, rl, cap0, false, 0); if (!Pendant("chute " + pied.ToString(C) + " ft", 6, delegate { gaz = 0; fg = fd = 0; pal = 0; })) return false;
            Place(lat0, lon0, z, tg, rl + (pied > .5 ? 0 : 3), cap0, false, 0); if (!Pendant("lache de travers " + pied.ToString(C), 5, delegate { gaz = 0; fg = fd = 1; pal = 0; })) return false;
        }
        return Retour();
    }

    // ---- pilotage en vol : tan + = cabrer, rol + = droite, pal + = droite
    static double iTheta, iVit, iVz, iBeta, vPrec, dV, tPrec, thC, couple; static bool libreTan, libreRol, librePal;
    static double Theta() { return -S("tangage"); }
    static double Gite() { return -S("roulis"); }
    static double Lim(double v, double a, double b) { return Math.Max(a, Math.Min(b, v)); }
    static double Dt() { double d = S("t") - tPrec; return d > 0 && d < .5 ? d : 0; }
    static void Remet() { iTheta = iVit = iVz = iBeta = dV = 0; vPrec = S("ias"); tPrec = S("t"); thC = Theta(); }
    static void Assiette(double but)
    {
        double e = Lim(but - Theta(), -12, 12), k = Lim(Math.Pow(130 / Math.Max(50, S("ias")), 2), .2, 3); iTheta = Lim(iTheta + .035 * k * e * Dt(), -1, 1); if (!libreTan) tan = Lim(.055 * k * e + .045 * k * S("q") + iTheta, -1, 1);
    }
    static void Ailes(double gite)
    {
        double k = Lim(Math.Pow(130 / Math.Max(50, S("ias")), 2), .2, 2.5); if (!libreRol) rol = Lim(.02 * k * Lim(gite - Gite(), -25, 25) + .012 * k * S("p"), -1, 1);
        double b = Math.Atan2(S("vx"), Math.Max(30, S("vz"))) * 180 / Math.PI; iBeta = Lim(iBeta + .04 * b * Dt(), -.8, .8); if (!librePal) pal = Lim(.08 * b + iBeta, -1, 1);
    }
    static void Vitesse(double kt) { double e = S("ias") - kt; iVit = Lim(iVit + .035 * e * Dt(), -12, 12); thC = Lim(thC, -20, 25); Assiette(Lim(thC0 + .35 * e + 1.6 * dV + iVit, -20, 25)); }
    static double thC0, h0;
    static void Palier(double h) { double vz = Lim(5 * (h - S("alt")), -1200, 1200), e = vz - S("vario"), u = Math.Max(60, S("tas")) * 1.7685; iVz = Lim(iVz + .35 * e / u * Dt(), -15, 20); Assiette(Lim(thC0 + 1.0 * e / u + iVz, -15, 22)); }      // u : pieds par minute pour un degre de pente
    static void Moteur(double pct) { gaz = Lim(gaz + .004 * Lim(pct - S("couple_pct"), -25, 25) * Dt() * 10, 0, 1); }
    static void Tient() { double d = Dt(); if (d > 0) { dV += (Lim((S("ias") - vPrec) / d, -20, 20) - dV) * Math.Min(1, d / .6); vPrec = S("ias"); } tPrec = S("t"); }
    static bool EnVol(string nom, double duree, Pas a, Fin fin) { return Jusque(nom, duree, delegate(double q) { a(q); Tient(); }, fin); }

    static bool Lance(double alt, double kt, int volets, int train, double gazDebut)
    {   // place l'avion en l'air, ailes a plat, et le laisse se stabiliser
        phase = "place"; Evt("GEAR_SET", train); Evt("FLAPS_SET", volets == 0 ? 0 : volets == 1 ? 8192 : 16383); gaz = gazDebut; tan = rol = pal = 0; double tg = Opt("assiette", -2.5);
        Place(lat0, lon0, alt, tg, 0, cap0, false, (uint)Math.Round(kt)); if (!Pendant("place", .3, null)) return false; Remet(); thC0 = 2.5; h0 = alt; return true;
    }

    static bool Vol()
    {
        if (!Depart()) return false; tientManche = true; fg = fd = 0; double H = Opt("altitude", 5000), sol = S("alt"); if (H < sol + 3000) H = sol + 3000; bool court = Opt("court", 0) > 0;
        // 1. pleine puissance en palier : exces de puissance a toutes les vitesses
        if (!Lance(H, 115, 0, 0, .7) || !EnVol("acceleration palier", 100, delegate { Moteur(100); Palier(H); Ailes(0); }, delegate { return S("ias") > Opt("vmax", 255) || (S("vsol") > 180 && Math.Abs(dV) < .06); })) return false;
        // 2. ralenti en palier jusqu'a 110 kt : trainee
        if (!EnVol("ralentissement palier", 130, delegate { gaz = 0; Palier(H); Ailes(0); }, delegate { return S("ias") < 108; })) return false;
        // 3. montee a 124 kt, couple 100 %
        if (!Lance(H - 1000, 124, 0, 0, .8) || !EnVol("montee 124", 50, delegate { Moteur(100); Vitesse(124); Ailes(0); }, null)) return false;
        // 4. plane au ralenti a 120 kt
        if (!EnVol("plane ralenti 120", 45, delegate { gaz = 0; Vitesse(120); Ailes(0); }, null)) return false;
        // 5. paliers lents : couple pour tenir 120, 150, 200 kt
        foreach (double v in court ? new double[] { 150 } : new double[] { 120, 150, 200 })
        { double v_ = v; if (!Lance(H, v, 0, 0, .3) || !EnVol("palier " + v, 45, delegate { Moteur(Lim(25 + 2.2 * (v_ - S("ias")) - 6 * dV + iVit, 0, 100)); iVit = Lim(iVit + .25 * (v_ - S("ias")) * Dt(), -30, 75); Palier(H); Ailes(0); }, null)) return false; }
        // 6. decrochages : ralenti, 1 kt/s environ, trois configurations
        foreach (int c in new int[] { 0, 1, 2 })
        {
            string n = c == 0 ? "lisse" : c == 1 ? "decollage" : "atterrissage"; if (!Lance(H, c == 0 ? 105 : c == 1 ? 98 : 88, c, c == 2 ? 1 : 0, .12) || !EnVol("prepare " + n, 9, delegate { gaz = .06; Palier(H); Ailes(0); }, null)) return false; double bas = 0, tt = 0;
            if (!EnVol("decrochage " + n, 60, delegate(double q) { gaz = 0; tt = q; bas = S("alt"); if (q < 1) thC = Theta(); double e = -1.0 - dV; thC = Lim(thC + (.45 * e) * Dt() * 1.0 + .35 * Dt(), -5, 28); Assiette(thC); Ailes(0); }, delegate { return S("ias") < 35 || S("alt") < H - 900 || (tt > 8 && S("vario") < -1500) || (tt > 6 && S("ias") > 125); })) return false;
            if (!EnVol("reprise " + n, 6, delegate { gaz = .5; tan = -.25; libreTan = true; Ailes(0); }, null)) return false; libreTan = false;
        }
        // 7. roulis : manche a fond de -40 a +40 degres
        foreach (double v in new double[] { 170, 90 })
        {
            int c = v < 100 ? 2 : 0; if (!Lance(H, v, c, c == 2 ? 1 : 0, .35) || !EnVol("gite gauche " + v, 7, delegate { Moteur(c == 2 ? 35 : 42); Palier(H); Ailes(-40); }, null)) return false; libreRol = true;
            bool suite = EnVol("roulis droite " + v, 6, delegate { rol = 1; Moteur(c == 2 ? 35 : 42); Assiette(thC0 + 1); Ailes(0); }, delegate { return Gite() > 45; }); libreRol = false; if (!suite) return false;
        }
        // 8. impulsions a 170 kt : tangage puis lacet, commandes ensuite au neutre
        if (!Lance(H, 170, 0, 0, .42) || !EnVol("stable 170", 12, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; double te = tan, re = rol, pe = pal; libreTan = true;
        bool ok = EnVol("impulsion tangage", .6, delegate { tan = te + .18; Moteur(43); Ailes(0); }, null) && EnVol("reponse tangage", 6, delegate { tan = te; Moteur(43); Ailes(0); }, null); libreTan = false; if (!ok) return false;
        if (!EnVol("stable 170 bis", 10, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; pe = pal; re = rol; librePal = libreRol = true;
        ok = EnVol("impulsion lacet", .8, delegate { pal = pe + .5; rol = re; Moteur(43); Palier(H); }, null) && EnVol("reponse lacet", 12, delegate { pal = pe; rol = re; Moteur(43); Palier(H); }, null); librePal = libreRol = false; if (!ok) return false;
        // 9. gros phugoide : manche fixe, 70 s
        if (!court) { if (!Lance(H, 170, 0, 0, .42) || !EnVol("stable phugoide", 14, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; te = tan; double g0 = gaz; libreTan = true; ok = EnVol("impulsion phugoide", 2.5, delegate { tan = te + .1; gaz = g0; Ailes(0); }, null) && EnVol("phugoide", 75, delegate { tan = te; gaz = g0; Ailes(0); }, delegate { return S("ias") > 255 || S("ias") < 80; }); libreTan = false; if (!ok) return false; }
        // 10. trainee du train et des volets : ralentissement au ralenti
        foreach (int c in new int[] { 3, 1, 2 })
        { string n = c == 3 ? "train seul" : c == 1 ? "volets decollage" : "train et volets atterrissage"; double v = c == 2 ? 118 : 145; if (!Lance(H, v, c == 3 ? 0 : c, c == 1 ? 0 : 1, .25) || !EnVol("sortie " + n, 13, delegate { Moteur(c == 1 ? 35 : 48); Palier(H); Ailes(0); }, null) || !EnVol("ralentissement " + n, 40, delegate { gaz = 0; Palier(H); Ailes(0); }, delegate { return S("ias") < 88; })) return false; }
        Evt("GEAR_SET", 1); Evt("FLAPS_SET", 0); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; });
    }

    static bool Decollage()
    {   // volets decollage, pleine puissance freins serres, lacher, rotation a VR, passage des 50 ft
        if (!Depart() || !Retour()) return false; tientManche = true; Evt("FLAPS_SET", 8192); double vr = Opt("vr", 85), z = S("alt"); Remet();
        if (!Pendant("volets et puissance", 12, delegate(double q) { fg = fd = 1; pal = tan = rol = 0; if (q > 5) Moteur(100); })) return false; Remet(); thC0 = 0;
        if (!EnVol("roulage au decollage", 60, delegate { fg = fd = 0; Moteur(100); ToutDroit(); tan = .02; rol = 0; }, delegate { return S("ias") >= vr || Avance() > 5500; })) return false; Remet();
        if (!EnVol("rotation et 50 ft", 14, delegate(double q) { Moteur(100); Assiette(Math.Min(Opt("rot", 9), thC + 4 * q)); Ailes(0); }, delegate { return S("alt") > z + 75; })) return false;
        if (!EnVol("montee initiale", 6, delegate { Moteur(100); Vitesse(100); Ailes(0); }, null)) return false;
        Evt("FLAPS_SET", 0); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; });
    }

    static bool Atterrissage()
    {   // finale a 3 degres, volets atterrissage, arrondi simple, freinage : enfoncement des amortisseurs et rebond
        if (!Depart()) return false; tientManche = true; double z = S("alt"), v = Opt("vapp", 85), th = Opt("recul", 5200), c = cap0 * Math.PI / 180; lat0 = S("lat"); lon0 = S("lon"); double la = lat0, lo = lon0, haut = z + th * Math.Tan(3 * Math.PI / 180) + 25;
        Evt("GEAR_SET", 1); Evt("FLAPS_SET", 16383); if (!Pendant("volets sortis", 9, delegate { fg = fd = 1; gaz = 0; })) return false; fg = fd = 0; Evt("PARKING_BRAKE_SET", 0);
        Place(la - th * Math.Cos(c) / 364567.2, lo - th * Math.Sin(c) / 364567.2 / Math.Cos(la * Math.PI / 180), haut, 0, 0, cap0, false, (uint)v); gaz = .3; if (!Pendant("place", .3, null)) return false; Remet(); thC0 = 1;
        if (!EnVol("finale 3 degres", 60, delegate { double pente = z + 6 + Math.Max(0, -Avance()) * Math.Tan(3 * Math.PI / 180); double vz = -S("vsol") * 1.68781 * 60 * Math.Tan(3 * Math.PI / 180) + 4 * (pente - S("alt")), e = vz - S("vario"), u = Math.Max(60, S("tas")) * 1.7685; iVz = Lim(iVz + .35 * e / u * Dt(), -15, 20); Assiette(Lim(thC0 + e / u + iVz, -10, 14)); Moteur(Lim(26 + 2.5 * (v - S("ias")) - 5 * dV + iVit, 0, 90)); iVit = Lim(iVit + .2 * (v - S("ias")) * Dt(), -25, 60); double lat = Travers(); Ailes(Lim(-.12 * lat - .5 * S("vx"), -12, 12)); }, delegate { return S("alt") < z + 22; })) return false; double th0 = Theta(); thC = th0;
        if (!EnVol("arrondi", 14, delegate(double q) { gaz = Math.Max(0, gaz - .25 * Dt()); double vz = -Math.Max(110, (S("alt") - z) * 28), e = vz - S("vario"); thC = Lim(thC + .0045 * e * Dt(), th0 - 1, 9); Assiette(thC); Ailes(0); }, delegate { return S("sol1") > 0 || S("sol2") > 0; })) return false;
        if (!Pendant("toucher", 4, delegate { gaz = 0; tan = .05; rol = 0; ToutDroit(); })) return false;
        if (!Jusque("roulage apres toucher", 45, delegate { gaz = 0; tan = 0; fg = fd = Opt("frein", .6); ToutDroit(); }, delegate { return S("vsol") < 2; })) return false; Evt("FLAPS_SET", 0); tientManche = false; return Pendant("arrete", 3, delegate { fg = fd = 1; });
    }

    static bool Frein()
    {""")
change('bool bien = prog == "sol" ? Sol() : prog == "frein" ? Frein() : prog == "manoeuvre" ? Manoeuvre() : false;', 'bool bien = prog == "sol" ? Sol() : prog == "frein" ? Frein() : prog == "manoeuvre" ? Manoeuvre() : prog == "chute" ? Chute() : prog == "vol" ? Vol() : prog == "decollage" ? Decollage() : prog == "atterrissage" ? Atterrissage() : false;')
change("programmes : lire, sol, frein, manoeuvre, vol, commande", "programmes : lire, commande, sol, frein, manoeuvre, chute, vol, decollage, atterrissage")
open(f, "w", encoding="utf-8").write(t)
