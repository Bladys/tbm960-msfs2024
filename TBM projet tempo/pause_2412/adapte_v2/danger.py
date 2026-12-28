import os,re,collections,time
B="H:/TBM 960 V2/TBM 960"; t0=time.time()
M={"arrete":r"taskkill|Stop-Process|os\.kill\(|\.terminate\(\)|kill -9|pkill","registre":r"reg add|reg delete|Set-ItemProperty|winreg","eteint":r"shutdown|Restart-Computer|Stop-Computer","envoi":r"git push|git remote|gh repo|gh auth","dehors":r"LOCALAPPDATA|APPDATA|USERPROFILE|expanduser|C:[\\/]+Users[\\/]+Rays[\\/]+(?!AppData[\\/]+Local[\\/]+Temp[\\/]+claude[\\/]+s|AppData[\\/]+Local[\\/]+Programs)","efface":r"rmtree\(|Remove-Item[^\n]*-Recurse|rm -rf","ecran":r"SendInput|keybd_event|SetCursorPos|SendKeys|SetForegroundWindow","telecharge":r"urlretrieve|yt-dlp|yt_dlp|Invoke-WebRequest|curl |wget |pip install"}
R={k:re.compile(v) for k,v in M.items()}; L=collections.defaultdict(list)
for q,D,F in os.walk(B):
    D[:]=[d for d in D if d not in("Lib","Packages","rendus","equipes_en_pause") and not d.startswith(("stable_","texture"))]
    for f in F:
        if f.lower().endswith((".py",".sh",".ps1",".mjs",".cs",".cmd",".bat")):
            p=(q+"/"+f).replace("\\","/")
            t=open("\\\\?\\"+p.replace("/","\\"),encoding="utf8",errors="replace").read()
            for k,r in R.items():
                if k=="dehors" and not re.search(r"write|copy|robocopy|open\([^)]*[\"'][wa]|Set-Content|Out-File|replace\(|rm |mkdir",t): continue
                m=r.search(t)
                if m: L[k].append((p[len(B)+1:].replace("TBM projet tempo/",""),t[max(0,t.rfind("\n",0,m.start())+1):t.find("\n",m.end())].strip()[:150]))
for k in L:
    print("==",k,len(L[k]))
    for a,b in L[k][:400 if k in("arrete","registre","eteint","envoi") else 0]: print("  ",a[-70:],"|",b)
import json; json.dump(L,open("pause_2412/adapte_v2/danger.json","w"),indent=0); print(int(time.time()-t0),"s")
