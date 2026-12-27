// Place la camera du jeu ou l'on veut, par la commande officielle SimConnect (MSFS 2024, "Camera API").
// Camera.exe noms                      liste les vues definies par l'avion
// Camera.exe suit <fichier>            suit un fichier d'ordres : chaque fois qu'il change, sa derniere ligne est executee
//    vue <Titre>                       une vue de cameras.cfg
//    pose x y z tx ty tz fov_deg       oeil et point vise, metres, repere de l'avion (x a droite, y en haut, z vers l'avant)
//    pbh x y z tangage roulis cap fov_deg
//    choix TYPE INDEX                  la vue choisie par le jeu lui-meme (2 = instruments), camera rendue ; les bascules des vues jouent
//    fin                               rend la camera et s'arrete
using System;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

static class Camera
{
    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    struct Donnees { public double x, y, z; public int refPos; public uint objPos; public double tx, ty, tz; public float tangage, roulis, cap; public int refRot; public uint objRot; public double fov; }
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_CameraAcquire(IntPtr h, string client);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_CameraRelease(IntPtr h, string vue);
    [DllImport("SimConnect.dll")] static extern int SimConnect_CameraSet(IntPtr h, Donnees d, uint masque);
    [DllImport("SimConnect.dll")] static extern int SimConnect_EnumerateCameraDefinitions(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_CameraSetUsingCameraDefinition(IntPtr h, string titre);
    [DllImport("SimConnect.dll")] static extern int SimConnect_CameraEnableFlag(IntPtr h, uint drapeau);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    static bool prise;
    static readonly CultureInfo C = CultureInfo.InvariantCulture; static IntPtr h; static int etat = -1; static bool jeu;

    static void Pompe(int ms)
    {
        DateTime lim = DateTime.Now.AddMilliseconds(ms);
        while (DateTime.Now < lim)
        {
            IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(3); continue; }
            uint id = (uint)Marshal.ReadInt32(p, 8);
            if (id == 3) { Console.WriteLine("le jeu s'est ferme"); Environment.Exit(3); }
            else if (id == 1) Console.WriteLine("refus du jeu : code " + Marshal.ReadInt32(p, 12));
            else if (n == 20 && id > 30) { etat = Marshal.ReadInt32(p, 12); jeu = Marshal.ReadInt32(p, 16) != 0; Console.WriteLine("camera : " + (etat == 0 ? "pas a moi" : etat == 1 ? "a moi" : etat == 2 ? "prise par un autre" : "interdite par le joueur") + (jeu ? ", le jeu la tient" : "")); }
            else if (n > 28 && (n - 28) % 256 == 0) { int nb = (int)((n - 28) / 256); for (int i = 0; i < nb; i++) Console.WriteLine("vue : " + Marshal.PtrToStringAnsi(new IntPtr(p.ToInt64() + 28 + 256 * i))); }
            else if (id != 2) Console.WriteLine("message " + id + ", " + n + " octets");
        }
    }

    static void Ordre(string l)
    {
        string[] m = l.Trim().Split(new char[] { ' ' }, 2); int r = -1;
        if (m[0] == "choix")
        {
            if (prise) { SimConnect_CameraRelease(h, ""); prise = false; Pompe(1000); }
            string[] k = m[1].Trim().Split(' '); double[] v = { double.Parse(k[0], C), double.Parse(k[1], C) }; r = SimConnect_SetDataOnSimObject(h, 7, 0, 0, 0, 16, v); Console.WriteLine(l.Trim() + "  -> " + r); Console.Out.Flush(); return;
        }
        if (!prise) { SimConnect_CameraAcquire(h, "Inspection"); prise = true; Pompe(1200); SimConnect_CameraEnableFlag(h, 1); Pompe(200); }
        if (m[0] == "vue") r = SimConnect_CameraSetUsingCameraDefinition(h, m[1].Trim());
        else
        {
            double[] v = Array.ConvertAll(m[1].Split(new char[] { ' ' }, StringSplitOptions.RemoveEmptyEntries), s => double.Parse(s, C)); Donnees d = new Donnees(); d.x = v[0]; d.y = v[1]; d.z = v[2]; d.refPos = 1; d.refRot = 1;
            if (m[0] == "pose") { d.tx = v[3]; d.ty = v[4]; d.tz = v[5]; d.fov = v[6] * Math.PI / 180; r = SimConnect_CameraSet(h, d, 1 | 4 | 8); }
            else { d.tangage = (float)v[3]; d.roulis = (float)v[4]; d.cap = (float)v[5]; d.fov = v[6] * Math.PI / 180; r = SimConnect_CameraSet(h, d, 1 | 2 | 8); }
        }
        Console.WriteLine(l.Trim() + "  -> " + (r == 0 ? "envoye" : "echec " + r.ToString("X"))); Console.Out.Flush();
    }

    static int Main(string[] a)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        if (SimConnect_Open(out h, "Camera d'inspection", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        Pompe(500);
        if (a[0] == "noms") { SimConnect_EnumerateCameraDefinitions(h); Pompe(3000); SimConnect_Close(h); return 0; }
        SimConnect_AddToDataDefinition(h, 7, "CAMERA VIEW TYPE AND INDEX:0", "Enum", 4, 0, 0xFFFFFFFF); SimConnect_AddToDataDefinition(h, 7, "CAMERA VIEW TYPE AND INDEX:1", "Number", 4, 0, 0xFFFFFFFF); string vu = null;
        while (true)
        {
            string s = null; try { if (File.Exists(a[1])) s = File.ReadAllText(a[1]).Trim(); } catch (IOException) { }
            if (!string.IsNullOrEmpty(s) && s != vu) { vu = s; string[] L = s.Split('\n'); string der = L[L.Length - 1].Trim(); int k = der.IndexOf('#'); if (k >= 0) der = der.Substring(0, k).Trim(); if (der == "fin") break; if (der != "") try { Ordre(der); } catch (Exception e) { Console.WriteLine("ordre illisible : " + e.Message); } }
            Pompe(100);
        }
        if (prise) SimConnect_CameraRelease(h, ""); Pompe(800); SimConnect_Close(h); Console.WriteLine("camera rendue"); return 0;
    }
}
