// Suit la position du personnage a pied dans le repere de l'avion : x a gauche, y en haut, z vers l'avant (metres, comme Camera.exe).
// Pieton.exe <duree s> [pas s]            suit
// Pieton.exe place x z cap                 pose le personnage (cap par rapport a l'avion : 0 = vers l'avant, 90 = vers la droite de l'avion)
using System;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
static class Pieton
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    static double[] A = new double[6], P = new double[6]; static bool va, vp;
    static IntPtr H; static readonly CultureInfo K = CultureInfo.InvariantCulture;
    static void Lit(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms);
        while (DateTime.Now < lim) { IntPtr p; uint t; if (SimConnect_GetNextDispatch(H, out p, out t) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; } if (Marshal.ReadInt32(p, 8) == 8) { uint r = (uint)Marshal.ReadInt32(p, 12); double[] v = r == 1 ? A : P; for (int i = 0; i < 6; i++) v[i] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40 + 8 * i)); if (r == 1) va = true; else vp = true; } }
    }
    static double[] Ou() { double N = (P[0] - A[0]) * 111120, E = (P[1] - A[1]) * 111120 * Math.Cos(A[0] * Math.PI / 180), c = A[3] * Math.PI / 180; return new double[] { -(E * Math.Cos(c) - N * Math.Sin(c)), N * Math.Cos(c) + E * Math.Sin(c) }; }
    // chaque ligne : libelle | x | z ; le personnage y est pose, la touche de marche est tenue par ailleurs, et l'on note son trajet
    static int Suite(string[] a)
    {
        SimConnect_AddToDataDefinition(H, 3, "PLANE LATITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(H, 3, "PLANE LONGITUDE", "degrees", 4, 0, 0xFFFFFFFF); Lit(700); double T = a.Length > 2 ? double.Parse(a[2], K) : 5;
        foreach (string l in System.IO.File.ReadAllLines(a[1]))
        {
            if (l.Trim() == "" || l.StartsWith("#")) continue; string[] m = l.Split('|'); double px = -double.Parse(m[1], K), pz = double.Parse(m[2], K), k = A[3] * Math.PI / 180, dn = pz * Math.Cos(k) - px * Math.Sin(k), de = pz * Math.Sin(k) + px * Math.Cos(k);
            SimConnect_SetDataOnSimObject(H, 3, 0xFFFFFF80, 0, 1, 16, new double[] { A[0] + dn / 111120, A[1] + de / (111120 * Math.Cos(A[0] * Math.PI / 180)) }); Lit(150);
            StringBuilder b = new StringBuilder(); double[] q = Ou(), av = q; double chemin = 0; int N = (int)(T / .5); for (int i = 0; i < N; i++) { Lit(500); double[] w = Ou(); double d = Math.Sqrt((w[0] - q[0]) * (w[0] - q[0]) + (w[1] - q[1]) * (w[1] - q[1])); chemin += d; if (i == N - 3) av = w; q = w; b.Append(string.Format(K, " ({0:0.00} {1:0.00})", w[0], w[1])); }
            double der = Math.Sqrt((q[0] - av[0]) * (q[0] - av[0]) + (q[1] - av[1]) * (q[1] - av[1]));
            Console.WriteLine(string.Format(K, "{0,-34} {1}  fin x {2:0.00} z {3:0.00}, derniere seconde {4:0.00} m, chemin {5:0.0} m{6}", m[0].Trim(), der < .12 ? "ARRETE" : der < 1.2 ? "GLISSE" : "LIBRE ", q[0], q[1], der, chemin, b)); Console.Out.Flush();
        }
        SimConnect_Close(H); return 0;
    }
    static int Main(string[] a)
    {
        CultureInfo C = CultureInfo.InvariantCulture; Console.OutputEncoding = new UTF8Encoding(false); IntPtr h; if (SimConnect_Open(out h, "Pieton", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        string[] n = { "PLANE LATITUDE;degrees", "PLANE LONGITUDE;degrees", "PLANE ALTITUDE;meters", "PLANE HEADING DEGREES TRUE;degrees", "PLANE PITCH DEGREES;degrees", "PLANE BANK DEGREES;degrees" };
        foreach (string s in n) { string[] m = s.Split(';'); SimConnect_AddToDataDefinition(h, 1, m[0], m[1], 4, 0, 0xFFFFFFFF); }
        SimConnect_RequestDataOnSimObject(h, 1, 1, 0, 3, 0, 0, 0, 0); SimConnect_RequestDataOnSimObject(h, 2, 1, 0xFFFFFF80, 3, 0, 0, 0, 0);
        if (a[0] == "suite") { H = h; return Suite(a); }
        bool place = a[0] == "place"; double px = 0, pz = 0, pc = 0; if (place) { px = -double.Parse(a[1], C); pz = double.Parse(a[2], C); pc = double.Parse(a[3], C); a = new string[] { "2.5", "0.5" }; }
        SimConnect_AddToDataDefinition(h, 3, "PLANE LATITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(h, 3, "PLANE LONGITUDE", "degrees", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(h, 4, "PLANE HEADING DEGREES TRUE", "degrees", 4, 0, 0xFFFFFFFF);
        double duree = double.Parse(a[0], C), pas = a.Length > 1 ? double.Parse(a[1], C) : .25; DateTime t0 = DateTime.Now, der = t0;
        while ((DateTime.Now - t0).TotalSeconds < duree)
        {
            IntPtr p; uint t; if (SimConnect_GetNextDispatch(h, out p, out t) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); }
            else { uint id = (uint)Marshal.ReadInt32(p, 8); if (id == 1) Console.WriteLine("refus du jeu : code " + Marshal.ReadInt32(p, 12) + ", rang " + Marshal.ReadInt32(p, 20)); if (id == 8) { uint r = (uint)Marshal.ReadInt32(p, 12); double[] v = r == 1 ? A : P; for (int i = 0; i < 6; i++) v[i] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40 + 8 * i)); if (r == 1) va = true; else vp = true; } }
            if (place && va && vp)
            {
                place = false; double k = A[3] * Math.PI / 180, dn = pz * Math.Cos(k) - px * Math.Sin(k), de = pz * Math.Sin(k) + px * Math.Cos(k);
                SimConnect_SetDataOnSimObject(h, 3, 0xFFFFFF80, 0, 1, 16, new double[] { A[0] + dn / 111120, A[1] + de / (111120 * Math.Cos(A[0] * Math.PI / 180)) });
                SimConnect_SetDataOnSimObject(h, 4, 0xFFFFFF80, 0, 1, 8, new double[] { (A[3] + pc + 720) % 360 });
            }
            if (va && vp && (DateTime.Now - der).TotalSeconds >= pas)
            {
                der = DateTime.Now; double N = (P[0] - A[0]) * 111120, E = (P[1] - A[1]) * 111120 * Math.Cos(A[0] * Math.PI / 180), c = A[3] * Math.PI / 180;
                double av = N * Math.Cos(c) + E * Math.Sin(c), dr = E * Math.Cos(c) - N * Math.Sin(c);
                Console.WriteLine(string.Format(C, "{0} x {1,7:0.00}  z {2,7:0.00}  haut {3,6:0.00}  cap/avion {4,6:0}", der.ToString("mm:ss.f"), -dr, av, P[2] - A[2], ((P[3] - A[3]) % 360 + 540) % 360 - 180)); Console.Out.Flush();
            }
        }
        SimConnect_Close(h); return 0;
    }
}
