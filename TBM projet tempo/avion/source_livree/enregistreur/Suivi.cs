// Suit des variables image par image et joue un petit scenario.
// Suivi.exe sortie.csv duree "NOM;unite" ... [a:2.5 K:EVENEMENT=valeur] [a:4 V:NOM;unite=valeur] [fin:NOM;unite>valeur]
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
static class Suivi
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint ev, string nom);
    [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent(IntPtr h, uint obj, uint ev, uint donnee, uint groupe, uint drapeaux);
    static int Main(string[] a)
    {
        CultureInfo I = CultureInfo.InvariantCulture; Console.OutputEncoding = new UTF8Encoding(false); IntPtr h; if (SimConnect_Open(out h, "Suivi", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        double duree = double.Parse(a[1], I), quand = 0; List<string> N = new List<string>(); List<object[]> S = new List<object[]>(); uint k = 0;
        for (int i = 2; i < a.Length; i++)
        {
            if (a[i].StartsWith("a:")) quand = double.Parse(a[i].Substring(2), I);
            else if (a[i].StartsWith("K:")) { int e = a[i].LastIndexOf('='); string n = a[i].Substring(2, e - 2); SimConnect_MapClientEventToSimEvent(h, 500 + k, n); S.Add(new object[] { quand, 'K', 500 + k, double.Parse(a[i].Substring(e + 1), I), n }); k++; }
            else if (a[i].StartsWith("V:")) { int e = a[i].LastIndexOf('='); string[] m = a[i].Substring(2, e - 2).Split(';'); SimConnect_AddToDataDefinition(h, 700 + k, m[0], m.Length > 1 ? m[1] : "number", 4, 0, 0xFFFFFFFF); S.Add(new object[] { quand, 'V', 700 + k, double.Parse(a[i].Substring(e + 1), I), m[0] }); k++; }
            else N.Add(a[i]);
        }
        for (int i = 0; i < N.Count; i++) { string[] m = N[i].Split(';'); SimConnect_AddToDataDefinition(h, 1, m[0], m.Length > 1 ? m[1] : "number", 4, 0, 0xFFFFFFFF); }
        SimConnect_RequestDataOnSimObject(h, 1, 1, 0, 3, 0, 0, 0, 0);
        StreamWriter f = new StreamWriter(a[0], false, new UTF8Encoding(false)); f.WriteLine("t;" + string.Join(";", N.ConvertAll(n => n.Split(';')[0]).ToArray())); DateTime d = DateTime.Now; int lignes = 0;
        while ((DateTime.Now - d).TotalSeconds < duree)
        {
            double t = (DateTime.Now - d).TotalSeconds;
            for (int i = S.Count - 1; i >= 0; i--) { }
            while (S.Count > 0 && (double)S[0][0] <= t)
            {
                object[] s = S[0]; S.RemoveAt(0); double v = (double)s[3]; Console.WriteLine("{0:0.00} s : {1} {2} = {3}", t, s[1], s[4], v.ToString(I));
                if ((char)s[1] == 'K') SimConnect_TransmitClientEvent(h, 0, (uint)s[2], unchecked((uint)(int)v), 1, 16); else SimConnect_SetDataOnSimObject(h, (uint)s[2], 0, 0, 1, 8, new double[] { v });
            }
            IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8); if (id == 1) Console.WriteLine("refus du jeu : code " + Marshal.ReadInt32(p, 12) + ", rang " + Marshal.ReadInt32(p, 20));
            if (id == 8 && Marshal.ReadInt32(p, 12) == 1) { StringBuilder b = new StringBuilder(t.ToString("0.000", I)); for (int i = 0; i < N.Count; i++) b.Append(';').Append(BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40 + 8 * i)).ToString("0.####", I)); f.WriteLine(b.ToString()); lignes++; }
        }
        f.Close(); SimConnect_Close(h); Console.WriteLine(lignes + " lignes"); return 0;
    }
}
