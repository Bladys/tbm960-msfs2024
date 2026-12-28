# Refait les raccourcis de la V2 s'ils ont disparu : H:\TBM960V2 et les cinq dossiers de textures partages. N'efface rien, n'ecrase rien.
$Racine = 'H:\TBM 960 V2\TBM 960'; $T = "$Racine\TBM projet tempo"; $n = 0
if (-not (Test-Path -LiteralPath $T)) { "ARRET : $T n'existe pas"; exit 1 }
if (-not (Test-Path -LiteralPath 'H:\TBM960V2')) { New-Item -ItemType Junction -Path 'H:\TBM960V2' -Target $T | Out-Null; $n++ }
foreach ($k in 'texture', 'texture.BLANC_NEUTRE', 'texture.CONE_NOIR', 'texture.NOIR_INTEGRAL', 'texture.RAYSTUDIO_N530VX') {
  $q = "$T\refonte\decoupe\projet\$k"; $c = "$T\refonte\avion\projet\$k"
  if ((Test-Path -LiteralPath $c) -and -not (Test-Path -LiteralPath $q)) { New-Item -ItemType Junction -Path $q -Target $c | Out-Null; $n++ }
}
if (-not (Test-Path 'D:\cache_et_journaux\compilation_v2')) { New-Item -ItemType Directory -Force 'D:\cache_et_journaux\compilation_v2' | Out-Null; $n++ }
"$n raccourcis ou dossiers refaits ; H:\TBM960V2 mene a $((Get-Item -LiteralPath 'H:\TBM960V2' -Force).Target)"
