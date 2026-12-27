// Ecrit une variable de l'avion en continu pendant quelques secondes (pour essayer une valeur que l'avion recalcule lui-meme)
// Force.exe "NOM;unite" valeur secondes
using System; using System.Globalization; using System.Runtime.InteropServices; using System.Threading;
static class Force
{
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
    [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
    [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_AddToDataDefinition(IntPtr h, uint def, string nom, string unite, int type, float eps, uint id);
    [DllImport("SimConnect.dll")] static extern int SimConnect_SetDataOnSimObject(IntPtr h, uint def, uint obj, uint drapeaux, uint nombre, uint taille, double[] donnees);
    static int Main(string[] a)
    {
        IntPtr h; if (SimConnect_Open(out h, "Force", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
        string[] m = a[0].Split(';'); double v = double.Parse(a[1], CultureInfo.InvariantCulture); double s = double.Parse(a[2], CultureInfo.InvariantCulture);
        SimConnect_AddToDataDefinition(h, 10, m[0], m.Length > 1 ? m[1] : "number", 4, 0, 0xFFFFFFFF); Thread.Sleep(200);
        DateTime fin = DateTime.Now.AddSeconds(s); int n = 0; while (DateTime.Now < fin) { SimConnect_SetDataOnSimObject(h, 10, 0, 0, 1, 8, new double[] { v }); n++; Thread.Sleep(4); }
        SimConnect_Close(h); Console.WriteLine(n + " ecritures de " + a[0] + " = " + a[1]); return 0;
    }
}
