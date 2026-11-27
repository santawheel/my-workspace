#!/usr/bin/env pwsh
# ai-blog-writer-skills uninstaller for Windows
# Removes only files proven to be owned by this package.
#
#   pwsh -File ./uninstall.ps1 [-ForceAdopt]
#
#   -ForceAdopt (or --force-adopt)
#                  Also remove installed files that were edited after install
#                  and tolerate a deleted managed file. Each edited file is
#                  first copied to ~/.ai-blog-writer-skills/ai-blog-writer-skills-backups/<timestamp>/.

param(
    [string]$Dest,
    [string]$HomeDir,
    [switch]$ForceAdopt,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$RemainingArguments
)

$ErrorActionPreference = "Stop"

if ($Dest) {
    $Dest = [IO.Path]::GetFullPath($Dest)
    $ownerFile = Join-Path $Dest ".ai-blog-writer-skills-owner.json"
    if (-not (Test-Path -LiteralPath $ownerFile -PathType Leaf)) {
        throw "refusing to remove $Dest: owner manifest is missing"
    }
    $receipt = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json
    if ($receipt.owner -ne "ai-blog-writer-skills" -or $receipt.files -eq $null) {
        throw "refusing to remove $Dest: owner manifest is invalid"
    }
    $modified = @()
    foreach ($entry in $receipt.files.PSObject.Properties) {
        $target = Join-Path $Dest $entry.Name
        if (-not (Test-Path -LiteralPath $target -PathType Leaf) -or (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne ([string]$entry.Value).ToLowerInvariant()) {
            $modified += $entry.Name
        }
    }
    $added = @()
    Get-ChildItem -LiteralPath $Dest -Recurse -File -Force | ForEach-Object {
        $relative = $_.FullName.Substring($Dest.Length).TrimStart([System.IO.Path]::DirectorySeparatorChar).Replace('\', '/')
        if ($relative -ne ".ai-blog-writer-skills-owner.json" -and $receipt.files.PSObject.Properties.Name -notcontains $relative -and $_.Extension -ne ".pyc" -and $_.FullName -notmatch "[\\/]__pycache__[\\/]") {
            $added += $relative
        }
    }
    if ($modified.Count -gt 0 -or $added.Count -gt 0) {
        if ($modified.Count -gt 0) { Write-Error "refusing to remove: modified files: $($modified[0..([Math]::Min(9, $modified.Count - 1))] -join ', ')" -ErrorAction Continue }
        if ($added.Count -gt 0) { Write-Error "refusing to remove: user-added files: $($added[0..([Math]::Min(9, $added.Count - 1))] -join ', ')" -ErrorAction Continue }
        exit 2
    }
    $runtimeHome = if ($HomeDir) { [IO.Path]::GetFullPath($HomeDir) } elseif ($env:AI_BLOG_WRITER_HOME) { $env:AI_BLOG_WRITER_HOME } elseif ($env:BLOG_SKILLS_HOME) { $env:BLOG_SKILLS_HOME } else { Join-Path $HOME ".ai-blog-writer-skills" }
    $runtimeHome = [IO.Path]::GetFullPath($runtimeHome)
    $backup = Join-Path $runtimeHome ("backups/" + (Get-Date -Format yyyyMMdd-HHmmss))
    New-Item -ItemType Directory -Force -Path (Split-Path $backup) | Out-Null
    Copy-Item -LiteralPath $Dest -Destination $backup -Recurse -Force
    Remove-Item -LiteralPath $Dest -Recurse -Force
    Write-Host "Uninstalled ai-blog-writer-skills from $Dest (backup: $backup)"
    exit 0
}

function Write-Color($Color, $Text) { Write-Host $Text -ForegroundColor $Color }

function Assert-NoReparseChain($Path) {
    $full = [System.IO.Path]::GetFullPath($Path)
    $root = [System.IO.Path]::GetPathRoot($full)
    $current = $root
    foreach ($part in @($full.Substring($root.Length).Split([System.IO.Path]::DirectorySeparatorChar) | Where-Object { $_ })) {
        $current = Join-Path $current $part
        if (-not (Test-Path -LiteralPath $current)) { break }
        $item = Get-Item -LiteralPath $current -Force
        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "unsafe reparse point in ownership helper path: $current"
        }
    }
}

function Resolve-OwnershipHelper($BlogSkillsDir, $Manifest) {
    if ($PSScriptRoot) {
        $repositoryHelper = Join-Path $PSScriptRoot "scripts/windows_installer_ownership.ps1"
        if (Test-Path -LiteralPath $repositoryHelper -PathType Leaf) {
            Assert-NoReparseChain $repositoryHelper
            return $repositoryHelper
        }
    }
    $installedHelper = Join-Path $BlogSkillsDir "scripts/windows_installer_ownership.ps1"
    if (-not (Test-Path -LiteralPath $installedHelper -PathType Leaf) -or -not (Test-Path -LiteralPath $Manifest -PathType Leaf)) {
        throw "Windows ownership helper is unavailable. Run uninstall.ps1 from the complete reviewed repository."
    }
    Assert-NoReparseChain $Manifest
    Assert-NoReparseChain $installedHelper
    try { $receipt = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json -ErrorAction Stop }
    catch { throw "the installed ownership helper cannot be trusted without a valid v2 receipt" }
    if ($receipt.schema_version -ne 2 -or $receipt.owner -ne "ai-blog-writer-skills-windows-installer") {
        throw "the installed ownership helper cannot be trusted without a valid v2 receipt"
    }
    $records = @($receipt.files | Where-Object { $_.path -eq "scripts/windows_installer_ownership.ps1" })
    if ($records.Count -ne 1 -or ([string]$records[0].sha256) -notmatch '^[0-9a-f]{64}$') {
        throw "the v2 receipt does not uniquely prove ownership of the installed helper"
    }
    $actual = (Get-FileHash -LiteralPath $installedHelper -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne ([string]$records[0].sha256).ToLowerInvariant()) {
        throw "the installed ownership helper was modified"
    }
    return $installedHelper
}

function Resolve-LegacyInventory {
    if ($PSScriptRoot) {
        $candidate = Join-Path $PSScriptRoot "data/legacy-install-ownership.json"
        if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
    }
    return $null
}

function Main {
    $BlogSkillsDir = Join-Path $env:USERPROFILE ".ai-blog-writer-skills"
    $Manifest = Join-Path $BlogSkillsDir "ai-blog-writer-skills-manifest.txt"
    Write-Color Cyan "=== Uninstalling ai-blog-writer-skills ==="
    Write-Host ""

    if (-not (Test-Path -LiteralPath $Manifest)) {
        Write-Color Yellow "  No installation manifest found at $Manifest."
        Write-Color Yellow "  Nothing was removed: this uninstaller only deletes files that a manifest proves it installed."
        Write-Color Yellow "  Installed as a the agent runtime plugin? Remove it with: /plugin uninstall ai-blog-writer-skills@agricidaniel-blog"
        Write-Color Yellow "  Installed by an older release? Files under ~/.ai-blog-writer-skills are left untouched; review them yourself first."
        return
    }

    $OwnershipHelper = Resolve-OwnershipHelper $BlogSkillsDir $Manifest
    $LegacyInventory = Resolve-LegacyInventory
    . $OwnershipHelper
    Invoke-BlogSkillsUninstall $BlogSkillsDir $Manifest $LegacyInventory $script:ForceAdoptRequested

    Write-Color Yellow "  Shared Google credentials under ~/.config/ai-blog-writer-skills were left intact."
    Write-Host ""
    Write-Color Cyan "=== ai-blog-writer-skills uninstalled ==="
    Write-Host ""
    Write-Color Yellow "Restart the agent runtime to complete removal."
}

$script:ForceAdoptRequested = [bool]$ForceAdopt
foreach ($Argument in @($RemainingArguments | Where-Object { $null -ne $_ })) {
    switch ($Argument) {
        "--force-adopt" { $script:ForceAdoptRequested = $true }
        { $_ -in @("-h", "--help", "-?") } {
            Write-Host "Usage: pwsh -File ./uninstall.ps1 [-ForceAdopt | --force-adopt] [--help]"
            Write-Host "  -ForceAdopt  Also remove installed files edited after install (each is backed up to ~/.ai-blog-writer-skills/ai-blog-writer-skills-backups/<timestamp>/ first)."
            exit 0
        }
        default {
            [Console]::Error.WriteLine("ERROR: unknown option: $Argument (supported: -ForceAdopt, --force-adopt, --help)")
            exit 2
        }
    }
}

try { Main }
catch {
    Write-Error "ai-blog-writer-skills uninstall refused without complete ownership proof: $($_.Exception.Message)"
    exit 1
}
