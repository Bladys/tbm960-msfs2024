// Essais automatiques dans MSFS 2024 : memes gestes, dans le meme ordre, pour n'importe quel avion pilote, et releve de toutes les images du simulateur.
// Essais.exe <programme> <dossier de sortie> [options cle=valeur]      programmes : lire, commande, etalonne, sol, frein, manoeuvre, chute, vol, decollage, atterrissage
// C# 5 (compilateur livre avec Windows). Les gestes passent par SimConnect ; rien n'est ecrit dans les fichiers du jeu.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

static class Essais
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nb, uint taille, IntPtr d);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetLastSentPacketID(IntPtr h, out uint id);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint ev, string nom);
    [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent(IntPtr h, uint obj, uint ev, uint donnee, uint groupe, uint drapeaux);

    const int FLOAT64 = 4, STRING256 = 9, INITPOSITION = 12, IMAGE_SIM = 3, SECONDE = 4; const uint SANS = 0xFFFFFFFF, PRIORITE = 1, GROUPE_PRIORITE = 16;
    static readonly CultureInfo C = CultureInfo.InvariantCulture;

    static readonly string[] V = {
        "t;ABSOLUTE TIME;seconds", "au_sol;SIM ON GROUND;bool", "ias;AIRSPEED INDICATED;knots", "tas;AIRSPEED TRUE;knots", "vsol;GROUND VELOCITY;knots", "vario;VERTICAL SPEED;feet per minute",
        "lat;PLANE LATITUDE;degrees", "lon;PLANE LONGITUDE;degrees", "alt;PLANE ALTITUDE;feet", "agl;PLANE ALT ABOVE GROUND;feet", "cap;PLANE HEADING DEGREES TRUE;degrees", "tangage;PLANE PITCH DEGREES;degrees", "roulis;PLANE BANK DEGREES;degrees",
        "alpha;INCIDENCE ALPHA;degrees", "beta;INCIDENCE BETA;degrees", "p;ROTATION VELOCITY BODY Z;degrees per second", "q;ROTATION VELOCITY BODY X;degrees per second", "r;ROTATION VELOCITY BODY Y;degrees per second",
        "ax;ACCELERATION BODY X;feet per second squared", "ay;ACCELERATION BODY Y;feet per second squared", "az;ACCELERATION BODY Z;feet per second squared", "g;G FORCE;gforce",
        "vx;VELOCITY BODY X;feet per second", "vy;VELOCITY BODY Y;feet per second", "vz;VELOCITY BODY Z;feet per second",
        "manette;GENERAL ENG THROTTLE LEVER POSITION:1;percent", "couple_pct;TURB ENG MAX TORQUE PERCENT:1;percent", "couple;ENG TORQUE:1;foot pounds", "np;PROP RPM:1;rpm", "ng;TURB ENG N1:1;percent", "traction;PROP THRUST:1;pounds", "pas;PROP BETA:1;degrees",
        "itt;TURB ENG ITT:1;celsius", "debit;TURB ENG FUEL FLOW PPH:1;pounds per hour", "marche;GENERAL ENG COMBUSTION:1;bool",
        "frein_parc;BRAKE PARKING POSITION;bool", "frein_g;BRAKE LEFT POSITION;position", "frein_d;BRAKE RIGHT POSITION;position", "palonnier;RUDDER PEDAL POSITION;position", "gouv_dir;RUDDER DEFLECTION;degrees",
        "manche_y;YOKE Y POSITION;position", "manche_x;YOKE X POSITION;position", "prof;ELEVATOR DEFLECTION;degrees", "ail;AILERON AVERAGE DEFLECTION;degrees", "trim_p;ELEVATOR TRIM POSITION;degrees", "trim_pct;ELEVATOR TRIM PCT;percent over 100",
        "roue_av;GEAR CENTER STEER ANGLE;degrees", "c0;CONTACT POINT COMPRESSION:0;percent over 100", "c1;CONTACT POINT COMPRESSION:1;percent over 100", "c2;CONTACT POINT COMPRESSION:2;percent over 100",
        "a0;GEAR ANIMATION POSITION:0;percent", "a1;GEAR ANIMATION POSITION:1;percent", "a2;GEAR ANIMATION POSITION:2;percent", "s0;GEAR SKIDDING FACTOR:0;percent over 100", "s1;GEAR SKIDDING FACTOR:1;percent over 100", "s2;GEAR SKIDDING FACTOR:2;percent over 100",
        "sol0;GEAR IS ON GROUND:0;bool", "sol1;GEAR IS ON GROUND:1;bool", "sol2;GEAR IS ON GROUND:2;bool",
        "volets;FLAPS HANDLE INDEX:1;number", "volets_deg;TRAILING EDGE FLAPS LEFT ANGLE;degrees", "train;GEAR TOTAL PCT EXTENDED;percent over 100", "masse;TOTAL WEIGHT;pounds", "carburant;FUEL TOTAL QUANTITY WEIGHT;pounds", "cg;CG PERCENT;percent",
        "moi_p;TOTAL WEIGHT PITCH MOI;slugs feet squared", "moi_r;TOTAL WEIGHT ROLL MOI;slugs feet squared", "moi_y;TOTAL WEIGHT YAW MOI;slugs feet squared", "vent;AMBIENT WIND VELOCITY;knots", "vent_dir;AMBIENT WIND DIRECTION;degrees",
        "temp;AMBIENT TEMPERATURE;celsius", "pression;AMBIENT PRESSURE;inHg", "decro;STALL WARNING;bool", "sim_taux;SIMULATION RATE;number", "pause;IS LATITUDE LONGITUDE FREEZE ON;bool",
        "poignee;GEAR HANDLE POSITION;percent", "train_c;GEAR CENTER POSITION;percent", "train_g;GEAR LEFT POSITION;percent", "tension;ELECTRICAL MAIN BUS VOLTAGE:1;volts", "gearsys;GEAR HYDRAULIC PRESSURE;psi" };
    static readonly Dictionary<string, int> R = new Dictionary<string, int>();

    // grandeurs que l'on ecrit : nom, unite
    static readonly string[] E = { "RUDDER POSITION;position", "ELEVATOR POSITION;position", "AILERON POSITION;position", "GENERAL ENG THROTTLE LEVER POSITION:1;percent", "FLAPS HANDLE INDEX;number", "ELEVATOR TRIM POSITION;degrees" };
    static readonly string[] K = { "AXIS_RUDDER_SET", "AXIS_ELEVATOR_SET", "AXIS_AILERONS_SET", "THROTTLE1_SET", "AXIS_LEFT_BRAKE_SET", "AXIS_RIGHT_BRAKE_SET", "PARKING_BRAKE_SET", "GEAR_SET", "ENGINE_AUTO_START", "FLAPS_SET", "ELEVATOR_TRIM_SET",
        "AP_MASTER", "PAUSE_SET", "THROTTLE_CUT", "PROP_PITCH1_SET", "MIXTURE1_SET", "BRAKES", "AUTOPILOT_OFF", "YAW_DAMPER_SET", "AXIS_THROTTLE1_SET", "THROTTLE1_AXIS_SET_EX1", "THROTTLE_SET", "AXIS_THROTTLE_SET", "THROTTLE1_INCR", "THROTTLE1_DECR", "THROTTLE_FULL", "AXIS_ELEV_TRIM_SET", "ELEV_TRIM_UP", "ELEV_TRIM_DN", "CLOCK_HOURS_SET", "SIM_RATE_SET", "GEAR_UP", "GEAR_DOWN", "GEAR_TOGGLE", "GEAR_PUMP" };

    static IntPtr h; static double[] x; static string avion = "?"; static bool vivant = true; static long images; static StreamWriter f; static string phase = "attente"; static IntPtr tampon = Marshal.AllocHGlobal(64);
    static readonly Dictionary<uint, string> envois = new Dictionary<uint, string>();
    static double gaz = double.NaN, pal = 0, tan = 0, rol = 0, fg = 0, fd = 0; static bool tientGaz, tientPal, tientManche, tientFreins;
    static readonly Dictionary<string, double> O = new Dictionary<string, double>();
    static readonly Dictionary<string, string> OT = new Dictionary<string, string>();      // options en texte : parties=1,2,3

    static double S(string n) { return x[R[n]]; }
    static double Opt(string n, double d) { double v; return O.TryGetValue(n, out v) ? v : d; }

    static void Ecrit(uint i, double v) { Marshal.StructureToPtr(v, tampon, false); SimConnect_SetDataOnSimObject(h, 100 + i, 0, 0, 0, 8, tampon); }
    static void Evt(string n, int v) { int i = Array.IndexOf(K, n); SimConnect_TransmitClientEvent(h, 0, (uint)(500 + i), unchecked((uint)v), PRIORITE, GROUPE_PRIORITE); }
    static int A(double v) { return (int)Math.Round(16383 * Math.Max(-1, Math.Min(1, v))); }

    static double sPal = 1, sTan = 1, sRol = 1;      // -1 si le jeu prend la commande dans l'autre sens

    static void Commandes()
    {
        // manette : -1 a 1 (negatif = inversion) ; palonnier : + = droite ; manche : + = cabrer, + = droite ; freins 0 a 1
        if (tientGaz) Evt("THROTTLE1_SET", A(gaz));
        if (tientPal) Evt("AXIS_RUDDER_SET", A(-pal * sPal));
        if (tientManche) { Evt("AXIS_ELEVATOR_SET", A(-tan * sTan)); Evt("AXIS_AILERONS_SET", A(-rol * sRol)); }
        if (tientFreins) { Evt("AXIS_LEFT_BRAKE_SET", A(2 * Courbe(fg) - 1)); Evt("AXIS_RIGHT_BRAKE_SET", A(2 * Courbe(fd) - 1)); }
    }

    static double Courbe(double p) { return p <= 0 ? 0 : p >= 1 ? 1 : Math.Pow(p, 1 / 1.8); }      // le jeu adoucit l'axe des freins : 0,35 y donne 0,16 ; on demande la position voulue

    static void Place(double lat, double lon, double alt, double tangage, double roulis, double cap, bool sol, uint kt)
    {
        IntPtr p = Marshal.AllocHGlobal(56); double[] d = { lat, lon, alt, tangage, roulis, cap }; Marshal.Copy(d, 0, p, 6); Marshal.WriteInt32(p, 48, sol ? 1 : 0); Marshal.WriteInt32(p, 52, unchecked((int)kt));
        SimConnect_SetDataOnSimObject(h, 90, 0, 0, 0, 56, p); Marshal.FreeHGlobal(p);
    }

    static bool Pompe()
    {   // traite les messages jusqu'a une nouvelle image du simulateur ; faux si le jeu se ferme
        DateTime limite = DateTime.Now.AddSeconds(30);
        while (true)
        {
            IntPtr p; uint n; int s = SimConnect_GetNextDispatch(h, out p, out n);
            if (s != 0 || p == IntPtr.Zero) { if (s != 0 && s != unchecked((int)0x80004005)) { vivant = false; return false; } if (DateTime.Now > limite) { Console.WriteLine("aucune image du simulateur depuis 30 s (pause ? menu ?)"); vivant = false; return false; } Thread.Sleep(1); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8);
            if (id == 3) { vivant = false; return false; }
            if (id == 1) { uint e = (uint)Marshal.ReadInt32(p, 12), q = (uint)Marshal.ReadInt32(p, 16); string w; envois.TryGetValue(q, out w); Console.WriteLine("  refus du jeu : " + (w ?? "envoi " + q) + " (code " + e + ")"); continue; }
            if (id != 8) continue;
            uint dem = (uint)Marshal.ReadInt32(p, 12); IntPtr d = new IntPtr(p.ToInt64() + 40);
            if (dem == 2) { avion = Marshal.PtrToStringAnsi(d); continue; }
            int nb = Marshal.ReadInt32(p, 36); byte[] o = new byte[12 * nb]; Marshal.Copy(d, o, 0, o.Length); double[] y = new double[V.Length]; for (int i = 0; i < y.Length; i++) y[i] = double.NaN;
            for (int i = 0; i < nb; i++) { int c = BitConverter.ToInt32(o, 12 * i); if (c >= 0 && c < y.Length) y[c] = BitConverter.ToDouble(o, 12 * i + 4); }
            x = y; images++; return true;
        }
    }

    static bool Image()
    {   // une image : lit, commande, note
        if (!vivant || !Pompe()) return false;
        Commandes();
        if (f != null) { StringBuilder l = new StringBuilder(phase); for (int i = 0; i < x.Length; i++) { l.Append(','); if (!double.IsNaN(x[i])) l.Append(x[i].ToString(i == 0 ? "F4" : (V[i].StartsWith("lat") || V[i].StartsWith("lon")) ? "F9" : "G7", C)); } f.WriteLine(l.ToString()); }
        return true;
    }

    delegate void Pas(double t);
    static bool Pendant(string nom, double duree, Pas a) { return Jusque(nom, duree, a, null); }
    delegate bool Fin();
    static bool Jusque(string nom, double duree, Pas a, Fin fin)
    {
        phase = nom; if (x == null && !Image()) return false; double t0 = S("t"); Console.WriteLine("  {0,-26} {1,5:0} s max   {2,5:0.0} kt  cap {3:0.0}", nom, duree, S("vsol"), S("cap"));
        while (S("t") - t0 < duree) { if (a != null) a(S("t") - t0); if (!Image()) return false; if (fin != null && fin()) break; }
        return true;
    }

    // ---- pilotage au sol
    static double cap0, lat0, lon0, integ;
    static double Ecart(double a, double b) { double d = (a - b) % 360; if (d > 180) d -= 360; if (d < -180) d += 360; return d; }
    static double Travers() { double n = (S("lat") - lat0) * 364567.2, e = (S("lon") - lon0) * 364567.2 * Math.Cos(lat0 * Math.PI / 180), c = cap0 * Math.PI / 180; return e * Math.Cos(c) - n * Math.Sin(c); }      // pieds, + = a droite de l'axe
    static double Avance() { double n = (S("lat") - lat0) * 364567.2, e = (S("lon") - lon0) * 364567.2 * Math.Cos(lat0 * Math.PI / 180), c = cap0 * Math.PI / 180; return n * Math.Cos(c) + e * Math.Sin(c); }
    static void ToutDroit() { double v = Math.Max(8, S("vsol")), but = cap0 - Math.Max(-20, Math.Min(20, Travers() * .25)); pal = Math.Max(-1, Math.Min(1, (.035 * Ecart(but, S("cap")) - .035 * S("r")) * Math.Min(1.5, 25 / v))); }
    static double gazM, tM;
    static void Monte(double v)
    {   // prend de la vitesse sans depasser : la manette avance doucement jusqu'a l'acceleration voulue (certains avions ne partent pas au ralenti)
        double d = S("t") - tM, a = v > 18 ? 3.5 : 1.0; tM = S("t"); if (d < 0 || d > .5) { d = 0; gazM = 0; }
        if (S("az") < a) gazM = Math.Min(.7, gazM + (v > 18 ? .15 : .06) * d); else gazM = Math.Max(0, gazM - (v > 18 ? .05 : .10) * d); gaz = gazM; fg = fd = 0; ToutDroit();
    }
    static double iFrein, gazR, tA;
    static void Allure(double kt)
    {   // moteur au ralenti (un peu plus s'il ne suffit pas), vitesse tenue aux freins : la turbine est trop lente pour ca
        double e = S("vsol") - kt, d = S("t") - tA; tA = S("t"); if (d < 0 || d > .5) { d = 0; iFrein = 0; gazR = Opt("gazroul", 0); }
        if (e < -1.2 && S("az") < .5) gazR = Math.Min(.4, gazR + .03 * d); else if (e > .5) gazR = Math.Max(0, gazR - .05 * d); gaz = gazR; iFrein = e > -1 ? Math.Max(0, Math.Min(.5, iFrein + .06 * e * d)) : 0; fg = fd = Math.Max(0, Math.Min(.7, .12 * e + iFrein));
    }
    static bool Arrete(double t, double frein) { phase = "arret"; gaz = 0; integ = 0; return Jusque("arret", t, delegate { gaz = 0; ToutDroit(); fg = fd = frein; }, delegate { return S("vsol") < .15; }) && Pendant("arrete", 2.5, delegate { gaz = 0; fg = fd = frein; pal = 0; }); }
    static bool Retour() { phase = "retour"; gaz = 0; integ = 0; pal = 0; fg = fd = 1; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour", 4, delegate { gaz = 0; fg = fd = 1; pal = 0; }); }

    static bool Depart()
    {
        if (!Image()) return false; cap0 = S("cap"); lat0 = S("lat"); lon0 = S("lon"); if (O.ContainsKey("cap")) cap0 = O["cap"]; bool lieu = O.ContainsKey("lat") && O.ContainsKey("lon"); if (lieu) { lat0 = O["lat"]; lon0 = O["lon"]; }
        Console.WriteLine("Avion : {0}   masse {1:0} lb, centrage {2:0.0}, moteur {3}, vent {4:0.0} kt", avion, S("masse"), S("cg"), S("marche") > 0 ? "en marche" : "arrete", S("vent"));
        tientGaz = tientPal = tientFreins = true; gaz = 0; fg = fd = 1; Evt("PARKING_BRAKE_SET", 0); Evt("FLAPS_SET", 0); return !lieu || Retour();
    }

    static bool Etalonne()
    {   // ce que chaque commande fait bouger, freins serres, puis sens du palonnier en roulant
        if (!Depart()) return false; tientManche = true; string[] q = { "palonnier", "gouv_dir", "roue_av", "manche_y", "prof", "manche_x", "ail", "frein_g", "frein_d", "manette", "couple_pct", "frein_parc" };
        Action<string> dit = delegate(string n) { StringBuilder l = new StringBuilder("  " + n.PadRight(24)); foreach (string v in q) l.Append(v + "=" + S(v).ToString("G4", C) + "  "); Console.WriteLine(l); };
        fg = fd = 1; if (!Pendant("neutre", 2, null)) return false; dit("neutre"); pal = .6; if (!Pendant("palonnier +", 1.5, null)) return false; dit("palonnier + .6"); pal = 0; tan = .5; if (!Pendant("tangage +", 1.5, null)) return false; dit("tangage + .5"); tan = 0; rol = .5; if (!Pendant("roulis +", 1.5, null)) return false; dit("roulis + .5");
        rol = 0; fg = 1; fd = 0; if (!Pendant("frein gauche seul", 1.5, null)) return false; dit("frein gauche seul"); fd = 1; gaz = .15; if (!Pendant("manette .15", 2.5, null)) return false; dit("manette .15"); gaz = 0;
        if (!Jusque("avance", 25, delegate { fg = fd = 0; gaz = .22; pal = 0; }, delegate { return S("vsol") > 7; })) return false; double c0 = S("cap"); pal = .5; if (!Pendant("palonnier + en roulant", 1.5, delegate { gaz = .1; })) return false; double d = Ecart(S("cap"), c0); Console.WriteLine("  cap {0:+0.0;-0.0} degres pour palonnier + .5 : {1}", d, Math.Abs(d) < .5 ? "pas d'effet net" : d > 0 ? "sens juste (droite)" : "sens inverse"); pal = 0;
        return Jusque("arret", 20, delegate { gaz = 0; fg = fd = .5; }, delegate { return S("vsol") < .2; }) && Retour();
    }

    static bool Sol()
    {
        if (!Depart()) return false;
        if (!Pendant("repos freine", 6, delegate { fg = fd = 1; pal = 0; })) return false;
        // 1. ralenti, freins laches
        if (!Pendant("ralenti freins laches", 16, delegate { fg = fd = 0; gaz = 0; ToutDroit(); }) || !Arrete(20, .5)) return false;
        // 2. palonnier a fond a plusieurs vitesses ; au-dela de 12 kt, un S court pour rester sur la piste
        foreach (double[] e in new double[][] { new double[] { 5, 9, 1 }, new double[] { 10, 6, 1 }, new double[] { 10, 6, -1 }, new double[] { 15, 1.8, 1 }, new double[] { 20, 1.7, 1 }, new double[] { 30, 1.5, 1 } })
        {
            double v = e[0], s_ = e[2]; string q = v + (s_ > 0 ? " droite" : " gauche"); if (!Retour()) return false; O["gazmax"] = .5; bool vite = v > 12;
            if (!Jusque("allure " + v, 40, delegate { if (S("vsol") < v - 1) Monte(v); else Allure(v); ToutDroit(); }, delegate { return S("vsol") > v - .5; }) || !Pendant("stable " + v, 2.5, delegate { Allure(v); ToutDroit(); })) return false;
            if (!Pendant("virage fond " + q, e[1], delegate { Allure(v); pal = s_; })) return false;
            if (vite && (!Pendant("contre virage " + v, e[1] * 1.6, delegate { Allure(v); pal = -1; }) || !Pendant("contre virage bis " + v, e[1] * .8, delegate { Allure(v); pal = 1; }))) return false;
            if (!Pendant("sortie de virage " + q, 3, delegate { Allure(v); pal = 0; }) || !Arrete(20, .6)) return false;
        }
        // 3. a 5 kt, palonnier et frein du meme cote
        if (!Retour()) return false;
        if (!Jusque("allure 5 bis", 30, delegate { if (S("vsol") < 4) Monte(5); else Allure(5); ToutDroit(); }, delegate { return S("vsol") > 4.5; }) || !Pendant("virage serre droite", 12, delegate { Allure(5); fg = 0; fd = .5; pal = 1; }) || !Arrete(15, .6)) return false;
        // 4. a 30 kt, manche a fond a droite 2,5 s, palonnier au neutre : l'avion doit rester sur son cap
        if (!Retour()) return false;
        if (!Jusque("allure 32", 40, delegate { if (S("vsol") < 26) Monte(32); else gaz = .1; fg = fd = 0; ToutDroit(); }, delegate { return S("vsol") > 32; }) || !Pendant("avant ailerons", 1, delegate { gaz = 0; fg = fd = 0; ToutDroit(); })) return false; tientManche = true; tan = 0;
        bool ok = Pendant("ailerons a droite 30", 2.5, delegate { rol = 1; pal = 0; gaz = 0; }) && Pendant("ailerons neutres", 2, delegate { rol = 0; pal = 0; }); rol = 0; Commandes(); tientManche = false;
        return ok && Arrete(20, .7);
    }

    static bool Chute()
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
    static double iTheta, iVit, iVz, iBeta, vPrec, dV, tPrec, thC; static bool libreTan, libreRol, librePal;
    static double Theta() { return -S("tangage"); }
    static double Gite() { return -S("roulis"); }
    static double Lim(double v, double a, double b) { return Math.Max(a, Math.Min(b, v)); }
    static double Dt() { double d = S("t") - tPrec; return d > 0 && d < .5 ? d : 0; }
    static void Remet() { iMot = tCalme = 0; iTheta = iVit = iVz = iBeta = dV = 0; vPrec = S("ias"); tPrec = S("t"); thC = Theta(); }
    static void Assiette(double but)
    {
        double e = Lim(but - Theta(), -12, 12), k = Lim(Math.Pow(130 / Math.Max(50, S("ias")), 2), .2, 3); k *= Opt("ktan", 1); iTheta = Lim(iTheta + .035 * k * e * Dt(), -1, 1); if (!libreTan) tan = Lim(.055 * k * e + .045 * k * S("q") + iTheta, -1, 1);
    }
    static void Ailes(double gite)
    {
        double k = Lim(Math.Pow(130 / Math.Max(50, S("ias")), 2), .2, 2.5); if (!libreRol) rol = Lim(.02 * k * Lim(gite - Gite(), -25, 25) + .012 * k * S("p"), -1, 1);
        double b = Math.Atan2(S("vx"), Math.Max(30, S("vz"))) * 180 / Math.PI; iBeta = Lim(iBeta + .04 * b * Dt(), -.8, .8); if (!librePal) pal = Lim(.08 * b + iBeta, -1, 1);
    }
    static void Vitesse(double kt) { double e = S("ias") - kt; iVit = Lim(iVit + .035 * e * Dt(), -12, 12); thC = Lim(thC, -20, 25); Assiette(Lim(thC0 + .35 * e + 1.6 * dV + iVit, -20, 25)); }
    static double thC0, h0;
    static void Palier(double h) { double vz = Lim(5 * (h - S("alt")), -1200, 1200), e = vz - S("vario"), u = Math.Max(60, S("tas")) * 1.7685; iVz = Lim(iVz + Opt("kvz", .35) * e / u * Dt(), -15, 20); Assiette(Lim(thC0 + 1.0 * e / u + iVz, -15, 22)); }      // u : pieds par minute pour un degre de pente
    static double CoupleVrai() { return S("couple") / Opt("couple100", 24.42); }      // le pourcentage du jeu traine de 10 % par seconde
    static double iMot, tCalme;
    static void Moteur(double pct)
    {   // la manette suit deja le couple a peu pres (loi de la manette) : on la pose, puis on corrige lentement
        if (pct >= 99.5 && Opt("pleingaz", 1) > 0) { gaz = Math.Min(1, gaz + .5 * Dt()); return; }
        iMot = Lim(iMot + .10 * Lim(pct - CoupleVrai(), -15, 15) / 100 * Dt(), -.3, .3); double but = Lim(pct / 100 + iMot, 0, 1); gaz = Lim(gaz + Lim(but - gaz, -.35 * Dt(), .35 * Dt()), 0, 1);
    }
    static bool Calme(double seuil, double duree) { if (Math.Abs(dV) < seuil) tCalme += Dt(); else tCalme = 0; return tCalme > duree; }
    static bool Partie(int n) { string p; return !OT.TryGetValue("parties", out p) || ("," + p + ",").Contains("," + n + ","); }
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
        if (Partie(1) && (!Lance(H, Opt("v1", 115), 0, 0, .7) || !EnVol("acceleration palier", 100, delegate { Moteur(100); Palier(H); Ailes(0); }, delegate { return S("ias") > Opt("vmax", 255) || (S("ias") > 180 && Calme(.05, 4)); }))) return false;
        // 2. ralenti en palier jusqu'a 110 kt : trainee
        if (Partie(2) && ((!Partie(1) && !Lance(H, Opt("v2", 225), 0, 0, 0)) || !EnVol("ralentissement palier", 130, delegate { gaz = 0; Palier(H); Ailes(0); }, delegate { return S("ias") < Opt("v3", 100); }))) return false;
        // 3. montee a 124 kt, couple 100 %
        if (Partie(3) && (!Lance(H - 1000, 124, 0, 0, .8) || !EnVol("montee 124", 50, delegate { Moteur(100); Vitesse(124); Ailes(0); }, null))) return false;
        // 4. plane au ralenti a 120 kt
        if (Partie(4) && !EnVol("plane ralenti 120", 45, delegate { gaz = 0; Vitesse(120); Ailes(0); }, null)) return false;
        // 5. paliers lents : couple pour tenir 120, 150, 200 kt
        foreach (double v in !Partie(5) ? new double[0] : court ? new double[] { 150 } : new double[] { 120, 150, 200 })
        { double v_ = v; if (!Lance(H, v, 0, 0, .3) || !EnVol("palier " + v, 45, delegate { Moteur(Lim((v_ < 135 ? 25 : v_ < 175 ? 34 : 63) + 4 * (v_ - S("ias")) - 8 * dV + iVit, 0, 99)); iVit = Lim(iVit + .30 * (v_ - S("ias")) * Dt(), -30, 40); Palier(H); Ailes(0); }, null)) return false; }
        // 14. croisieres du manuel : long rayon d'action (vitesse tenue, couple lu), puis maximale (couple du manuel, vitesse lue) ; altitude, KTAS et KIAS et couple, KTAS et couple
        double[,] C14 = { { 5000, 176, 175, 42.5, 233, 100 }, { 10000, 169, 168, 41, 228, 100 }, { 20000, 159, 158, 41, 217, 100 }, { 28000, 153, 152, 46, 209, 98 } };
        for (int i14 = (int)Opt("de", 0); Partie(14) && i14 < (int)Opt("a", 4); i14++)
        {
            double h = C14[i14, 0], ve = C14[i14, 2], ce = C14[i14, 3], cm = C14[i14, 5];
            if (!Lance(h, C14[i14, 1], 0, 0, .35) || !EnVol("eco " + (int)h, 34, delegate { Moteur(Lim(ce + 4 * (ve - S("ias")) - 8 * dV + iVit, 0, 99)); iVit = Lim(iVit + .30 * (ve - S("ias")) * Dt(), -30, 40); Palier(h); Ailes(0); }, null)) return false;
            if (!Lance(h, C14[i14, 4], 0, 0, .95) || !EnVol("maxi " + (int)h, 44, delegate { Moteur(cm); Palier(h); Ailes(0); }, null)) return false;
        }
        // 15. remise de gaz a basse vitesse, train sorti, volets atterrissage : 1 = mains et pieds immobiles, 2 = le volant tient les ailes a plat, pieds immobiles
        for (int m15 = 1; Partie(15) && m15 <= 2; m15++)
        {
            int m = m15; if (!Lance(H, 82, 2, 1, .3) || !EnVol("approche " + m, 16, delegate { Moteur(24); Vitesse(80); Ailes(0); }, null)) return false; double th15 = Theta();
            libreRol = m == 1; librePal = true; if (!EnVol("remise " + m, 8, delegate(double q) { gaz = Math.Min(1, gaz + 2 * Dt()); Assiette(Lim(th15 + 2 * q, -10, 8)); Ailes(0); }, null)) return false; libreRol = librePal = false;
        }
        // 16. decrochage en virage a 45 degres : lisse puis volets atterrissage
        foreach (int c in !Partie(16) ? new int[0] : new int[] { 0, 2 })
        {
            string n = c == 0 ? "lisse" : "atterrissage"; if (!Lance(H, c == 0 ? 128 : 105, c, c == 2 ? 1 : 0, .35) || !EnVol("virage " + n, 12, delegate(double q) { Moteur(40); Palier(H); Ailes(Lim(6 * q, 0, 45)); }, null)) return false; double tv = 0;
            if (!EnVol("decrochage virage " + n, 45, delegate(double q) { gaz = Math.Max(0, gaz - .3 * Dt()); tv = q; if (q < 1) thC = Theta(); thC = Lim(thC + Lim(.35 + .45 * (dV + 1.2), -.4, 1.8) * Dt(), -5, 35); Assiette(thC); Ailes(45); }, delegate { return S("ias") < 45 || S("alt") < H - 1800 || (tv > 6 && S("vario") < -4000) || (tv > 4 && Math.Abs(Gite()) > 85); })) return false;
            if (!EnVol("sortie " + n, 6, delegate { gaz = .5; tan = -.25; libreTan = true; Ailes(0); }, null)) return false; libreTan = false;
        }
        // 6. decrochages : ralenti, 1 kt/s environ, trois configurations
        foreach (int c in !Partie(6) ? new int[0] : new int[] { 0, 1, 2 })
        {
            string n = c == 0 ? "lisse" : c == 1 ? "decollage" : "atterrissage"; if (!Lance(H, c == 0 ? 105 : c == 1 ? 98 : 88, c, c == 2 ? 1 : 0, .12) || !EnVol("prepare " + n, 9, delegate { gaz = .06; Palier(H); Ailes(0); }, null)) return false; double bas = 0, tt = 0;
            if (!EnVol("decrochage " + n, 60, delegate(double q) { gaz = 0; tt = q; bas = S("alt"); if (q < 1) thC = Theta(); thC = Lim(thC + Lim(.35 + .45 * (dV + 1.0), -.4, 1.4) * Dt(), -5, 30); Assiette(thC); Ailes(0); }, delegate { return S("ias") < 35 || S("alt") < H - 1500 || (tt > 8 && S("vario") < -2200) || (tt > 6 && S("ias") > 125); })) return false;
            if (!EnVol("reprise " + n, 6, delegate { gaz = .5; tan = -.25; libreTan = true; Ailes(0); }, null)) return false; libreTan = false;
        }
        // 7. roulis : manche a fond de -40 a +40 degres
        foreach (double v in Partie(7) ? new double[] { 170, 90 } : new double[0])
        {
            int c = v < 100 ? 2 : 0; if (!Lance(H, v, c, c == 2 ? 1 : 0, .35) || !EnVol("gite gauche " + v, 7, delegate { Moteur(c == 2 ? 35 : 42); Palier(H); Ailes(-40); }, null)) return false; libreRol = true;
            bool suite = EnVol("roulis droite " + v, 6, delegate { rol = 1; Moteur(c == 2 ? 35 : 42); Assiette(thC0 + 1); Ailes(0); }, delegate { return Gite() > 45; }); libreRol = false; if (!suite) return false;
        }
        // 8. impulsions a 170 kt : tangage puis lacet, commandes ensuite au neutre
        double te = 0, re = 0, pe = 0; bool ok;
        if (Partie(8))
        {
            if (!Lance(H, 170, 0, 0, .42) || !EnVol("stable 170", 12, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; te = tan; re = rol; pe = pal; libreTan = true;
            ok = EnVol("impulsion tangage", .6, delegate { tan = te + .18; Moteur(43); Ailes(0); }, null) && EnVol("reponse tangage", 6, delegate { tan = te; Moteur(43); Ailes(0); }, null); libreTan = false; if (!ok) return false;
            if (!EnVol("stable 170 bis", 10, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; pe = pal; re = rol; librePal = libreRol = true;
            ok = EnVol("impulsion lacet", .8, delegate { pal = pe + .5; rol = re; Moteur(43); Palier(H); }, null) && EnVol("reponse lacet", 12, delegate { pal = pe; rol = re; Moteur(43); Palier(H); }, null); librePal = libreRol = false; if (!ok) return false;
        }
        // 9. gros phugoide : manche fixe, 70 s
        if (!court && Partie(9)) { if (!Lance(H, 170, 0, 0, .42) || !EnVol("stable phugoide", 14, delegate { Moteur(43); Palier(H); Ailes(0); }, null)) return false; te = tan; double g0 = gaz; libreTan = true; ok = EnVol("impulsion phugoide", 2.5, delegate { tan = te + .1; gaz = g0; Ailes(0); }, null) && EnVol("phugoide", 75, delegate { tan = te; gaz = g0; Ailes(0); }, delegate { return S("ias") > 255 || S("ias") < 80; }); libreTan = false; if (!ok) return false; }
        // 10. trainee du train et des volets : ralentissement au ralenti
        foreach (int c in Partie(10) ? new int[] { 3, 1, 2 } : new int[0])
        { string n = c == 3 ? "train seul" : c == 1 ? "volets decollage" : "train et volets atterrissage"; double v = c == 2 ? 118 : 145; if (!Lance(H, v, c == 3 ? 0 : c, c == 1 ? 0 : 1, .25) || !EnVol("sortie " + n, 13, delegate { Moteur(c == 1 ? 35 : 48); Palier(H); Ailes(0); }, null) || !EnVol("ralentissement " + n, 40, delegate { gaz = 0; Palier(H); Ailes(0); }, delegate { return S("ias") < 88; })) return false; }
        // 11. ressenti : memes coups de manche a trois vitesses, pour comparer deux avions a egalite
        foreach (double v11 in Partie(11) ? new double[] { 95, 125, 170 } : new double[0])
        {
            double vv = v11, ig = 0, g11 = vv < 100 ? .35 : vv < 140 ? .30 : .42, t1 = 0, r1 = 0, p1 = 0, m1 = 0; int c = vv < 100 ? 2 : 0; string n = " " + (int)vv; bool bon;
            Pas tenir = delegate(double q) { ig = Lim(ig + .006 * (vv - S("ias")) * Dt(), -.45, .45); gaz = Lim(g11 + .03 * (vv - S("ias")) - .05 * dV + ig, 0, .95); };
            if (!Lance(H, vv, c, c == 2 ? 1 : 0, g11) || !EnVol("pret tangage" + n, 18, delegate(double q) { tenir(q); Palier(H); Ailes(0); }, null)) return false;
            t1 = tan; m1 = gaz; libreTan = true; double pas = Opt("pas_tan", .15);
            bon = EnVol("echelon tangage" + n, 1.5, delegate { tan = t1 + pas; gaz = m1; Ailes(0); }, null) && EnVol("relache tangage" + n, 4, delegate { tan = t1; gaz = m1; Ailes(0); }, null); libreTan = false; if (!bon) return false;
            if (!EnVol("pret roulis" + n, 12, delegate(double q) { tenir(q); Palier(H); Ailes(0); }, null)) return false; t1 = tan; r1 = rol; m1 = gaz; libreTan = libreRol = true;
            bon = EnVol("echelon roulis" + n, 1.6, delegate { tan = t1; rol = r1 + Opt("pas_rol", .4); gaz = m1; Ailes(0); }, null) && EnVol("relache roulis" + n, 1.5, delegate { tan = t1; rol = r1; gaz = m1; Ailes(0); }, null); libreTan = libreRol = false; if (!bon) return false;
            if (!EnVol("pret lacet" + n, 14, delegate(double q) { tenir(q); Palier(H); Ailes(0); }, null)) return false; t1 = tan; r1 = rol; p1 = pal; m1 = gaz; librePal = libreRol = true;
            bon = EnVol("echelon lacet" + n, .8, delegate { pal = p1 + Opt("pas_pal", .4); rol = r1; gaz = m1; Palier(H); }, null) && EnVol("relache lacet" + n, 8, delegate { pal = p1; rol = r1; gaz = m1; Palier(H); }, null); librePal = libreRol = false; if (!bon) return false;
        }
        // 12. gaz coupes d'un coup, manette laissee un peu sous zero comme un axe mal cale, puis remise de gaz
        foreach (double v12 in Partie(12) ? new double[] { 125, 170 } : new double[0])
        {
            double vv = v12, bas = -Opt("sous_zero", .04), g12 = Opt("gaz12", vv < 140 ? .9 : .8); string n = " " + (int)vv;
            if (!Lance(H, vv, 0, 0, .5) || !EnVol("plein gaz" + n, 9, delegate { gaz = g12; Assiette(thC0 + (vv < 140 ? 7 : 4)); Ailes(0); }, null)) return false; double th = Theta();
            if (!EnVol("gaz coupes" + n, 9, delegate(double q) { gaz = bas; tientGaz = Opt("lache", 0) < .5 || q < .15; Assiette(th); Ailes(0); }, null)) return false; tientGaz = true; if (!EnVol("remise de gaz" + n, 6, delegate { gaz = .6; Assiette(th); Ailes(0); }, null)) return false;
        }
        // 13. secousses : manche et palonnier fixes, ailes retenues mollement, pour comparer deux avions dans le meme air agite
        foreach (double v13 in OT.ContainsKey("parties") && Partie(13) ? new double[] { 125 } : new double[0])
        {
            double vv = v13, ig = 0, t1, r1, p1, m1, th; bool bon; Pas tenir = delegate(double q) { ig = Lim(ig + .006 * (vv - S("ias")) * Dt(), -.45, .45); gaz = Lim(.30 + .03 * (vv - S("ias")) - .05 * dV + ig, 0, .95); };
            if (!Lance(H, vv, 0, 0, .30) || !EnVol("pret secousses", 20, delegate(double q) { tenir(q); Palier(H); Ailes(0); }, null)) return false;
            t1 = tan; r1 = rol; p1 = pal; m1 = gaz; th = Theta(); libreTan = libreRol = librePal = true;
            bon = EnVol("secousses", Opt("duree13", 70), delegate { tan = Lim(t1 + .012 * (th - Theta()), -.5, .5); rol = Lim(r1 - .010 * Gite(), -.5, .5); pal = p1; gaz = m1; }, null); libreTan = libreRol = librePal = false; if (!bon) return false;
        }
        Evt("GEAR_SET", 1); Evt("FLAPS_SET", 0); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; });
    }

    static bool TrainEnVol()
    {   // en palier a 140 kt : chaque commande du train l'une apres l'autre
        if (!Depart()) return false; tientManche = true; fg = fd = 0; double H = Opt("altitude", 5000);
        if (!Lance(H, 140, 0, 0, .35) || !EnVol("stable", 6, delegate { Moteur(33); Palier(H); Ailes(0); }, null)) return false; bool ok = true;
        foreach (string e in Opt("court", 0) > 0 ? new string[] { "GEAR_SET 1", "GEAR_SET 0" } : new string[] { "GEAR_SET 1", "GEAR_SET 0", "GEAR_DOWN 0", "GEAR_UP 0", "GEAR_TOGGLE 0", "GEAR_TOGGLE 0" })
        { string[] k = e.Split(' '); Evt(k[0], int.Parse(k[1], C)); if (!EnVol("commande " + e, Opt("tenue", 13), delegate { Moteur(36); Palier(H); Ailes(0); }, null)) { ok = false; break; } Console.WriteLine(string.Format(C, "      poignee {0:0}  avant {1:0}  gauche {2:0}  total {3:0.0000}  barre {4:0.0} V  pression {5:0}", S("poignee"), S("train_c"), S("train_g"), S("train"), S("tension"), S("gearsys"))); }
        Evt("GEAR_SET", 1); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; }) && ok;
    }

    static bool Decollage()
    {   // volets decollage, pleine puissance freins serres, lacher, rotation a VR, passage des 50 ft
        if (!Depart() || !Retour()) return false; tientManche = true; Evt("FLAPS_SET", 8192); double vr = Opt("vr", 85), z = S("alt"); Remet();
        if (!Pendant("volets et puissance", 20, delegate(double q) { fg = fd = 1; pal = tan = rol = 0; if (q > 9) gaz = Math.Min(1, (q - 9) / 5); })) return false; Remet(); thC0 = 0;
        if (!EnVol("roulage au decollage", 60, delegate { fg = fd = 0; Moteur(100); ToutDroit(); tan = .02; rol = 0; }, delegate { return S("ias") >= vr || Avance() > 5500; })) return false; Remet();
        if (!EnVol("rotation et 50 ft", 14, delegate(double q) { Moteur(100); Assiette(Math.Min(Opt("rot", 9), thC + 4 * q)); Ailes(0); }, delegate { return S("alt") > z + 75; })) return false;
        if (!EnVol("montee initiale", 6, delegate { Moteur(100); Vitesse(100); Ailes(0); }, null)) return false;
        Evt("FLAPS_SET", 0); tientManche = false; Place(lat0, lon0, 0, 0, 0, cap0, true, 0); return Pendant("retour au sol", 5, delegate { gaz = 0; fg = fd = 1; pal = 0; });
    }

    static bool Atterrissage()
    {   // finale a 3 degres, volets atterrissage, arrondi simple, freinage : enfoncement des amortisseurs et rebond
        if (!Depart()) return false; tientManche = true; double z = S("alt"), v = Opt("vapp", 85), th = Opt("recul", 6800), c = cap0 * Math.PI / 180; lat0 = S("lat"); lon0 = S("lon"); double la = lat0, lo = lon0, haut = z + th * Math.Tan(3 * Math.PI / 180) + 25;
        Evt("GEAR_SET", 1); Evt("FLAPS_SET", 16383); if (!Pendant("volets sortis", 9, delegate { fg = fd = 1; gaz = 0; })) return false; fg = fd = 0; Evt("PARKING_BRAKE_SET", 0);
        Place(la - th * Math.Cos(c) / 364567.2, lo - th * Math.Sin(c) / 364567.2 / Math.Cos(la * Math.PI / 180), haut, 0, 0, cap0, false, (uint)v); gaz = .3; Evt("GEAR_SET", 1); Evt("FLAPS_SET", 16383); if (!Pendant("place", .3, null)) return false; Remet(); thC0 = 1; Evt("GEAR_SET", 1);      // la mise en place en l'air rentre le train : on le ressort
        if (!EnVol("finale 3 degres", 60, delegate { double pente = z + 6 + Math.Max(0, -Avance()) * Math.Tan(3 * Math.PI / 180); double vz = -S("vsol") * 1.68781 * 60 * Math.Tan(3 * Math.PI / 180) + 4 * (pente - S("alt")), e = vz - S("vario"), u = Math.Max(60, S("tas")) * 1.7685; iVz = Lim(iVz + .35 * e / u * Dt(), -15, 20); Assiette(Lim(thC0 + e / u + iVz, -10, 14)); Moteur(Lim(26 + 2.5 * (v - S("ias")) - 5 * dV + iVit, 0, 90)); iVit = Lim(iVit + .2 * (v - S("ias")) * Dt(), -25, 60); double lat = Travers(); Ailes(Lim(-.12 * lat - .5 * S("vx"), -12, 12)); }, delegate { return S("alt") < z + Opt("arrondi", 34); })) return false; double th0 = Theta(); thC = th0;
        // arrondi : vario vise = 150 ft/min au sol, 10 de plus par pied de hauteur ; l'assiette suit la pente, plus l'incidence que demande la vitesse perdue
        double hA = S("alt") - z, vA = S("ias"), iA = 0; if (S("train_c") < 99 || S("train_g") < 99) Console.WriteLine("  ATTENTION : train non verrouille a l'arrondi");
        if (!EnVol("arrondi", 14, delegate(double q) { gaz = Math.Max(0, gaz - .12 * Dt()); double h = Math.Max(0, S("alt") - z), u = Math.Max(55, S("tas")) * 1.7685, vc = -(Opt("poser", 150) + 10 * h), e = vc - S("vario"); iA = Lim(iA + .7 * e / u * Dt(), -4, 5); Assiette(Lim(th0 + 10 * (hA - h) / u + .8 * e / u + iA + .40 * (vA - S("ias")), th0 - 2, 10)); Ailes(0); }, delegate { return S("sol1") > 0 || S("sol2") > 0; })) return false; double tT = tan;
        if (!Pendant("toucher", 4, delegate(double q) { gaz = 0; tan = q < 1.5 ? tT * (1 - q / 1.5) : 0; rol = 0; fg = fd = q > 1.5 ? Opt("frein", .6) : 0; ToutDroit(); })) return false;
        if (!Jusque("roulage apres toucher", 45, delegate { gaz = 0; tan = 0; fg = fd = Opt("frein", .6); ToutDroit(); }, delegate { return S("vsol") < 2; })) return false; Evt("FLAPS_SET", 0); tientManche = false; return Pendant("arrete", 3, delegate { fg = fd = 1; });
    }

    static bool Frein()
    {
        if (!Depart()) return false;
        foreach (double[] e in new double[][] { new double[] { 30, .5 }, new double[] { 30, 1 }, new double[] { 60, 1 } })
        {
            if (!Retour()) return false; double v = e[0], fr = e[1]; if (!Jusque("allure " + v, 60, delegate { fg = fd = 0; gaz = v > 40 ? .75 : .5; ToutDroit(); }, delegate { return S("vsol") > v; })) return false;
            if (!Pendant("roue libre " + v, 6, delegate { gaz = 0; integ = 0; fg = fd = 0; ToutDroit(); })) return false;
            string n = "freinage " + v + " a " + (100 * fr) + " %"; if (!Jusque(n, 40, delegate { gaz = 0; fg = fd = fr; ToutDroit(); }, delegate { return S("vsol") < .1; }) || !Pendant("balance apres " + n, 5, delegate { gaz = 0; fg = fd = fr; pal = 0; })) return false;
        }
        // point fixe : freins serres, puissance montante
        if (!Retour()) return false;
        if (!Pendant("point fixe", 24, delegate(double t) { fg = fd = 1; pal = 0; gaz = Math.Min(Opt("pointfixe", .8), t / 20); })) return false;
        return Pendant("fin", 5, delegate { gaz = 0; fg = fd = 1; });
    }

    static bool Inversion()
    {   // inversion de poussee : a l'arret freins serres, puis en roulant ; le regime de l'helice ne doit pas s'emballer
        if (!Depart() || !Retour()) return false; O["gazmax"] = 1;
        if (!Pendant("ralenti freine", 5, delegate { fg = fd = 1; pal = 0; gaz = 0; })) return false;
        if (!Pendant("inversion a l'arret", 14, delegate(double q) { fg = fd = 1; pal = 0; gaz = -Math.Min(1, q / 3); })) return false;
        if (!Pendant("retour au ralenti", 7, delegate { fg = fd = 1; pal = 0; gaz = 0; }) || !Retour()) return false;
        if (!Jusque("allure 70", 60, delegate(double q) { fg = fd = 0; gaz = Math.Min(1, q / 4); ToutDroit(); }, delegate { return S("vsol") > 70; })) return false;
        if (!Pendant("ralenti 70", 2, delegate { gaz = 0; fg = fd = 0; ToutDroit(); })) return false;
        if (!Jusque("inversion 70", 35, delegate(double q) { gaz = -Math.Min(1, q); fg = fd = 0; ToutDroit(); }, delegate { return S("vsol") < 15; })) return false;
        return Pendant("fin inversion", 6, delegate(double q) { gaz = 0; fg = fd = q > 2 ? .5 : 0; ToutDroit(); });
    }

    static bool LoiMoteur()
    {   // freins serres : ce que donne chaque position de la manette, puis le temps de montee et de descente en puissance
        if (!Depart() || !Retour()) return false; O["gazmax"] = 1; double[] M = { 0, .1, .2, .4, .6, .8, 1, 0, -.1, -.25, 0 };
        foreach (double m in M) { double g = m; if (!Pendant("manette " + (100 * g).ToString("0", C), g == 0 ? 7 : 8, delegate { fg = fd = 1; pal = 0; gaz = g; })) return false; }
        return Pendant("plein gaz d'un coup", 8, delegate { fg = fd = 1; gaz = 1; }) && Pendant("reduit d'un coup", 8, delegate { gaz = 0; });
    }

    static bool Tire()
    {   // de quel cote l'avion part tout seul : puissance freins serres, lacher, palonnier tenu a pal= (0 par defaut), manette a puissance= (1 par defaut)
        double g0 = Opt("puissance", 1), p0 = Opt("pal", 0); if (!Depart() || !Retour()) return false; O["gazmax"] = 1;
        if (!Pendant("mise en puissance", Opt("chauffe", 8), delegate(double q) { fg = fd = 1; pal = 0; gaz = g0 * Math.Min(1, q / 3); })) return false;
        if (!Jusque("lache", 12, delegate { fg = fd = 0; gaz = g0; pal = p0; }, delegate { return S("vsol") > 60 || Math.Abs(Travers()) > 30 || Math.Abs(Ecart(S("cap"), cap0)) > 35; })) return false;
        return Arrete(25, .8);
    }

    static bool Manoeuvre()
    {   // tenue de cap en accelerant plein gaz jusqu'a 65 kt sans palonnier, puis impulsions de palonnier
        if (!Depart() || !Retour()) return false; O["gazmax"] = 1;
        if (!Jusque("acceleration tenue", 60, delegate(double t) { fg = fd = 0; gaz = Math.Min(1, t / 4); ToutDroit(); }, delegate { return S("vsol") > 55 || Avance() > 3500; })) return false;
        if (!Pendant("impulsion palonnier", .7, delegate { gaz = .25; pal = .4; }) || !Pendant("retour au neutre", 4, delegate { gaz = .15; pal = 0; }) || !Arrete(40, .6)) return false;
        if (!Retour()) return false;
        if (!Jusque("acceleration libre", 25, delegate(double t) { fg = fd = 0; gaz = Math.Min(1, t / 4); pal = 0; }, delegate { return S("vsol") > 50 || Math.Abs(Travers()) > 45; })) return false;
        return Arrete(40, .8);
    }

    static void Lire() { for (int i = 0; i < 5; i++) Pompe(); Console.WriteLine("avion : " + avion); for (int i = 0; i < V.Length; i++) Console.Write("{0}={1}{2}", V[i].Split(';')[0], x[i].ToString("G7", C), i % 6 == 5 ? "\n" : "   "); Console.WriteLine(); }

    static void Charge()
    {   // chargement voulu : p1 a p8 (livres, un par poste de flight_model.cfg) et carb (livres de carburant utilisable, partage entre les deux ailes)
        bool fait = false; for (int i = 1; i <= 8; i++) { double v = Opt("p" + i, double.NaN); if (double.IsNaN(v)) continue; SimConnect_AddToDataDefinition(h, (uint)(120 + i), "PAYLOAD STATION WEIGHT:" + i, "pounds", FLOAT64, 0, SANS); Marshal.StructureToPtr(v, tampon, false); SimConnect_SetDataOnSimObject(h, (uint)(120 + i), 0, 0, 0, 8, tampon); fait = true; }
        double c = Opt("carb", double.NaN); if (!double.IsNaN(c)) for (int i = 1; i <= 2; i++) { SimConnect_AddToDataDefinition(h, (uint)(130 + i), "FUELSYSTEM TANK QUANTITY:" + i, "gallons", FLOAT64, 0, SANS); Marshal.StructureToPtr(c / 2 / 6.7 + Opt("inutilisable", 4.5), tampon, false); SimConnect_SetDataOnSimObject(h, (uint)(130 + i), 0, 0, 0, 8, tampon); fait = true; }
        if (!fait) return; for (int i = 0; i < 90; i++) Pompe(); Console.WriteLine(string.Format(C, "chargement : masse {0:0} lb, carburant {1:0} lb, centrage {2:0.0} %", S("masse"), S("carburant"), S("cg")));
    }

    static int Main(string[] a)
    {
        Console.OutputEncoding = Encoding.UTF8; for (int i = 0; i < V.Length; i++) R[V[i].Split(';')[0]] = i;
        string prog = a.Length > 0 ? a[0] : "lire", dossier = a.Length > 1 ? a[1] : "."; for (int i = 2; i < a.Length; i++) { string[] k = a[i].Split('='); double v; if (k.Length == 2) OT[k[0]] = k[1]; if (k.Length == 2 && double.TryParse(k[1], NumberStyles.Float, C, out v)) O[k[0]] = v; }
        int r = SimConnect_Open(out h, "Essais TBM", IntPtr.Zero, 0, IntPtr.Zero, 0); if (r != 0) { Console.WriteLine("le jeu ne repond pas (0x" + r.ToString("X8") + ")"); return 2; }
        uint n; for (int i = 0; i < V.Length; i++) { string[] k = V[i].Split(';'); SimConnect_AddToDataDefinition(h, 1, k[1], k[2], FLOAT64, 0, (uint)i); SimConnect_GetLastSentPacketID(h, out n); envois[n] = k[1]; }
        SimConnect_AddToDataDefinition(h, 2, "TITLE", null, STRING256, 0, SANS); SimConnect_AddToDataDefinition(h, 90, "Initial Position", null, INITPOSITION, 0, SANS);
        for (uint i = 0; i < E.Length; i++) { string[] k = E[i].Split(';'); SimConnect_AddToDataDefinition(h, 100 + i, k[0], k[1], FLOAT64, 0, SANS); }
        for (uint i = 0; i < K.Length; i++) { SimConnect_MapClientEventToSimEvent(h, 500 + i, K[i]); SimConnect_GetLastSentPacketID(h, out n); envois[n] = K[i]; }
        SimConnect_RequestDataOnSimObject(h, 2, 2, 0, SECONDE, 0, 0, 0, 0); SimConnect_RequestDataOnSimObject(h, 1, 1, 0, IMAGE_SIM, 2, 0, 0, 0);
        if (!Pompe()) return 3; for (int i = 0; i < 80 && avion == "?"; i++) if (!Pompe()) return 3;
        Charge(); if (prog == "lire") { Lire(); SimConnect_Close(h); return 0; }
        if (prog == "commande") { for (int i = 1; i + 1 < a.Length; i += 2) { int q = Array.IndexOf(K, a[i]); if (q < 0) { Console.WriteLine("commande inconnue : " + a[i]); continue; } Evt(a[i], int.Parse(a[i + 1], C)); } for (int i = 0; i < 40; i++) Pompe(); Lire(); SimConnect_Close(h); return 0; }
        Directory.CreateDirectory(dossier); StringBuilder nom = new StringBuilder(); foreach (char c in avion) nom.Append(char.IsLetterOrDigit(c) && c < 128 ? c : '_'); string che = Path.Combine(dossier, prog + "_" + nom.ToString().Substring(0, Math.Min(40, nom.Length)) + "_" + DateTime.Now.ToString("HHmmss", C) + ".csv");
        f = new StreamWriter(che, false, new UTF8Encoding(false)); f.WriteLine("# avion : " + avion); List<string> t = new List<string>(); t.Add("phase"); foreach (string v in V) t.Add(v.Split(';')[0]); f.WriteLine(string.Join(",", t.ToArray()));
        if (Opt("spal", 1) < 0) sPal = -1; if (Opt("stan", 1) < 0) sTan = -1; if (Opt("srol", 1) < 0) sRol = -1;
        bool bien = prog == "etalonne" ? Etalonne() : prog == "sol" ? Sol() : prog == "frein" ? Frein() : prog == "moteur" ? LoiMoteur() : prog == "tire" ? Tire() : prog == "manoeuvre" ? Manoeuvre() : prog == "inversion" ? Inversion() : prog == "chute" ? Chute() : prog == "vol" ? Vol() : prog == "decollage" ? Decollage() : prog == "train" ? TrainEnVol() : prog == "atterrissage" ? Atterrissage() : false;
        gaz = 0; pal = 0; fg = fd = 1; for (int i = 0; i < 10 && vivant; i++) if (!Image()) break;
        tientGaz = tientPal = tientManche = tientFreins = false; Evt("PARKING_BRAKE_SET", 1); Evt("AXIS_LEFT_BRAKE_SET", -16383); Evt("AXIS_RIGHT_BRAKE_SET", -16383); if (vivant) for (int i = 0; i < 10; i++) if (!Pompe()) break;
        f.Dispose(); SimConnect_Close(h); Console.WriteLine((bien ? "termine : " : "interrompu : ") + che + "  (" + images + " images)"); return bien ? 0 : 1;
    }
}
