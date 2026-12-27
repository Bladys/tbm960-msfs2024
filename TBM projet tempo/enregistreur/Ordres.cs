// Envoie au jeu, un par un, les ordres du poste simple et verifie que l'avion les suit.
// Ordres.exe <liste.txt>      une ligne : libelle | EVENEMENT ou - | v0 | v1 | VARIABLE;unite | valeur attendue | ecart admis | attente maximale en s
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

static class Ordres
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint ev, string nom);
    [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent_EX1(IntPtr h, uint obj, uint ev, uint groupe, uint drapeaux, uint d0, uint d1, uint d2, uint d3, uint d4);
    static readonly CultureInfo C = CultureInfo.InvariantCulture;
    static IntPtr h; static double[] x; static int nv; static readonly List<string> noms = new List<string>();

    static bool Pompe(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms); bool vu = false;
        while (DateTime.Now < lim)
        {
            IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8);
            if (id == 3) { Console.WriteLine("le jeu s'est ferme"); Environment.Exit(3); }
            if (id == 1) Console.WriteLine("    refus du jeu : code " + Marshal.ReadInt32(p, 12) + ", envoi " + Marshal.ReadInt32(p, 16) + ", rang " + Marshal.ReadInt32(p, 20));
            if (id == 8) { int nb = Marshal.ReadInt32(p, 36); for (int i = 0; i < nb; i++) { int c = Marshal.ReadInt32(p, 40 + 12 * i); if (c >= 0 && c < x.Length) x[c] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 44 + 12 * i)); } vu = true; }
        }
        return vu;
    }

    static int Main(string[] a)
    {
        Console.OutputEncoding = new UTF8Encoding(false); if (SimConnect_Open(out h, "Ordres du poste", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        List<string[]> L = new List<string[]>(); Dictionary<string, int> rang = new Dictionary<string, int>(), ev = new Dictionary<string, int>();
        foreach (string l in File.ReadAllLines(a[0], Encoding.UTF8)) { if (l.Trim() == "" || l.StartsWith("#")) continue; string[] c = l.Split('|'); for (int i = 0; i < c.Length; i++) c[i] = c[i].Trim(); L.Add(c); if (!rang.ContainsKey(c[4])) { rang[c[4]] = nv; string[] u = c[4].Split(';'); SimConnect_AddToDataDefinition(h, 1, u[0], u[1], 4, 0, (uint)nv); nv++; } if (c[1] != "-" && !ev.ContainsKey(c[1])) { ev[c[1]] = ev.Count; SimConnect_MapClientEventToSimEvent(h, (uint)(100 + ev[c[1]]), c[1]); } }
        x = new double[nv]; for (int i = 0; i < nv; i++) x[i] = double.NaN;
        SimConnect_RequestDataOnSimObject(h, 1, 1, 0, 3, 2, 0, 0, 0); Pompe(1500); int bon = 0, faux = 0;      // image par image, format etiquete
        foreach (string[] c in L)
        {
            int v = rang[c[4]]; double avant = x[v], but = double.Parse(c[5], C), tol = double.Parse(c[6], C), att = double.Parse(c[7], C); DateTime t0 = DateTime.Now;
            if (c[1] != "-") SimConnect_TransmitClientEvent_EX1(h, 0, (uint)(100 + ev[c[1]]), 1, 16, unchecked((uint)int.Parse(c[2], C)), unchecked((uint)int.Parse(c[3], C)), 0, 0, 0);
            bool ok = false; Pompe(250); while ((DateTime.Now - t0).TotalSeconds < att) { if (Math.Abs(x[v] - but) <= tol) { ok = true; break; } Pompe(100); } double dt = (DateTime.Now - t0).TotalSeconds; if (ok) { Pompe(500); if (Math.Abs(x[v] - but) > tol && c[1] != "-") ok = false; }
            if (ok) bon++; else faux++; Console.WriteLine("{0} {1,-46} {2,-30} {3,8} {4,4}   {5,-40} {6,9:0.###} -> {7,9:0.###}  attendu {8}  ({9:0.0} s)", ok ? "OK  " : "FAUX", c[0], c[1], c[2], c[3], c[4].Split(';')[0], avant, x[v], c[5], dt);
        }
        Console.WriteLine("{0} justes, {1} faux", bon, faux); SimConnect_Close(h); return faux > 0 ? 1 : 0;
    }
}
