# arrete seulement mes Blender lances sur fus3/base
Get-CimInstance Win32_Process -Filter "name='blender.exe'" | Where-Object { $_.CommandLine -match 'fus3/base' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false; "arrete $($_.ProcessId)" }
