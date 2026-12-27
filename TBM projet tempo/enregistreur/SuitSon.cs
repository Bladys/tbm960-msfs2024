// Note en continu ce qui commande les sons de l'avion. Lecture seule. SuitSon.exe <fichier.csv> <minutes max>   (s'arrete quand le jeu se ferme)
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Runtime.InteropServices; using System.Text; using System.Threading;
static class SuitSon
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    static readonly string[] N = { "camera;CAMERA STATE;enum", "vue;CAMERA SUBSTATE;enum", "ng;TURB ENG N1:1;percent", "np;PROP RPM:1;rpm", "couple;ENG TORQUE:1;foot pounds", "manette;GENERAL ENG THROTTLE LEVER POSITION:1;percent", "combustion;GENERAL ENG COMBUSTION:1;bool",
        "demarreur;GENERAL ENG STARTER ACTIVE:1;bool", "etincelle;TURB ENG IS IGNITING:1;bool", "vi;AIRSPEED INDICATED;knots", "vs;GROUND VELOCITY;knots", "sol;SIM ON GROUND;bool", "train;GEAR TOTAL PCT EXTENDED;percent", "volets;TRAILING EDGE FLAPS LEFT PERCENT;percent",
        "alti;PLANE ALT ABOVE GROUND;feet", "vario;VERTICAL SPEED;feet per minute", "decrochage;STALL WARNING;bool", "survitesse;OVERSPEED WARNING;bool", "avionique;CIRCUIT ON:4;bool", "pompe;FUELSYSTEM PUMP ACTIVE:1;bool", "masse;TOTAL WEIGHT;pounds", "frein_g;BRAKE LEFT POSITION;percent",
        "frein_d;BRAKE RIGHT POSITION;percent", "frein_parc;BRAKE PARKING POSITION;percent", "g;G FORCE;gforce", "roulis;PLANE BANK DEGREES;degrees", "tangage;PLANE PITCH DEGREES;degrees", "pause;SIMULATION RATE;number" };
    static int Main(string[] a)
    {
        DateTime fin = DateTime.UtcNow.AddMinutes(double.Parse(a[1], CultureInfo.InvariantCulture)); IntPtr h;
        while (SimConnect_Open(out h, "SuitSon", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { if (DateTime.UtcNow > fin) return 2; Thread.Sleep(3000); }
        double[] v = new double[N.Length]; uint k = 0; foreach (string n in N) { string[] m = n.Split(';'); SimConnect_AddToDataDefinition(h, 10 + k, m[1], m[2], 4, 0, 0xFFFFFFFF); k++; }
        for (uint i = 0; i < k; i++) SimConnect_RequestDataOnSimObject(h, 10 + i, 10 + i, 0, 3, 0, 0, 0, 0);                      // a chaque image du jeu
        using (StreamWriter w = new StreamWriter(a[0], false, new UTF8Encoding(false)))
        {
            w.Write("utc_ms"); foreach (string n in N) w.Write("," + n.Split(';')[0]); w.WriteLine(); DateTime suite = DateTime.UtcNow; bool vu = false;
            while (DateTime.UtcNow < fin)
            {
                IntPtr p; uint t; while (SimConnect_GetNextDispatch(h, out p, out t) == 0 && p != IntPtr.Zero)
                {
                    uint id = (uint)Marshal.ReadInt32(p, 8); if (id == 3) { w.Flush(); return 0; }                                     // le jeu se ferme
                    if (id == 8) { uint d = (uint)Marshal.ReadInt32(p, 12) - 10; if (d < k) { byte[] b = new byte[8]; Marshal.Copy(new IntPtr(p.ToInt64() + 40), b, 0, 8); v[d] = BitConverter.ToDouble(b, 0); vu = true; } }
                }
                if (DateTime.UtcNow >= suite && vu) { StringBuilder s = new StringBuilder(); s.Append((long)(DateTime.UtcNow - new DateTime(1970, 1, 1)).TotalMilliseconds); foreach (double x in v) s.Append(',').Append(x.ToString("0.###", CultureInfo.InvariantCulture)); w.WriteLine(s); w.Flush(); suite = DateTime.UtcNow.AddMilliseconds(200); }
                Thread.Sleep(10);
            }
        }
        SimConnect_Close(h); return 0;
    }
}
