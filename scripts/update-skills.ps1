#Requires -Version 5.1
param(
  [Parameter(Mandatory = $true)][string[]]$Skills,
  [string]$SkillsDir = "",
  [switch]$Yes,
  [switch]$Json
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $Root "scripts\lib"
$argsList = @()
if ($SkillsDir) { $argsList += @("--skills-dir", $SkillsDir) }
$argsList += @("update") + $Skills
if ($Yes) { $argsList += "--yes" }
if ($Json) { $argsList += "--json" }
python -m workbench @argsList
exit $LASTEXITCODE
