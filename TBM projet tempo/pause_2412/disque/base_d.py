import shutil,os
V=b'$base = $env:TEMP; if (-not $base -or $base -match "[ ~]") { $base = $env:PUBLIC }'
N=b'$base = "D:\\cache_et_journaux\\compilation"; if (-not (Test-Path $base)) { $base = $env:TEMP }; if (-not $base -or $base -match "[ ~]") { $base = $env:PUBLIC }'
for f in ("refonte/avion/projet/paquet/compiler.ps1","cockpit_d/integration/final/projet/paquet/compiler.ps1","cockpit_d/integration/final/essai/paquet/compiler.ps1","cockpit_d/jeu/compile_essai.ps1"):
    b=open(f,"rb").read(); n=b.count(V)
    if n==1:
        shutil.copy2(f,"pause_2412/disque/avant/"+f.replace("/","__")); open(f,"wb").write(b.replace(V,N))
    print(n, f, b"cache_et_journaux" in open(f,"rb").read())
