#Requires -Version 5.1
param(
  [string]$Profile = "core",
  [string]$SkillsDir = "",
  [switch]$DryRun,
  [switch]$Force,
  [switch]$Json
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $Root "scripts\lib"
$argsList = @()
if ($SkillsDir) { $argsList += @("--skills-dir", $SkillsDir) }
$argsList += @("install", "--profile", $Profile)
if ($DryRun) { $argsList += "--dry-run" }
if ($Force) { $argsList += "--force" }
if ($Json) { $argsList += "--json" }
python -m workbench @argsList
exit $LASTEXITCODE
