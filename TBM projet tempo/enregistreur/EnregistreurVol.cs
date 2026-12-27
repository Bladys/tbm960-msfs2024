// Enregistreur de vol pour MSFS 2024 : lit les variables de l'avion pilote et les ecrit dans un fichier texte (csv).
// Il ne fait que lire : aucune commande n'est envoyee au jeu.   EnregistreurVol.exe <dossier des vols> [essai]
// Compile avec le compilateur C# livre avec Windows (C# 5) : voir fabriquer.cmd. SimConnect.dll vient du SDK de MSFS 2024.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

static class Enregistreur
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetLastSentPacketID(IntPtr h, out uint id);

    const int FLOAT64 = 4, STRING256 = 9, PERIODE_IMAGE_SIM = 3, PERIODE_SECONDE = 4;      // rangs dans les enumerations de SimConnect.h
    const uint SANS_ID = 0xFFFFFFFF, ETIQUETE = 2;                                       // donnees livrees par couples (rang, valeur) : une variable refusee laisse sa colonne vide sans decaler les autres
    const double PAS = .1;                                  // une ligne tous les dixiemes de seconde du simulateur

    // colonne du fichier ; variable du simulateur ; unite
    static readonly string[] V = {
        "t;ABSOLUTE TIME;seconds", "au_sol;SIM ON GROUND;bool", "vitesse_sim;SIMULATION RATE;number", "pilote_auto;AUTOPILOT MASTER;bool",
        "alt_ft;PLANE ALTITUDE;feet", "hauteur_ft;PLANE ALT ABOVE GROUND;feet", "alt_pression_ft;PRESSURE ALTITUDE;feet", "alt_indiquee_ft;INDICATED ALTITUDE;feet",
        "ias_kt;AIRSPEED INDICATED;knots", "tas_kt;AIRSPEED TRUE;knots", "mach;AIRSPEED MACH;mach", "vsol_kt;GROUND VELOCITY;knots", "vario_fpm;VERTICAL SPEED;feet per minute",
        "tangage_deg;PLANE PITCH DEGREES;degrees", "roulis_deg;PLANE BANK DEGREES;degrees", "cap_deg;PLANE HEADING DEGREES TRUE;degrees", "alpha_deg;INCIDENCE ALPHA;degrees", "beta_deg;INCIDENCE BETA;degrees",
        "p_dps;ROTATION VELOCITY BODY Z;degrees per second", "q_dps;ROTATION VELOCITY BODY X;degrees per second", "r_dps;ROTATION VELOCITY BODY Y;degrees per second",
        "ax_fps2;ACCELERATION BODY X;feet per second squared", "ay_fps2;ACCELERATION BODY Y;feet per second squared", "az_fps2;ACCELERATION BODY Z;feet per second squared", "g;G FORCE;gforce",
        "masse_lb;TOTAL WEIGHT;pounds", "carburant_lb;FUEL TOTAL QUANTITY WEIGHT;pounds", "centrage_pct;CG PERCENT;percent",
        "moi_tangage;TOTAL WEIGHT PITCH MOI;slugs feet squared", "moi_roulis;TOTAL WEIGHT ROLL MOI;slugs feet squared", "moi_lacet;TOTAL WEIGHT YAW MOI;slugs feet squared",
        "temp_c;AMBIENT TEMPERATURE;celsius", "pression_inhg;AMBIENT PRESSURE;inHg", "densite;AMBIENT DENSITY;slugs per cubic feet", "vent_kt;AMBIENT WIND VELOCITY;knots", "vent_deg;AMBIENT WIND DIRECTION;degrees",
        "manche_y;YOKE Y POSITION;position", "manche_x;YOKE X POSITION;position", "palonnier;RUDDER PEDAL POSITION;position", "profondeur_deg;ELEVATOR DEFLECTION;degrees", "aileron_deg;AILERON AVERAGE DEFLECTION;degrees", "direction_deg;RUDDER DEFLECTION;degrees",
        "trim_prof_deg;ELEVATOR TRIM POSITION;degrees", "trim_prof_pct;ELEVATOR TRIM PCT;percent over 100", "trim_ail_pct;AILERON TRIM PCT;percent over 100", "trim_dir_pct;RUDDER TRIM PCT;percent over 100",
        "volets_cran;FLAPS HANDLE INDEX;number", "volets_deg;TRAILING EDGE FLAPS LEFT ANGLE;degrees", "train;GEAR TOTAL PCT EXTENDED;percent over 100", "frein_g;BRAKE LEFT POSITION;position", "frein_d;BRAKE RIGHT POSITION;position", "frein_parc;BRAKE PARKING POSITION;bool",
        "roue_av_deg;GEAR CENTER STEER ANGLE;degrees", "enfoncement_av;CONTACT POINT COMPRESSION:0;percent over 100", "enfoncement_g;CONTACT POINT COMPRESSION:1;percent over 100", "enfoncement_d;CONTACT POINT COMPRESSION:2;percent over 100",
        "manette;GENERAL ENG THROTTLE LEVER POSITION:1;percent", "ng_pct;TURB ENG N1:1;percent", "itt_c;TURB ENG ITT:1;celsius", "couple_ftlb;ENG TORQUE:1;foot pounds", "np_tr_min;PROP RPM:1;rpm", "pas_deg;PROP BETA:1;degrees",
        "traction_lb;PROP THRUST:1;pounds", "poussee_jet_lb;TURB ENG JET THRUST:1;pounds", "debit_pph;TURB ENG FUEL FLOW PPH:1;pounds per hour", "combustion;GENERAL ENG COMBUSTION:1;bool",
        "decrochage;STALL WARNING;bool", "alpha_decr_deg;STALL ALPHA;degrees", "alpha_zero_deg;ZERO LIFT ALPHA;degrees", "cl_alpha;LINEAR CL ALPHA;per radian", "q_psf;DYNAMIC PRESSURE;pounds per square foot",
        "surface_ft2;WING AREA;square feet", "envergure_ft;WING SPAN;feet", "vs0_kt;DESIGN SPEED VS0;knots", "vs1_kt;DESIGN SPEED VS1;knots", "vc_kt;DESIGN SPEED VC;knots" };

    static readonly CultureInfo C = CultureInfo.InvariantCulture;
    static readonly Dictionary<uint, string> envois = new Dictionary<uint, string>();
    static StreamWriter f; static string avion = "", chemin = ""; static double dernier = double.NaN; static long lignes;

    static string Colonne(string v) { return v.Split(';')[0]; }

    static int Rang(string nom) { for (int i = 0; i < V.Length; i++) if (Colonne(V[i]) == nom) return i; throw new ArgumentException(nom); }

    static void Ferme() { if (f == null) return; f.Dispose(); f = null; Console.WriteLine("  fichier termine : " + chemin + " (" + lignes + " lignes)"); }

    static void Ouvre(string dossier)
    {
        Ferme(); StringBuilder n = new StringBuilder(); foreach (char c in avion.Length > 0 ? avion : "avion") n.Append(char.IsLetterOrDigit(c) && c < 128 ? c : '_');
        chemin = Path.Combine(dossier, DateTime.Now.ToString("yyyy-MM-dd_HHmmss", C) + "_" + n.ToString().Substring(0, Math.Min(40, n.Length)) + ".csv"); lignes = 0;
        f = new StreamWriter(chemin, false, new UTF8Encoding(false)); f.WriteLine("# avion : " + avion); List<string> t = new List<string>(); foreach (string v in V) t.Add(Colonne(v)); f.WriteLine(string.Join(",", t.ToArray()));
        Console.WriteLine("Enregistrement en cours : " + avion);
    }

    static bool Recoit(IntPtr p, string dossier)
    {
        uint id = (uint)Marshal.ReadInt32(p, 8);                                                 // SIMCONNECT_RECV : taille, version, identifiant
        if (id == 3) return false;                                                                // le jeu se ferme
        if (id == 1) { uint e = (uint)Marshal.ReadInt32(p, 12), s = (uint)Marshal.ReadInt32(p, 16); string q; envois.TryGetValue(s, out q); Console.WriteLine("  variable refusee par le jeu : " + (q ?? "envoi " + s) + " (code " + e + ")"); }
        if (id != 8) return true;
        uint demande = (uint)Marshal.ReadInt32(p, 12); IntPtr d = new IntPtr(p.ToInt64() + 40);   // 10 mots de 4 octets avant les donnees
        if (demande == 2) { string t = Marshal.PtrToStringAnsi(d); if (t != avion || f == null) { avion = t; dernier = double.NaN; Ouvre(dossier); } return true; }
        if (f == null) return true;
        double[] x = new double[V.Length]; for (int i = 0; i < x.Length; i++) x[i] = double.NaN; int nb = Marshal.ReadInt32(p, 36); byte[] o = new byte[12 * nb]; Marshal.Copy(d, o, 0, o.Length);
        for (int i = 0; i < nb; i++) { int q = BitConverter.ToInt32(o, 12 * i); if (q >= 0 && q < x.Length) x[q] = BitConverter.ToDouble(o, 12 * i + 4); }
        if (!double.IsNaN(dernier) && x[0] - dernier < PAS && x[0] >= dernier) return true;
        dernier = x[0]; StringBuilder l = new StringBuilder(); for (int i = 0; i < x.Length; i++) { if (i > 0) l.Append(','); if (!double.IsNaN(x[i])) l.Append(x[i].ToString(i == 0 ? "F3" : "G7", C)); }
        f.WriteLine(l.ToString()); lignes++;
        if (lignes % 50 == 0) { f.Flush(); Console.Title = "Enregistreur de vol : " + (lignes / 600) + " min"; Console.Write("\r  {0,6:0} kt  {1,7:0} ft  {2,6:0} ft/min  couple {3,5:0} ft.lb   ", x[Rang("ias_kt")], x[Rang("alt_ft")], x[Rang("vario_fpm")], x[Rang("couple_ftlb")]); }
        return true;
    }

    static int Main(string[] a)
    {
        string dossier = a.Length > 0 ? a[0] : Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "vols"); bool essai = a.Length > 1 && a[1] == "essai"; Directory.CreateDirectory(dossier);
        Console.OutputEncoding = Encoding.UTF8; Console.WriteLine("Enregistreur de vol. Il lit seulement, il ne commande rien. Ferme cette fenetre pour arreter."); bool dit = false;
        while (true)
        {
            IntPtr h; int r = SimConnect_Open(out h, "Enregistreur de vol", IntPtr.Zero, 0, IntPtr.Zero, 0);
            if (r != 0) { if (essai) { Console.WriteLine("essai : le jeu ne repond pas (0x" + r.ToString("X8") + "), " + V.Length + " variables pretes"); return 0; } if (!dit) { Console.WriteLine("J'attends le jeu..."); dit = true; } Thread.Sleep(3000); continue; }
            dit = false; Console.WriteLine("Relie au jeu. J'attends que tu sois dans l'avion.");
            for (int i = 0; i < V.Length; i++) { string[] k = V[i].Split(';'); SimConnect_AddToDataDefinition(h, 1, k[1], k[2], FLOAT64, 0, (uint)i); uint n; SimConnect_GetLastSentPacketID(h, out n); envois[n] = k[1] + ", " + k[2]; }
            SimConnect_AddToDataDefinition(h, 2, "TITLE", null, STRING256, 0, SANS_ID); SimConnect_RequestDataOnSimObject(h, 2, 2, 0, PERIODE_SECONDE, 0, 0, 0, 0); SimConnect_RequestDataOnSimObject(h, 1, 1, 0, PERIODE_IMAGE_SIM, ETIQUETE, 0, 0, 0);
            bool vivant = true; int vides = 0;
            while (vivant)
            {
                IntPtr p; uint t; int s = SimConnect_GetNextDispatch(h, out p, out t);
                if (s == 0 && p != IntPtr.Zero) { vides = 0; vivant = Recoit(p, dossier); } else { Thread.Sleep(5); if (s != 0 && s != unchecked((int)0x80004005)) vivant = false; vides++; }
            }
            Ferme(); avion = ""; SimConnect_Close(h); Console.WriteLine("Le jeu s'est ferme."); if (essai) return 0;
        }
    }
}
