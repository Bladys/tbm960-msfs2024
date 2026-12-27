// Postes de stationnement d'un aerodrome, par la demande officielle de SimConnect, et mise en place de l'avion sur l'un d'eux.
// Postes.exe liste TFFR            numero d'ordre, nom, numero, type, rayon, cap, latitude, longitude
// Postes.exe place TFFR <ordre>    pose l'avion sur le poste
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
static class Postes
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, IntPtr donnees);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToFacilityDefinition(IntPtr h, uint def, string champ);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_RequestFacilityData(IntPtr h, uint def, uint req, string oaci, string region);
    static readonly CultureInfo C = CultureInfo.InvariantCulture;
    struct Poste { public int type, nom, suffixe, numero; public float cap, rayon, x, z; }
    static double lat, lon; static bool aero, fini; static List<Poste> L = new List<Poste>(); static IntPtr h;
    static double D(IntPtr p, int o) { return BitConverter.Int64BitsToDouble(Marshal.ReadInt64(p, o)); }
    static float F(IntPtr p, int o) { return BitConverter.ToSingle(BitConverter.GetBytes(Marshal.ReadInt32(p, o)), 0); }
    static void Pompe(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms);
        while (DateTime.Now < lim && !fini)
        {
            IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(2); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8);
            if (id == 1) Console.WriteLine("refus du jeu : code " + Marshal.ReadInt32(p, 12) + ", rang " + Marshal.ReadInt32(p, 20));
            else if (id == 29) fini = true;
            else if (id == 28)
            {   // entete 12 octets, puis 7 mots, puis les champs demandes
                int o = 40;
                if (!aero) { lat = D(p, o); lon = D(p, o + 8); aero = true; }
                else { Poste q = new Poste(); q.type = Marshal.ReadInt32(p, o); q.nom = Marshal.ReadInt32(p, o + 4); q.suffixe = Marshal.ReadInt32(p, o + 8); q.numero = Marshal.ReadInt32(p, o + 12); q.cap = F(p, o + 16); q.rayon = F(p, o + 20); q.x = F(p, o + 24); q.z = F(p, o + 28); L.Add(q); }
            }
        }
    }
    static int Main(string[] a)
    {
        Console.OutputEncoding = new UTF8Encoding(false); if (SimConnect_Open(out h, "Postes", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        foreach (string c in new string[] { "OPEN AIRPORT", "LATITUDE", "LONGITUDE", "OPEN TAXI_PARKING", "TYPE", "NAME", "SUFFIX", "NUMBER", "HEADING", "RADIUS", "BIAS_X", "BIAS_Z", "CLOSE TAXI_PARKING", "CLOSE AIRPORT" }) SimConnect_AddToFacilityDefinition(h, 50, c);
        SimConnect_RequestFacilityData(h, 50, 60, a[1], ""); Pompe(8000);
        Console.WriteLine("{0} : {1:0.000000} {2:0.000000}, {3} postes", a[1], lat, lon, L.Count);
        Func<Poste, double[]> pos = delegate(Poste q) { return new double[] { lat + q.z / 111120.0, lon + q.x / (111120.0 * Math.Cos(lat * Math.PI / 180)) }; };
        if (a[0] == "liste") for (int i = 0; i < L.Count; i++) { double[] r = pos(L[i]); Console.WriteLine(string.Format(C, "{0,3}  nom {1,2}  n {2,3}  type {3,2}  rayon {4,5:0.0} m  cap {5,5:0.0}  {6:0.000000} {7:0.000000}", i, L[i].nom, L[i].numero, L[i].type, L[i].rayon, L[i].cap, r[0], r[1])); }
        else
        {
            Poste q = L[int.Parse(a[2])]; double[] r = pos(q); SimConnect_AddToDataDefinition(h, 90, "Initial Position", null, 12, 0, 0xFFFFFFFF);
            IntPtr p = Marshal.AllocHGlobal(56); double[] v = { r[0], r[1], 0, 0, 0, a.Length > 3 ? double.Parse(a[3], C) : q.cap }; Marshal.Copy(v, 0, p, 6); Marshal.WriteInt32(p, 48, 1); Marshal.WriteInt32(p, 52, 0);
            SimConnect_SetDataOnSimObject(h, 90, 0, 0, 0, 56, p); fini = false; Pompe(1500); Console.WriteLine(string.Format(C, "pose au poste {0} : {1:0.000000} {2:0.000000} cap {3:0}", a[2], v[0], v[1], v[5]));
        }
        SimConnect_Close(h); return 0;
    }
}
