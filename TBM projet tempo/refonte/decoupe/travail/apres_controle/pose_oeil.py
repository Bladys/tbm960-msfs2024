f="avion/src/rayons.cs"; s=open(f,encoding="utf-8").read()
i=s.index("//   rayons image <tri>")
s=s[:i]+"//   rayons oeil  <tri> <drapeaux> <sortie> <departs> <pas>,<marge>,<n1>,<n2> <fils>     pour chaque triangle cible : combien de rayons partis de sa face passent par une place ou un oeil peut aller (n1 essais, puis n2 de plus s'il n'y en a aucun). Ces places : carreaux vides de cote `pas` (m), a `marge` carreaux de toute face, relies au ciel ou aux points de depart (int32 n, puis n fois 3 float32)\n"+s[i:]
s=s.replace("8 retire (vues : compte a part).","8 retire (vues : compte a part), 16 absent du volume (oeil : il ne borne pas les places).",1); assert "16 absent" in s
m='        else if (a[0] == "image")\n'; assert s.count(m)==1
neuf='''        else if (a[0] == "oeil")
        {
            byte[] c = Lit(a[4]); int ns = BitConverter.ToInt32(c, 0); float[] S = new float[ns * 3]; Buffer.BlockCopy(c, 4, S, 0, ns * 12); string[] pm = a[5].Split(','); float pas = float.Parse(pm[0], System.Globalization.CultureInfo.InvariantCulture); int marge = int.Parse(pm[1]), n1 = int.Parse(pm[2]), n2 = int.Parse(pm[3]);
            float[] lo = { 1e30f, 1e30f, 1e30f }, hi = { -1e30f, -1e30f, -1e30f }; for (int i = 0; i < N * 9; i++) { int k = i % 3; if (P[i] < lo[k]) lo[k] = P[i]; if (P[i] > hi[k]) hi[k] = P[i]; }
            float bx = lo[0] - .3f, by = lo[1] - .3f, bz = lo[2] - .3f; int gx = (int)((hi[0] - bx + .3f) / pas) + 1, gy = (int)((hi[1] - by + .3f) / pas) + 1, gz = (int)((hi[2] - bz + .3f) / pas) + 1, gyz = gy * gz; byte[] V = new byte[gx * gyz];      // 1 : matiere ; 2 : trop pres d'une face ; 4 : un oeil peut y aller
            Parallel.For(0, (N + 1023) / 1024, po, delegate(int bloc)
            {
                for (int t = bloc * 1024; t < Math.Min(N, bloc * 1024 + 1024); t++)
                {
                    if ((F[t] & 16) != 0) continue; int b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], wx = vx - ux, wy = vy - uy, wz = vz - uz; double l = Math.Sqrt(Math.Max(ux * ux + uy * uy + uz * uz, Math.Max(vx * vx + vy * vy + vz * vz, wx * wx + wy * wy + wz * wz))); int n = Math.Max(1, (int)Math.Ceiling(l / (pas * .6)));
                    for (int i = 0; i <= n; i++) for (int j = 0; i + j <= n; j++) { float r1 = (float)i / n, r2 = (float)j / n; V[(int)((P[b] + ux * r1 + vx * r2 - bx) / pas) * gyz + (int)((P[b + 1] + uy * r1 + vy * r2 - by) / pas) * gz + (int)((P[b + 2] + uz * r1 + vz * r2 - bz) / pas)] = 1; }
                }
            });
            for (int tour = 0; tour < marge; tour++)      // la matiere grossit d'un carreau (six voisins)
            {
                byte de = (byte)(tour == 0 ? 1 : 2);
                Parallel.For(1, gx - 1, po, delegate(int x) { for (int y = 1; y < gy - 1; y++) for (int z = 1, i = x * gyz + y * gz + 1; z < gz - 1; z++, i++) if (V[i] == 0) { if ((V[i - 1] | V[i + 1] | V[i - gz] | V[i + gz] | V[i - gyz] | V[i + gyz]) != 0 && (Est(V[i - 1], de) || Est(V[i + 1], de) || Est(V[i - gz], de) || Est(V[i + gz], de) || Est(V[i - gyz], de) || Est(V[i + gyz], de))) V[i] = 8; } });
                for (int i = 0; i < V.Length; i++) if (V[i] == 8) V[i] = 2;
            }
            int[] file = new int[1 << 20]; int nf = 0; long places = 0; int departs = 0; file[nf++] = 0; V[0] = 4;
            for (int i = 0; i < ns; i++) { int x = (int)((S[i * 3] - bx) / pas), y = (int)((S[i * 3 + 1] - by) / pas), z = (int)((S[i * 3 + 2] - bz) / pas); if (x < 0 || y < 0 || z < 0 || x >= gx || y >= gy || z >= gz) continue; int j = x * gyz + y * gz + z; if (V[j] == 0 || V[j] == 4) departs++; if (V[j] == 0) { V[j] = 4; file[nf++] = j; } }
            while (nf > 0)
            {
                int i = file[--nf]; places++; if (nf + 6 > file.Length) Array.Resize(ref file, file.Length * 2); int z = i % gz, y = i / gz % gy, x = i / gyz;
                if (z > 0 && V[i - 1] == 0) { V[i - 1] = 4; file[nf++] = i - 1; } if (z < gz - 1 && V[i + 1] == 0) { V[i + 1] = 4; file[nf++] = i + 1; } if (y > 0 && V[i - gz] == 0) { V[i - gz] = 4; file[nf++] = i - gz; } if (y < gy - 1 && V[i + gz] == 0) { V[i + gz] = 4; file[nf++] = i + gz; } if (x > 0 && V[i - gyz] == 0) { V[i - gyz] = 4; file[nf++] = i - gyz; } if (x < gx - 1 && V[i + gyz] == 0) { V[i + gyz] = 4; file[nf++] = i + gyz; }
            }
            double tv = h.Elapsed.TotalSeconds; int[] R = new int[N]; int[] C = new int[N]; int nc = 0, vus = 0; for (int i = 0; i < N; i++) if ((F[i] & 4) != 0) C[nc++] = i; long tot = 0;
            Parallel.For(0, (nc + 127) / 128, po, delegate(int bloc)
            {
                int[] pile = new int[256]; long cr = 0; int cv = 0;
                for (int q = bloc * 128; q < Math.Min(nc, bloc * 128 + 128); q++)
                {
                    int t = C[q], b = t * 9; float ux = P[b + 3] - P[b], uy = P[b + 4] - P[b + 1], uz = P[b + 5] - P[b + 2], vx = P[b + 6] - P[b], vy = P[b + 7] - P[b + 1], vz = P[b + 8] - P[b + 2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz); if (l < 1e-14f) continue; nx /= l; ny /= l; nz /= l;
                    float ex, ey, ez; if (Math.Abs(nz) < .9f) { ex = ny; ey = -nx; ez = 0; } else { ex = 0; ey = nz; ez = -ny; } l = (float)Math.Sqrt(ex * ex + ey * ey + ez * ez); ex /= l; ey /= l; ez /= l; float fx = ny * ez - nz * ey, fy = nz * ex - nx * ez, fz = nx * ey - ny * ex; uint s = (uint)(t * 2654435761u) | 1u; Al(ref s); Al(ref s); bool deux = (F[t] & 1) != 0; int k = 0;
                    for (int passe = 0; passe < 2 && k == 0; passe++)
                    {
                        int nr = passe == 0 ? n1 : n2;
                        for (int i = 0; i < nr; i++)
                        {
                            float r1 = Af(ref s), r2 = Af(ref s); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; } r1 = .01f + .98f * r1; r2 = .01f + .98f * r2; float co = (i + Af(ref s)) / nr, si = (float)Math.Sqrt(1 - co * co); double ph = 2 * Math.PI * Af(ref s); float x = si * (float)Math.Cos(ph), y = si * (float)Math.Sin(ph); float sg = deux && (Al(ref s) & 1) == 0 ? -1f : 1f; co *= sg;
                            float dx = ex * x + fx * y + nx * co, dy = ey * x + fy * y + ny * co, dz = ez * x + fz * y + nz * co, ox = P[b] + ux * r1 + vx * r2 + nx * sg * 3e-5f, oy = P[b + 1] + uy * r1 + vy * r2 + ny * sg * 3e-5f, oz = P[b + 2] + uz * r1 + vz * r2 + nz * sg * 3e-5f, d = 40f; cr++; Touche(ox, oy, oz, dx, dy, dz, 40f, -1, true, pile, ref d);
                            for (float g = pas; g < d; g += pas * .8f)
                            {
                                float qx = (ox + dx * g - bx) / pas, qy = (oy + dy * g - by) / pas, qz = (oz + dz * g - bz) / pas; if (qx < 0 || qy < 0 || qz < 0 || qx >= gx || qy >= gy || qz >= gz || V[(int)qx * gyz + (int)qy * gz + (int)qz] == 4) { k++; break; }
                            }
                        }
                    }
                    R[t] = k; if (k > 0) cv++;
                }
                Interlocked.Add(ref tot, cr); Interlocked.Add(ref vus, cv);
            });
            byte[] o = new byte[N * 4]; Buffer.BlockCopy(R, 0, o, 0, o.Length); File.WriteAllBytes(a[3], o); Console.WriteLine("{0} cibles, {1} vues d'une place possible, {2:N0} rayons ; volume {3} x {4} x {5}, {6:F2} m3 ou un oeil peut aller, {7} departs libres sur {8}, {9:F0} s de volume, {10:F1} s", nc, vus, tot, gx, gy, gz, places * (double)pas * pas * pas, departs, ns, tv, h.Elapsed.TotalSeconds);
        }
'''
s=s.replace(m,neuf+m)
s=s.replace("    static uint Al(ref uint s)","    static bool Est(byte v, byte de) { return v == de; }\n    static uint Al(ref uint s)",1)
open(f,"w",encoding="utf-8",newline="").write(s)
