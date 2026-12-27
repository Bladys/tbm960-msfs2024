// Avion fige en l'air (ou libere), pour essayer a la souris les commandes de vol sans piloter.
// Fige.exe air <lat> <lon> <altitude ft> <cap> <vitesse kt>     place l'avion puis bloque position, altitude et assiette
// Fige.exe libre                                              debloque tout
using System;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Threading;
static class Fige
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, IntPtr donnees);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint ev, string nom);
    [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent(IntPtr h, uint obj, uint ev, uint donnee, uint groupe, uint drapeaux);
    static int Main(string[] a)
    {
        IntPtr h; if (SimConnect_Open(out h, "Fige", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        string[] E = { "FREEZE_LATITUDE_LONGITUDE_SET", "FREEZE_ALTITUDE_SET", "FREEZE_ATTITUDE_SET" }; for (uint i = 0; i < 3; i++) SimConnect_MapClientEventToSimEvent(h, 10 + i, E[i]);
        bool air = a[0] == "air"; CultureInfo C = CultureInfo.InvariantCulture;
        if (air)
        {
            SimConnect_AddToDataDefinition(h, 90, "Initial Position", null, 12, 0, 0xFFFFFFFF); IntPtr p = Marshal.AllocHGlobal(56);
            double[] v = { double.Parse(a[1], C), double.Parse(a[2], C), double.Parse(a[3], C), 0, 0, double.Parse(a[4], C) }; Marshal.Copy(v, 0, p, 6); Marshal.WriteInt32(p, 48, 0); Marshal.WriteInt32(p, 52, int.Parse(a[5]));
            SimConnect_SetDataOnSimObject(h, 90, 0, 0, 0, 56, p); Thread.Sleep(400);
        }
        for (uint i = 0; i < 3; i++) SimConnect_TransmitClientEvent(h, 0, 10 + i, air ? 1u : 0u, 1, 16);
        Thread.Sleep(400); SimConnect_Close(h); Console.WriteLine(air ? "fige en l'air" : "libere"); return 0;
    }
}
