// Coupe (1) ou rend (0) le son d'UN programme : meme reglage que le melangeur de volume de Windows. Muet.exe <numero du programme> <1|0>
using System; using System.Runtime.InteropServices;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class Enumerateur {}
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("A95664D2-9614-4F35-A746-DE8DB63617E6")] interface IEnum { int EnumAudioEndpoints(int flux, int etats, out IListe l); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("0BD7A1BE-7A1A-44DB-8397-CC5392387B5E")] interface IListe { int GetCount(out uint n); int Item(uint i, out IAppareil a); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("D666063F-1587-4E43-81F1-B948E807363F")] interface IAppareil { int Activate(ref Guid iid, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F")] interface IGestion { int a(); int b(); int GetSessionEnumerator(out ISessions s); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8")] interface ISessions { int GetCount(out int n); int GetSession(int i, out ISession s); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D")] interface ISession { int GetState(out int e); int c1(); int c2(); int c3(); int c4(); int c5(); int c6(); int c7(); int c8(); int c9(); int c10(); int GetProcessId(out uint pid); }
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("87CE5498-68D6-44E5-9215-6DA47EF883D8")] interface IVolume { int SetMasterVolume(float v, IntPtr g); int GetMasterVolume(out float v); int SetMute(int m, IntPtr g); int GetMute(out int m); }
class P { static int Main(string[] a) {
  uint cible = uint.Parse(a[0]); int veut = int.Parse(a[1]); var e = (IEnum)(object)new Enumerateur(); IListe l; e.EnumAudioEndpoints(0, 1, out l); uint n; l.GetCount(out n); int vus = 0;
  for (uint i = 0; i < n; i++) { IAppareil ap; l.Item(i, out ap); Guid g = typeof(IGestion).GUID; object o; if (ap.Activate(ref g, 23, IntPtr.Zero, out o) != 0) continue; ISessions s; ((IGestion)o).GetSessionEnumerator(out s); int k; s.GetCount(out k);
    for (int j = 0; j < k; j++) { ISession x; s.GetSession(j, out x); uint pid; x.GetProcessId(out pid); if (pid != cible) continue; vus++; int avant, apres; ((IVolume)x).GetMute(out avant); ((IVolume)x).SetMute(veut, IntPtr.Zero); ((IVolume)x).GetMute(out apres); Console.WriteLine("sortie {0} : sourdine {1} -> {2}", i, avant, apres); } }
  if (vus == 0) { Console.WriteLine("aucune session audio pour ce programme"); return 1; } return 0; } }
