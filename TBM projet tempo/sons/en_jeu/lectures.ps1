# Liste les fichiers de l'avion installe que quelqu'un a lus depuis l'heure donnee (heure exacte de chaque fichier)
param([string]$Depuis)
$i='C:\Users\Rays\AppData\Local\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez'
$d=[datetime]$Depuis; $n=0
foreach($f in [IO.Directory]::GetFiles($i,'*','AllDirectories')){ $t=[IO.File]::GetLastAccessTime($f); if($t -gt $d){ $n++; if($n -le 400){ '{0:HH:mm:ss}  {1}' -f $t,$f.Substring($i.Length+1) } } }
"$n fichiers lus depuis $Depuis"
