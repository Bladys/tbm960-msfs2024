// Interrupteur general du son du simulateur : Son.exe (lit), Son.exe on, Son.exe off. Rien d'autre.
using System; using System.Runtime.InteropServices; using System.Text; using System.Threading;
static class Son {
  [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_Open(out IntPtr h, string nom, IntPtr fen, uint msg, IntPtr ev, uint cfg);
  [DllImport("SimConnect.dll")] static extern int SimConnect_Close(IntPtr h);
  [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_SubscribeToSystemEvent(IntPtr h, uint id, string nom);
  [DllImport("SimConnect.dll", CharSet = CharSet.Ansi)] static extern int SimConnect_MapClientEventToSimEvent(IntPtr h, uint id, string nom);
  [DllImport("SimConnect.dll")] static extern int SimConnect_TransmitClientEvent(IntPtr h, uint obj, uint id, uint donnee, uint groupe, uint drapeaux);
  [DllImport("SimConnect.dll")] static extern int SimConnect_GetNextDispatch(IntPtr h, out IntPtr donnees, out uint taille);
  static IntPtr h; static string[] N = { "", "Sound", "Pause", "Sim" };
  static void Pompe(int ms) { DateTime lim = DateTime.Now.AddMilliseconds(ms); while (DateTime.Now < lim) { IntPtr p; uint n; if (SimConnect_GetNextDispatch(h, out p, out n) != 0 || p == IntPtr.Zero) { Thread.Sleep(5); continue; }
      int id = Marshal.ReadInt32(p, 8); if (id == 1) Console.WriteLine("refus : code " + Marshal.ReadInt32(p, 12)); if (id == 4) { int e = Marshal.ReadInt32(p, 16); if (e > 0 && e < 4) Console.WriteLine("{0} = {1}", N[e], Marshal.ReadInt32(p, 20)); } } }
  static int Main(string[] a) { Console.OutputEncoding = new UTF8Encoding(false); if (SimConnect_Open(out h, "Son", IntPtr.Zero, 0, IntPtr.Zero, 0) != 0) { Console.WriteLine("jeu injoignable"); return 2; }
    for (uint i = 1; i < 4; i++) SimConnect_SubscribeToSystemEvent(h, i, N[i]); Pompe(800);
    if (a.Length > 0) { SimConnect_MapClientEventToSimEvent(h, 10, a[0] == "on" ? "SOUND_ON" : "SOUND_OFF"); SimConnect_TransmitClientEvent(h, 0, 10, 0, 1, 0x10); Console.WriteLine("envoye : " + a[0]); Pompe(1200); }
    SimConnect_Close(h); return 0; } }
