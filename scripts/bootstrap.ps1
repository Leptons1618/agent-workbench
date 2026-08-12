#Requires -Version 5.1
<#
.SYNOPSIS
  Bootstrap Agent Workbench (profile install) or bootstrap a project.
.EXAMPLE
  .\scripts\bootstrap.ps1 -Profile core
  .\scripts\bootstrap.ps1 -Profile frontend -SkillsDir $env:TEMP\awb-skills -DryRun
  .\scripts\bootstrap.ps1 -ProjectPath C:\path\to\project
#>
param(
  [string]$Profile = "core",
  [string]$ProjectPath = "",
  [string]$SkillsDir = "",
  [switch]$DryRun,
  [switch]$Force,
  [switch]$Yes,
  [switch]$Json
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $Root "scripts\lib"

$pyArgs = @()
if ($SkillsDir) { $pyArgs += @("--skills-dir", $SkillsDir) }

if ($ProjectPath) {
  $cmd = @("project-bootstrap", $ProjectPath)
  if ($Force) { $cmd += "--force" }
  if ($Yes) { $cmd += "--yes" }
  if ($Json) { $cmd += "--json" }
} else {
  $cmd = @("bootstrap", "--profile", $Profile)
  if ($DryRun) { $cmd += "--dry-run" }
  if ($Force) { $cmd += "--force" }
  if ($Json) { $cmd += "--json" }
}

$all = $pyArgs + $cmd
Write-Host "python -m workbench $($all -join ' ')"
python -m workbench @all
exit $LASTEXITCODE
