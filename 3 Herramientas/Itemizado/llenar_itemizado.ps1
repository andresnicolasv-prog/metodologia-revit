# Llena cantidades en una COPIA del itemizado y muestra cada celda que cambio.
# Uso: llenar_itemizado.ps1 -Archivo copia.xlsx -Datos datos.txt [-Hoja Ppto] [-ColCodigo 3] ...
# Datos (UTF-8, una linea por partida):  fila|codigo|unidad|neta|clave|estado|origen|nota
#   neta con punto decimal. clave = material de PERDIDAS.csv ("ninguna" si no lleva).
#   Escribe la cantidad con perdida y deja al lado la neta y el porcentaje.
#   La fila evita errores con codigos repetidos.
param(
 [Parameter(Mandatory=$true)][string]$Archivo,
 [Parameter(Mandatory=$true)][string]$Datos,
 [string]$Hoja='Ppto',
 [int]$ColCodigo=3,[int]$ColCantidad=5,[int]$ColUnidad=6,
 [int]$ColEstado=12,[int]$ColOrigen=13,[int]$ColNota=14,[int]$ColNeta=15,[int]$ColPerdida=16,
 [string]$Perdidas=''
)
$ErrorActionPreference='Stop'
if(-not $Perdidas){ $Perdidas=Join-Path (Split-Path (Split-Path $PSScriptRoot)) '1 Metodo\PERDIDAS.csv' }
$Archivo=(Resolve-Path -LiteralPath $Archivo).ProviderPath
$ci=[cultureinfo]::InvariantCulture
$tabla=@{}
Import-Csv -LiteralPath $Perdidas -Delimiter ';' -Encoding UTF8 | ForEach-Object { $tabla[$_.clave]=[double]::Parse($_.porcentaje,$ci)/100 }
$estados='Lista','Confirmar','Incompleta','Global','Falta','Repetida'
function Get-Foto($libro){
 $m=@{}
 foreach($h in $libro.Worksheets){ $u=$h.UsedRange; $v=$u.Formula; if($v -isnot [array]){ continue }
  for($i=1;$i -le $u.Rows.Count;$i++){ for($j=1;$j -le $u.Columns.Count;$j++){
   if("$($v[$i,$j])" -ne ''){ $m["$($h.Name)!F$($u.Row+$i-1)C$($u.Column+$j-1)"]="$($v[$i,$j])" } } } }
 $m
}
$lineas=@([IO.File]::ReadAllLines((Resolve-Path -LiteralPath $Datos).ProviderPath,[Text.Encoding]::UTF8) | Where-Object { $_.Trim() -and -not $_.StartsWith('#') })
$xl=New-Object -ComObject Excel.Application
$falla=$false
try{
 $xl.Visible=$false; $xl.DisplayAlerts=$false
 $b=$xl.Workbooks.Open($Archivo,0,$false)
 if($b.ReadOnly){ throw 'El archivo esta abierto en otra parte.' }
 try{ $b.AutoSaveOn=$false }catch{}
 $h=$b.Worksheets.Item($Hoja); $antes=Get-Foto $b; $pend=@(); $vistas=@{}
 # Primero se revisa todo; si algo no calza, no se escribe nada.
 foreach($l in $lineas){
  $x=$l.Split('|'); if($x.Count -ne 8){ throw "Linea con $($x.Count) campos, deben ser 8: $l" }
  $f=[int]$x[0]; $n=0.0; $clave=$x[4].Trim(); $unidad=$x[2].Trim()
  if($vistas[$f]){ throw "Fila $f repetida en los datos." }; $vistas[$f]=$true
  if("$($h.Cells.Item($f,$ColCodigo).Text)".Trim() -ne $x[1].Trim()){ throw "Fila ${f}: el codigo no es $($x[1])." }
  if("$($h.Cells.Item($f,$ColUnidad).Text)".Trim() -ne $unidad){ throw "Fila ${f}: la unidad no es $unidad." }
  if(-not $tabla.ContainsKey($clave)){ throw "Fila ${f}: la clave '$clave' no esta en PERDIDAS.csv." }
  if($unidad -in 'un','gl','mes' -and $tabla[$clave] -ne 0){ throw "Fila ${f}: la unidad $unidad no lleva perdida." }
  if($estados -notcontains $x[5]){ throw "Fila ${f}: estado desconocido $($x[5])." }
  if($x[3] -ne '' -and -not [double]::TryParse($x[3],[Globalization.NumberStyles]::Float,$ci,[ref]$n)){ throw "Fila ${f}: cantidad no valida $($x[3])." }
  if($h.Cells.Item($f,$ColCantidad).HasFormula){ throw "Fila ${f}: la cantidad es una formula, no se reemplaza." }
  $pend+=,@($f,$x,$n,[double]$tabla[$clave])
 }
 $resp=Join-Path (Split-Path $Archivo) ("{0} - respaldo {1}.xlsx" -f [IO.Path]::GetFileNameWithoutExtension($Archivo),(Get-Date -Format 'yyyyMMdd-HHmmss'))
 Copy-Item -LiteralPath $Archivo -Destination $resp
 foreach($p in $pend){ $f=$p[0]; $x=$p[1]
  if($x[3] -ne ''){
   $final=[math]::Round([decimal]$p[2]*(1+[decimal]$p[3]),2,[MidpointRounding]::AwayFromZero)
   $h.Cells.Item($f,$ColCantidad).Value2=[double]$final
   $h.Cells.Item($f,$ColNeta).Value2=[double]$p[2]
   $h.Cells.Item($f,$ColPerdida).Value2=[double]$p[3]; $h.Cells.Item($f,$ColPerdida).NumberFormat='0%' }
  $h.Cells.Item($f,$ColEstado).Value2=[string]$x[5]; $h.Cells.Item($f,$ColOrigen).Value2=[string]$x[6]; $h.Cells.Item($f,$ColNota).Value2=[string]$x[7] }
 $b.Save(); $b.Close($false)
 $b=$xl.Workbooks.Open($Archivo,0,$true); $despues=Get-Foto $b; $b.Close($false)
 "Respaldo: $resp"; 'Celdas que cambiaron:'
 @(@($antes.Keys)+@($despues.Keys) | Sort-Object -Unique | Where-Object { $antes[$_] -ne $despues[$_] } | ForEach-Object { "$_ : $($antes[$_]) -> $($despues[$_])" })
}catch{ $falla=$true; "DETENIDO: $($_.Exception.Message)"; foreach($w in @($xl.Workbooks)){ $w.Close($false) } }
finally{ $xl.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($xl) }
if($falla){ exit 1 } else { exit 0 }
