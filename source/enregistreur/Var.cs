// Lit ou ecrit des variables de l'avion par SimConnect, y compris les variables locales "L:..."
// Var.exe lire "NOM;unite" ...            Var.exe ecrire "NOM;unite" valeur ["NOM;unite" valeur ...]
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
static class Var
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    static IntPtr h; static Dictionary<uint, double> x = new Dictionary<uint, double>();
    static void Pompe(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms);
        while (DateTime.Now < lim)
        {
            IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8); if (id == 1) Console.WriteLine("refus du jeu : code " + Marshal.ReadInt32(p, 12) + ", rang " + Marshal.ReadInt32(p, 20)); if (id == 8) x[(uint)Marshal.ReadInt32(p, 12)] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40));
        }
    }
    static int Main(string[] a)
    {
        Console.OutputEncoding = new UTF8Encoding(false); if (SimConnect_Open(out h, "Variables", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        bool ec = a[0] == "ecrire"; List<string> N = new List<string>(); List<double> V = new List<double>(); for (int i = 1; i < a.Length; i++) { N.Add(a[i]); if (ec) V.Add(double.Parse(a[++i], CultureInfo.InvariantCulture)); }
        for (uint i = 0; i < N.Count; i++) { string[] m = N[(int)i].Split(';'); SimConnect_AddToDataDefinition(h, 10 + i, m[0], m.Length > 1 ? m[1] : "number", 4, 0, 0xFFFFFFFF); }
        Pompe(300); for (uint i = 0; i < N.Count; i++) SimConnect_RequestDataOnSimObject(h, 10 + i, 10 + i, 0, 3, 0, 0, 0, 0); Pompe(500);
        for (uint i = 0; i < N.Count; i++) Console.WriteLine("{0} = {1}", N[(int)i], x.ContainsKey(10 + i) ? x[10 + i].ToString("0.####", CultureInfo.InvariantCulture) : "?");
        if (ec) { for (uint i = 0; i < N.Count; i++) SimConnect_SetDataOnSimObject(h, 10 + i, 0, 0, 1, 8, new double[] { V[(int)i] }); Pompe(700); for (uint i = 0; i < N.Count; i++) Console.WriteLine("  apres : {0} = {1}", N[(int)i], x.ContainsKey(10 + i) ? x[10 + i].ToString("0.####", CultureInfo.InvariantCulture) : "?"); }
        SimConnect_Close(h); return 0;
    }
}
