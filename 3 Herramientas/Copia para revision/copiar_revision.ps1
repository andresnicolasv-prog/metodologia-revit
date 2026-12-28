# Copia a la carpeta de revision los archivos que cambiaron. Va en un solo sentido:
# del proyecto a la revision. Nunca modifica ni borra nada del proyecto.
# Uso: copiar_revision.ps1 -Config ejemplo.txt
# Config (UTF-8):
#   origen=...   destino=...
#   archivo=ruta dentro del origen
#   carpeta=carpeta del origen|patron|subcarpeta de destino      ("." = la carpeta principal)
param([Parameter(Mandatory=$true)][string]$Config,[int]$MinutosQuieto=2)
$ErrorActionPreference='Stop'
$Config=(Resolve-Path -LiteralPath $Config).ProviderPath
$origen='';$destino='';$reglas=@()
foreach($l in [IO.File]::ReadAllLines($Config,[Text.Encoding]::UTF8)){
 if($l -match '^\s*(#|$)'){ continue }
 $p=$l.Split([char[]]'=',2); if($p.Count -ne 2){ continue }
 switch($p[0].Trim()){ 'origen'{ $origen=$p[1].Trim() } 'destino'{ $destino=$p[1].Trim() } 'archivo'{ $reglas+=,@('archivo',$p[1].Trim()) } 'carpeta'{ $reglas+=,@('carpeta',$p[1].Trim()) } }
}
# Estado y registro quedan en este equipo, no en la carpeta de revision.
$base=[IO.Path]::Combine((Split-Path $Config),'registro'); [void](New-Item -ItemType Directory -Force $base)
$nom=[IO.Path]::GetFileNameWithoutExtension($Config); $fe="$base\$nom estado.txt"; $fr="$base\$nom registro.txt"
function Add-Registro($t){ $x="$(Get-Date -Format 'dd-MM-yyyy HH:mm') $t"; $x; [IO.File]::AppendAllText($fr,"$x`r`n",(New-Object Text.UTF8Encoding $true)) }
function Get-Huella($f){ $s=[IO.File]::Open($f,'Open','Read','Read'); try{ $h=[Security.Cryptography.SHA256]::Create(); [BitConverter]::ToString($h.ComputeHash($s)).Replace('-','') } finally{ $s.Close() } }
$mutex=New-Object Threading.Mutex($false,"copia_revision_$nom"); if(-not $mutex.WaitOne(0)){ 'Ya hay una copia en curso.'; exit 0 }
$fallas=0
try{
 if(-not (Test-Path -LiteralPath $origen)){ Add-Registro "ERROR: no encuentro la carpeta del proyecto: $origen"; exit 1 }
 if(-not (Test-Path -LiteralPath (Split-Path $destino))){ Add-Registro "ERROR: no encuentro la carpeta de la nube: $(Split-Path $destino)"; exit 1 }
 [void](New-Item -ItemType Directory -Force $destino)
 $estado=@{}; if(Test-Path -LiteralPath $fe){ foreach($l in [IO.File]::ReadAllLines($fe,[Text.Encoding]::UTF8)){ $p=$l.Split('|'); if($p.Count -eq 2){ $estado[$p[0]]=$p[1] } } }
 # Lista de trabajo: ruta en destino -> ruta en el proyecto
 $lista=@{}; $completa=$true
 foreach($r in $reglas){
  if($r[0] -eq 'archivo'){ $lista[[IO.Path]::GetFileName($r[1])]=[IO.Path]::Combine($origen,$r[1]); continue }
  $c=$r[1].Split('|'); if($c.Count -ne 3){ Add-Registro "ERROR: regla mal escrita: $($r[1])"; $fallas++; $completa=$false; continue }
  $co=$origen; if($c[0] -ne '.'){ $co=[IO.Path]::Combine($origen,$c[0]) }
  if(-not (Test-Path -LiteralPath $co)){ Add-Registro "FALTA la carpeta: $($c[0])"; $fallas++; $completa=$false; continue }
  foreach($f in Get-ChildItem -LiteralPath $co -Filter $c[1] -File){ if($f.Name.StartsWith('~$')){ continue }; $k=$f.Name; if($c[2] -ne '.'){ $k="$($c[2])\$k" }; $lista[$k]=$f.FullName }
 }
 foreach($n in @($lista.Keys | Sort-Object)){
  $o=$lista[$n]; $d=[IO.Path]::Combine($destino,$n); $dir=Split-Path $d
  try{
   if(-not (Test-Path -LiteralPath $o)){ Add-Registro "FALTA en el proyecto: $n"; $fallas++; continue }
   if(((Get-Date)-(Get-Item -LiteralPath $o).LastWriteTime).TotalMinutes -lt $MinutosQuieto){ "Recien guardado, va en la proxima vuelta: $n"; continue }
   try{ $h=Get-Huella $o }catch{ "En uso, va en la proxima vuelta: $n"; continue }
   [void](New-Item -ItemType Directory -Force $dir)
   if(Test-Path -LiteralPath $d){
    $hd=Get-Huella $d
    if($hd -eq $h){ $estado[$n]=$h; continue }
    # Si alguien cambio la copia, se guarda su version antes de actualizar.
    if($estado[$n] -ne $hd){
     $g="{0} - editado {1}{2}" -f [IO.Path]::GetFileNameWithoutExtension($d),(Get-Date -Format 'ddMMyy HHmm'),[IO.Path]::GetExtension($d)
     Move-Item -LiteralPath $d -Destination ([IO.Path]::Combine($dir,$g)); Add-Registro "AVISO: la copia tenia cambios de otra persona. Guardada como: $g" }
   }
   $t="$dir\~copia.tmp"; Copy-Item -LiteralPath $o -Destination $t -Force
   if((Get-Huella $t) -ne $h){ Remove-Item -LiteralPath $t -Force; throw 'la copia no quedo igual' }
   Move-Item -LiteralPath $t -Destination $d -Force
   $estado[$n]=$h; Add-Registro "Actualizado: $n"
  }catch{ $fallas++; Add-Registro "ERROR en ${n}: $($_.Exception.Message)" }
 }
 # Lo que ya no esta en el proyecto (borrado o con otro nombre) se aparta en ANTERIORES; no se borra.
 if($completa){ foreach($n in @($estado.Keys)){ if($lista.ContainsKey($n)){ continue }
  try{ $d=[IO.Path]::Combine($destino,$n)
   if(Test-Path -LiteralPath $d){ [void](New-Item -ItemType Directory -Force "$destino\ANTERIORES")
    $g="{0} {1}{2}" -f [IO.Path]::GetFileNameWithoutExtension($d),(Get-Date -Format 'ddMMyy HHmm'),[IO.Path]::GetExtension($d)
    Move-Item -LiteralPath $d -Destination "$destino\ANTERIORES\$g"; Add-Registro "Ya no esta en el proyecto, apartado en ANTERIORES: $n" }
   $estado.Remove($n) }catch{ $fallas++; Add-Registro "ERROR al apartar ${n}: $($_.Exception.Message)" } } }
 [IO.File]::WriteAllLines($fe,[string[]]@($estado.Keys | Sort-Object | ForEach-Object { "$_|$($estado[$_])" }),(New-Object Text.UTF8Encoding $false))
}finally{ $mutex.ReleaseMutex() }
"Revision terminada. Archivos: $($lista.Count). Fallas: $fallas"
if($fallas){ exit 1 } else { exit 0 }
