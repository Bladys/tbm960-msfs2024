// Essaie une suite de luminosites a plusieurs heures ; l'etape est choisie par la place de la souris (x = 1100 + 12 i dans une image de 1456 de large)
// Balai.exe etapes.txt     une ligne : heure locale en heures (ou -) ; luminosite (ou -)
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Runtime.InteropServices; using System.Threading;
static class Balai
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_RequestDataOnSimObject(IntPtr h, uint req, uint def, uint obj, int periode, uint drapeaux, uint origine, uint intervalle, uint limite);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint ev, string nom);
    [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent_EX1(IntPtr h, uint obj, uint ev, uint groupe, uint drapeaux, uint d0, uint d1, uint d2, uint d3, uint d4);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    [DllImport("user32.dll")] static extern bool GetCursorPos(out P p); struct P { public int x, y; }
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware(); [DllImport("user32.dll")] static extern int GetSystemMetrics(int n);
    static readonly CultureInfo C = CultureInfo.InvariantCulture; static double[] x = new double[4];
    static int Main(string[] a)
    {
        SetProcessDPIAware(); double k = GetSystemMetrics(0) / 1456.0; IntPtr h; if (SimConnect_Open(out h, "Balai", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        List<string[]> E = new List<string[]>(); foreach (string l in File.ReadAllLines(a[0])) if (l.Trim() != "") E.Add(l.Split(';'));
        string[] V = { "LOCAL TIME;hours", "TIME OF DAY;Enum", "AMBIENT LIGHT SENSOR;Number", "L:1:TBM960_LUM_ECRANS;number" }; for (int i = 0; i < 4; i++) SimConnect_AddToDataDefinition(h, 1, V[i].Split(';')[0], V[i].Split(';')[1], 4, 0, 0xFFFFFFFF);
        SimConnect_AddToDataDefinition(h, 10, "L:1:TBM960_LUM_ECRANS", "number", 4, 0, 0xFFFFFFFF); SimConnect_MapClientEventToSimEvent(h, 100, "ZULU_HOURS_SET"); SimConnect_MapClientEventToSimEvent(h, 101, "ZULU_MINUTES_SET"); SimConnect_RequestDataOnSimObject(h, 1, 1, 0, 3, 0, 0, 0, 0);
        int cour = -1; string heure = ""; DateTime fin = DateTime.Now.AddSeconds(280); Console.WriteLine("pret, " + E.Count + " etapes, echelle " + k.ToString("0.000", C)); Console.Out.Flush();
        while (DateTime.Now < fin)
        {
            IntPtr p; uint n; while (SimConnect_GetNextDispatch(h, out p, out n) == 0 && p != IntPtr.Zero) { uint id = (uint)Marshal.ReadInt32(p, 8); if (id == 3) return 3; if (id == 8) for (int i = 0; i < 4; i++) x[i] = BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, 40 + 8 * i)); }
            P c; GetCursorPos(out c); double X = c.x / k, Y = c.y / k; int e = Y > 560 && Y < 800 ? (int)Math.Round((X - 1100) / 12) : -1; if (e >= E.Count) e = -1; if (Y < 6) break;
            if (e != cour)
            {
                if (cour >= 0) { Console.WriteLine("etape {0,2} : heure {1:0.00}  moment {2:0}  capteur {3:0.###}  luminosite voulue {4} relue {5:0.####}", cour, x[0], x[1], x[2], E[cour][1], x[3]); Console.Out.Flush(); }
                cour = e; if (e >= 0 && E[e][0].Trim() != "-" && E[e][0] != heure) { heure = E[e][0]; double z = (double.Parse(heure, C) + 4) % 24; SimConnect_TransmitClientEvent_EX1(h, 0, 100, 1, 16, (uint)Math.Floor(z), 0, 0, 0, 0); SimConnect_TransmitClientEvent_EX1(h, 0, 101, 1, 16, (uint)Math.Round((z - Math.Floor(z)) * 60), 0, 0, 0, 0); }
            }
            if (cour >= 0 && E[cour][1].Trim() != "-") SimConnect_SetDataOnSimObject(h, 10, 0, 0, 1, 8, new double[] { double.Parse(E[cour][1], C) });
            Thread.Sleep(4);
        }
        SimConnect_Close(h); return 0;
    }
}
