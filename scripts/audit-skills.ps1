#Requires -Version 5.1
param(
  [string]$SkillsDir = "",
  [switch]$NoSecurity,
  [switch]$Json
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $Root "scripts\lib"
$argsList = @()
if ($SkillsDir) { $argsList += @("--skills-dir", $SkillsDir) }
$argsList += @("audit")
if ($NoSecurity) { $argsList += "--no-security" }
if ($Json) { $argsList += "--json" }
python -m workbench @argsList
exit $LASTEXITCODE
