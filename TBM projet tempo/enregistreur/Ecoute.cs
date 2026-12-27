// Enregistre le son d'UN SEUL programme (le jeu), par la capture de processus de Windows. Rien d'autre n'est ecoute.
// Ecoute.exe <numero du processus> <fichier.wav> <secondes>
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
static class Ecoute
{
    [DllImport("Mmdevapi.dll", ExactSpelling = true, PreserveSig = true)] static extern int ActivateAudioInterfaceAsync([MarshalAs(UnmanagedType.LPWStr)] string chemin, ref Guid riid, IntPtr param, IActivateAudioInterfaceCompletionHandler fini, out IActivateAudioInterfaceAsyncOperation op);
    [ComImport, Guid("41D949AB-9862-444A-80F6-C261334DA5EB"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IActivateAudioInterfaceCompletionHandler { void ActivateCompleted(IActivateAudioInterfaceAsyncOperation op); }
    [ComImport, Guid("72A22D78-CDE4-431D-B8CC-843A71199B6D"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IActivateAudioInterfaceAsyncOperation { void GetActivateResult(out int hr, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
    [ComImport, Guid("94EA2B94-E9CC-49E0-C0FF-EE64CA8F5B90"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IAgileObject { }
    [ComImport, Guid("1CB9AD4C-DBFA-4c32-B178-C2F568A703B2"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IAudioClient
    {
        [PreserveSig] int Initialize(int mode, uint drapeaux, long duree, long periode, IntPtr format, IntPtr session);
        [PreserveSig] int GetBufferSize(out uint n); [PreserveSig] int GetStreamLatency(out long l); [PreserveSig] int GetCurrentPadding(out uint n); [PreserveSig] int IsFormatSupported(int mode, IntPtr f, IntPtr p);
        [PreserveSig] int GetMixFormat(out IntPtr f); [PreserveSig] int GetDevicePeriod(out long a, out long b); [PreserveSig] int Start(); [PreserveSig] int Stop(); [PreserveSig] int Reset(); [PreserveSig] int SetEventHandle(IntPtr h);
        [PreserveSig] int GetService(ref Guid riid, [MarshalAs(UnmanagedType.IUnknown)] out object o);
    }
    [ComImport, Guid("C8ADBD64-E71E-48a0-A4DE-185C395CD317"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)] interface IAudioCaptureClient
    {
        [PreserveSig] int GetBuffer(out IntPtr d, out uint trames, out uint drapeaux, out ulong place, out ulong heure); [PreserveSig] int ReleaseBuffer(uint trames); [PreserveSig] int GetNextPacketSize(out uint trames);
    }
    class Fini : IActivateAudioInterfaceCompletionHandler, IAgileObject { public ManualResetEvent E = new ManualResetEvent(false); public object O; public int Hr; public void ActivateCompleted(IActivateAudioInterfaceAsyncOperation op) { op.GetActivateResult(out Hr, out O); E.Set(); } }
    static void Sur(int hr, string quoi) { if (hr != 0) { Console.WriteLine("echec {0} : 0x{1:X8}", quoi, hr); Environment.Exit(1); } }
    [MTAThread] static int Main(string[] a)
    {
        uint pid = uint.Parse(a[0]); double duree = double.Parse(a[2], System.Globalization.CultureInfo.InvariantCulture); const int F = 48000, C = 2;
        IntPtr p = Marshal.AllocHGlobal(12); Marshal.WriteInt32(p, 0, 1); Marshal.WriteInt32(p, 4, (int)pid); Marshal.WriteInt32(p, 8, 0);           // capture du processus et de ses enfants
        IntPtr v = Marshal.AllocHGlobal(24); for (int i = 0; i < 24; i++) Marshal.WriteByte(v, i, 0); Marshal.WriteInt16(v, 0, 65); Marshal.WriteInt32(v, 8, 12); Marshal.WriteIntPtr(v, 16, p);
        Guid g = typeof(IAudioClient).GUID; Fini f = new Fini(); IActivateAudioInterfaceAsyncOperation op; Sur(ActivateAudioInterfaceAsync("VAD\\Process_Loopback", ref g, v, f, out op), "activation"); if (!f.E.WaitOne(5000)) { Console.WriteLine("pas de reponse"); return 1; } Sur(f.Hr, "client audio");
        IAudioClient cl = (IAudioClient)f.O; IntPtr w = Marshal.AllocHGlobal(18); Marshal.WriteInt16(w, 0, 1); Marshal.WriteInt16(w, 2, C); Marshal.WriteInt32(w, 4, F); Marshal.WriteInt32(w, 8, F * C * 2); Marshal.WriteInt16(w, 12, C * 2); Marshal.WriteInt16(w, 14, 16); Marshal.WriteInt16(w, 16, 0);
        Sur(cl.Initialize(0, 0x00020000 | 0x00040000 | 0x80000000, 2000000, 0, w, IntPtr.Zero), "reglage"); AutoResetEvent ev = new AutoResetEvent(false); Sur(cl.SetEventHandle(ev.SafeWaitHandle.DangerousGetHandle()), "evenement");
        object o; Guid gc = typeof(IAudioCaptureClient).GUID; Sur(cl.GetService(ref gc, out o), "capture"); IAudioCaptureClient cap = (IAudioCaptureClient)o; Sur(cl.Start(), "depart");
        MemoryStream m = new MemoryStream(); DateTime t0 = DateTime.Now, fin = t0.AddSeconds(duree); long silence = 0;
        while (DateTime.Now < fin)
        {
            ev.WaitOne(100); uint n;
            while (cap.GetNextPacketSize(out n) == 0 && n > 0) { IntPtr d; uint k, fl; ulong x, y; if (cap.GetBuffer(out d, out k, out fl, out x, out y) != 0) break; byte[] b = new byte[k * C * 2]; if ((fl & 2) == 0) Marshal.Copy(d, b, 0, b.Length); else silence += k; m.Write(b, 0, b.Length); cap.ReleaseBuffer(k); }
        }
        cl.Stop(); byte[] s = m.ToArray(); using (BinaryWriter e = new BinaryWriter(File.Create(a[1]))) { e.Write(new char[] { 'R', 'I', 'F', 'F' }); e.Write(36 + s.Length); e.Write(new char[] { 'W', 'A', 'V', 'E', 'f', 'm', 't', ' ' }); e.Write(16); e.Write((short)1); e.Write((short)C); e.Write(F); e.Write(F * C * 2); e.Write((short)(C * 2)); e.Write((short)16); e.Write(new char[] { 'd', 'a', 't', 'a' }); e.Write(s.Length); e.Write(s); }
        double r = 0; int cr = 0; for (int i = 0; i + 1 < s.Length; i += 2) { int q = BitConverter.ToInt16(s, i); r += (double)q * q; cr = Math.Max(cr, Math.Abs(q)); } r = Math.Sqrt(r / Math.Max(1, s.Length / 2)); Console.WriteLine("{0:0.0} s enregistrees, niveau moyen {1:0.0} dB, crete {2:0.0} dB, silence {3:0.0} s", s.Length / (double)(F * C * 2), 20 * Math.Log10(Math.Max(r, .1) / 32768), 20 * Math.Log10(Math.Max(cr, .1) / 32768), silence / (double)F); return 0;
    }
}
