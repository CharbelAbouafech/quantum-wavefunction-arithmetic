# Run this first in every PowerShell session:  . .\scripts\env.ps1
# It keeps temporary files and caches inside the project folder.
$root = Split-Path -Parent $PSScriptRoot
foreach ($d in 'temp', 'pip', 'mpl') { New-Item -ItemType Directory -Force "$root\.tmp\$d" | Out-Null }
$env:TEMP = "$root\.tmp\temp"
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = "$root\.tmp\pip"
$env:MPLCONFIGDIR = "$root\.tmp\mpl"
$env:PYTHONNOUSERSITE = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
