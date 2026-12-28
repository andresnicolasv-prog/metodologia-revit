# Extrae lineas, textos y cotas de un DWG a un .txt, trabajando sobre una copia temporal.
# Necesita AutoCAD (accoreconsole.exe). No modifica el plano original.
# Uso: leer_dwg.ps1 -Dwg plano.dwg -Salida plano.txt
# Salida:  L|x,y|x,y|capa|bloque    T|x,y|texto|capa|bloque    D|x,y|x,y|medida|texto|x,y
param(
 [Parameter(Mandatory=$true)][string]$Dwg,
 [Parameter(Mandatory=$true)][string]$Salida,
 [string]$Consola='C:\Program Files\Autodesk\AutoCAD 2025\accoreconsole.exe',
 [int]$Segundos=100
)
$ErrorActionPreference='Stop'
if(-not (Test-Path -LiteralPath $Consola)){ throw "No esta $Consola. Indica la ruta con -Consola." }
$origen=(Resolve-Path -LiteralPath $Dwg).ProviderPath
$Salida=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Salida)
$t=Join-Path $env:TEMP ('dwg_'+[guid]::NewGuid().ToString('N')); [void](New-Item -ItemType Directory $t)
Copy-Item -LiteralPath $origen "$t\copia.dwg"; (Get-Item "$t\copia.dwg").IsReadOnly=$false
$scr=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'extraer.scr')).Replace('@@SALIDA@@',("$t\geo.txt").Replace('\','/'))
[IO.File]::WriteAllText("$t\leer.scr",$scr,[Text.Encoding]::ASCII)
$p=Start-Process $Consola -ArgumentList "/i `"$t\copia.dwg`" /s `"$t\leer.scr`"" -PassThru -WindowStyle Hidden -RedirectStandardOutput "$t\log.txt"
if(-not $p.WaitForExit($Segundos*1000)){ Stop-Process -Id $p.Id -Force -Confirm:$false; "DETENIDO por tiempo. Registro: $t\log.txt"; exit 1 }
if(-not (Test-Path "$t\geo.txt")){ "Sin resultado. Registro: $t\log.txt"; exit 1 }
Copy-Item "$t\geo.txt" $Salida -Force
$c=@{}; foreach($l in [IO.File]::ReadLines($Salida)){ $z=$l.Split('|')[0]; if($z -in 'L','T','D'){ $c[$z]=1+$c[$z] } }
"Lineas $($c['L']) | Textos $($c['T']) | Cotas $($c['D']) -> $Salida"
exit 0
