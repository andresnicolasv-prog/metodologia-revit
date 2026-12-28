# Construye el modelo desde las tablas de "datos", sin clics.
# Crea siempre una version nueva: nunca sobrescribe una anterior.
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File .\construir.ps1 -Nombre "Obra_v01"
param(
 [Parameter(Mandatory=$true)][ValidatePattern('^[\w\- ]+$')][string]$Nombre,
 [string]$Trabajo="$env:TEMP\constructor_revit",
 [string]$Revit='2027',
 [double]$MemoriaMinimaGB=4,
 [int]$Minutos=9
)
$ErrorActionPreference='Stop'
$aqui=Split-Path -Parent $MyInvocation.MyCommand.Path
$versiones=Join-Path $aqui 'versiones'
$salida=Join-Path $versiones $Nombre
if(Test-Path -LiteralPath $salida){ throw "Ya existe la version $Nombre. Usa otro nombre." }

# Las versiones anteriores deben seguir identicas a como se crearon.
function Test-Versiones {
 $mal=@()
 if(Test-Path -LiteralPath $versiones){
  foreach($v in Get-ChildItem -LiteralPath $versiones -Directory){
   $h=Join-Path $v.FullName 'huellas.csv'
   if(-not (Test-Path -LiteralPath $h)){ $mal+="$($v.Name): sin huellas, no se puede comprobar"; continue }
   foreach($r in Import-Csv -LiteralPath $h -Delimiter ';' -Encoding UTF8){
    $f=Join-Path $v.FullName $r.archivo
    if(-not (Test-Path -LiteralPath $f)){ $mal+="$($v.Name): falta $($r.archivo)" }
    elseif((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne $r.sha256){ $mal+="$($v.Name): cambio $($r.archivo)" }
   } } }
 $mal
}
$cambios=@(Test-Versiones)
if($cambios.Count){ 'AVISO: versiones anteriores con cambios:'; $cambios }

$cli=Join-Path $env:APPDATA 'pyRevit-Master\bin\pyrevit.exe'
if(-not (Test-Path -LiteralPath $cli)){ throw "No esta pyRevit en $cli" }
$libre=[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1)
if($libre -lt $MemoriaMinimaGB){ "DETENIDO: hay $libre GB de memoria libre y se piden $MemoriaMinimaGB."; exit 1 }

$c=Join-Path $Trabajo (Get-Date -Format yyyyMMdd_HHmmss)
$datos=Join-Path $c 'datos'
[void](New-Item -ItemType Directory -Force $datos)
Copy-Item (Join-Path $aqui 'datos\*.csv') $datos
Copy-Item (Join-Path $aqui 'cuadro.py') $c
$py=[IO.File]::ReadAllText((Join-Path $aqui 'construir_modelo.py'),[Text.Encoding]::UTF8).Replace('@@CARPETA@@',$c)
$etapa=Join-Path $c 'etapa.py'; $res=Join-Path $c 'resultado.txt'
[IO.File]::WriteAllText($etapa,$py,(New-Object Text.UTF8Encoding $false))
$antes=@(Get-Process Revit -ErrorAction Ignore | ForEach-Object { $_.Id })
$p=Start-Process $cli -ArgumentList "run `"$etapa`" --revit=$Revit" -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $c 'pyrevit.txt') -RedirectStandardError (Join-Path $c 'pyrevit_error.txt')
$fin=(Get-Date).AddMinutes($Minutos); $t=''
while((Get-Date) -lt $fin){
 Start-Sleep -Seconds 3
 if(Test-Path -LiteralPath $res){ try{ $t=[IO.File]::ReadAllText($res) }catch{} }
 if($t -match 'FIN CORRECTO|ERROR'){ break }
 if($p.HasExited -and -not (Get-Process Revit -ErrorAction Ignore | Where-Object { $antes -notcontains $_.Id })){ break }
}
if($t){ $t }else{ 'El script no alcanzo a partir.'; Get-Content (Join-Path $c 'pyrevit.txt'),(Join-Path $c 'pyrevit_error.txt') -ErrorAction Ignore }
"Carpeta de trabajo: $c"
Start-Sleep -Seconds 8
$quedan=@(Get-Process Revit -ErrorAction Ignore | Where-Object { $antes -notcontains $_.Id } | ForEach-Object { $_.Id })
if($quedan.Count){ "Quedo abierto otro Revit: proceso $($quedan -join ', '). No se cierra por la fuerza." }
if($t -notmatch 'FIN CORRECTO'){ exit 1 }

$usados=Join-Path $salida 'datos usados'
[void](New-Item -ItemType Directory -Force $usados)
Copy-Item (Join-Path $c 'resultado.rvt') (Join-Path $salida "$Nombre.rvt")
Copy-Item $res (Join-Path $salida 'registro.txt')
foreach($n in 'cantidades netas.csv','cuadro de cantidades.csv','trabajos sin partida.csv'){ Copy-Item (Join-Path $c $n) $salida }
Copy-Item (Join-Path $datos '*.csv') $usados
Get-ChildItem (Join-Path $c 'foto*.png') -ErrorAction Ignore | Copy-Item -Destination $salida
$h=@(Get-ChildItem -LiteralPath $salida -Recurse -File | ForEach-Object { [pscustomobject]@{ archivo=$_.FullName.Substring($salida.Length+1); sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } })
$h | Export-Csv -LiteralPath (Join-Path $salida 'huellas.csv') -Delimiter ';' -NoTypeInformation -Encoding UTF8
"Version creada: $(Join-Path $salida "$Nombre.rvt")"
