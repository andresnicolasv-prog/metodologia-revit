# Ejecuta un script en una COPIA del modelo con "pyrevit run", sin clics.
# ESTADO: "pyrevit run" ya funciono sin clics en un proyecto. Este archivo, tal cual, falta probarlo.
# El script debe tener el texto @@CARPETA@@, abrir copia.rvt, guardar resultado.rvt
# y terminar resultado.txt con FIN CORRECTO. No debe mostrar ventanas.
param(
 [Parameter(Mandatory=$true)][string]$Modelo,
 [Parameter(Mandatory=$true)][string]$Script,
 [Parameter(Mandatory=$true)][string]$Carpeta,
 [string]$Revit='2027',
 [double]$MemoriaMinimaGB=4,
 [int]$Minutos=9,
 [switch]$SoloRevisar
)
$ErrorActionPreference='Stop'
$cli="$env:APPDATA\pyRevit-Master\bin\pyrevit.exe"
if(-not (Test-Path -LiteralPath $cli)){ throw "No esta pyRevit en $cli" }
$m=(Resolve-Path -LiteralPath $Modelo).ProviderPath; $s=(Resolve-Path -LiteralPath $Script).ProviderPath
$fuente=[IO.File]::ReadAllText($s,[Text.Encoding]::UTF8)
if(-not $fuente.Contains('@@CARPETA@@')){ throw 'El script no tiene el marcador @@CARPETA@@.' }
$libre=[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)
if($libre -lt $MemoriaMinimaGB){ "DETENIDO: hay $libre GB de memoria libre y se piden $MemoriaMinimaGB. No se abrio Revit."; exit 1 }
if($SoloRevisar){ "Listo para ejecutar. Memoria libre: $libre GB."; exit 0 }
[void](New-Item -ItemType Directory -Force $Carpeta); $c=(Resolve-Path -LiteralPath $Carpeta).ProviderPath
foreach($n in 'copia.rvt','resultado.rvt','resultado.txt','etapa.py'){ if(Test-Path -LiteralPath "$c\$n"){ throw "La carpeta ya tiene $n. Usa una carpeta nueva." } }
Copy-Item -LiteralPath $m "$c\copia.rvt"; (Get-Item -LiteralPath "$c\copia.rvt").IsReadOnly=$false
[IO.File]::WriteAllText("$c\etapa.py",$fuente.Replace('@@CARPETA@@',$c),(New-Object Text.UTF8Encoding $false))
$antes=@(Get-Process Revit -ErrorAction Ignore | ForEach-Object { $_.Id })
$p=Start-Process $cli -ArgumentList "run `"$c\etapa.py`" --revit=$Revit" -PassThru -WindowStyle Hidden -RedirectStandardOutput "$c\pyrevit.txt" -RedirectStandardError "$c\pyrevit_error.txt"
$fin=(Get-Date).AddMinutes($Minutos); $ok=$false
while((Get-Date) -lt $fin){
 Start-Sleep -Seconds 3
 $t=''; if(Test-Path -LiteralPath "$c\resultado.txt"){ try{ $t=[IO.File]::ReadAllText("$c\resultado.txt") }catch{} }
 if($t -match 'FIN CORRECTO'){ $ok=$true; break }
 if($t -match 'ERROR'){ break }
}
if(Test-Path -LiteralPath "$c\resultado.txt"){ [IO.File]::ReadAllText("$c\resultado.txt") } else { 'El script no alcanzo a partir. Revisar pyrevit.txt.' }
# No se cierra ningun Revit por la fuerza: solo se avisa cual quedo abierto.
Start-Sleep -Seconds 10
$quedan=@(Get-Process Revit -ErrorAction Ignore | Where-Object { $antes -notcontains $_.Id } | ForEach-Object { $_.Id })
if($quedan.Count){ "Quedo abierto otro Revit: proceso $($quedan -join ', ')." }
if($ok -and (Test-Path -LiteralPath "$c\resultado.rvt")){ "Modelo: $c\resultado.rvt"; exit 0 } else { exit 1 }
