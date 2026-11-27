#!/usr/bin/env pwsh
# ai-blog-writer-skills installer for Windows
# Installs the blog skill ecosystem to ~/.ai-blog-writer-skills/skills/ and ~/.ai-blog-writer-skills/agents/
#
# Install (download first, then run so you can inspect it):
#   irm https://raw.githubusercontent.com/xiaohongaiweno/my-workspace/main/ai-blog-writer-skills/install.ps1 -OutFile install.ps1
#   pwsh -File ./install.ps1 [-ForceAdopt]
#
#   -ForceAdopt (or --force-adopt)
#                           Replace installed files that were edited after
#                           install, and tolerate a deleted managed file. Each
#                           edited file is first copied to
#                           ~/.ai-blog-writer-skills/ai-blog-writer-skills-backups/<timestamp>/.
#   BLOG_SKIP_PIP=1  Skip the optional Python dependency step.

param(
    [string]$Dest,
    [string]$HomeDir,
    [switch]$ForceAdopt,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$RemainingArguments
)

$ErrorActionPreference = "Stop"
$BlogSkillsVersion = "2.3.2"

if ($Dest) {
    $Dest = [IO.Path]::GetFullPath($Dest)
    $runtimeHome = if ($HomeDir) { [IO.Path]::GetFullPath($HomeDir) } elseif ($env:AI_BLOG_WRITER_HOME) { $env:AI_BLOG_WRITER_HOME } elseif ($env:BLOG_SKILLS_HOME) { $env:BLOG_SKILLS_HOME } else { Join-Path $HOME ".ai-blog-writer-skills" }
    $runtimeHome = [IO.Path]::GetFullPath($runtimeHome)
    $sourceRoot = $PSScriptRoot
    $ownerFile = Join-Path $Dest ".ai-blog-writer-skills-owner.json"
    if ((Test-Path -LiteralPath $Dest) -and @(Get-ChildItem -LiteralPath $Dest -Force).Count -gt 0 -and -not (Test-Path -LiteralPath $ownerFile)) {
        throw "refusing to install into non-empty directory without an owner manifest: $Dest"
    }
    if (Test-Path -LiteralPath $ownerFile -PathType Leaf) {
        $receipt = Get-Content -LiteralPath $ownerFile -Raw | ConvertFrom-Json
        if ($receipt.files -eq $null) { throw "refusing to install: owner manifest has no file ledger" }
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
            if ($modified.Count -gt 0) { Write-Error "refusing to install: modified files: $($modified[0..([Math]::Min(9, $modified.Count - 1))] -join ', ')" -ErrorAction Continue }
            if ($added.Count -gt 0) { Write-Error "refusing to install: user-added files: $($added[0..([Math]::Min(9, $added.Count - 1))] -join ', ')" -ErrorAction Continue }
            exit 2
        }
    }
    New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    Get-ChildItem -LiteralPath $sourceRoot -Force | Where-Object { $_.Name -notin @(".git", ".superpowers", "__pycache__", ".pytest_cache") } | Copy-Item -Destination $Dest -Recurse -Force
    python3 (Join-Path $Dest "adapters/bootstrap.py") --root $Dest --runtime-home $runtimeHome --format json | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "bootstrap failed" }
    Write-Host "doctor:"
    python3 (Join-Path $Dest "adapters/doctor.py") --root $Dest
    $fileLedger = @{}
    Get-ChildItem -LiteralPath $Dest -Recurse -File -Force | Where-Object {
        $_.Name -ne ".ai-blog-writer-skills-owner.json" -and $_.Extension -ne ".pyc" -and $_.FullName -notmatch "[\\/]__pycache__[\\/]"
    } | ForEach-Object {
        $relative = $_.FullName.Substring($Dest.Length).TrimStart([System.IO.Path]::DirectorySeparatorChar).Replace('\', '/')
        $fileLedger[$relative] = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $ownerPayload = [ordered]@{ owner = "ai-blog-writer-skills"; version = $BlogSkillsVersion; files = $fileLedger }
    $ownerPayload | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $ownerFile -Encoding utf8
    Write-Host "Installed ai-blog-writer-skills -> $Dest"
    exit 0
}

function Write-Color($Color, $Text) { Write-Host $Text -ForegroundColor $Color }

function Resolve-BlogSkillsGitApplication {
    $applications = @(Get-Command git -CommandType Application -All -ErrorAction Stop)
    if ($applications.Count -eq 0) { throw "Git executable was not found" }
    # Get-Command -All returns commands in execution-precedence order. Keep one
    # ApplicationInfo so its Source cannot expand into concatenated paths.
    return $applications[0]
}

function Invoke-BlogSkillsGit($GitCommand, [string[]]$Arguments, [switch]$CaptureOutput) {
    # Windows PowerShell 5.1 promotes redirected native stderr to an error
    # record. Git writes routine progress there, so use its exit code as the
    # failure signal while this one native invocation is in progress.
    $previousErrorActionPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        if ($CaptureOutput) {
            $commandOutput = @(& $GitCommand.Source @Arguments 2>$null)
        } else {
            & $GitCommand.Source @Arguments *> $null
            $commandOutput = @()
        }
        $exitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }
    return [PSCustomObject]@{ ExitCode = $exitCode; Output = $commandOutput }
}

function Assert-BlogSkillsGitInputs($Repo, $Ref, $Url, $UrlWasSupplied) {
    # BLOG_REPO, BLOG_REF and BLOG_URL reach git as
    # arguments. Reject anything that git could read as an option or a
    # command-bearing transport before it gets there.
    if (-not $UrlWasSupplied -and $Repo -notmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$') {
        throw "BLOG_REPO must look like owner/name: $Repo"
    }
    if ($Ref -notmatch '^[A-Za-z0-9][A-Za-z0-9._/+@-]*$' -or $Ref.Contains('..') -or $Ref.EndsWith('/') -or $Ref.EndsWith('.lock')) {
        throw "BLOG_REF must be a tag, branch or commit name that does not start with '-': $Ref"
    }
    if ($Url -match '^-' -or $Url -match '[\x00-\x1f\x7f]' -or $Url -match '^(ext|fd)::') {
        throw "BLOG_URL must be a repository URL or path that does not start with '-' and has no control characters or command transports."
    }
}

function Assert-BlogSkillsNoReparsePath($Path) {
    $full = [System.IO.Path]::GetFullPath($Path)
    $root = [System.IO.Path]::GetPathRoot($full)
    $current = $root
    foreach ($part in @($full.Substring($root.Length).Split([System.IO.Path]::DirectorySeparatorChar) | Where-Object { $_ })) {
        $current = Join-Path $current $part
        if (-not (Test-Path -LiteralPath $current)) { break }
        $item = Get-Item -LiteralPath $current -Force
        if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
            throw "unsafe reparse point in temporary path: $current"
        }
    }
}

function New-BlogSkillsOwnedTempRoot($Purpose, $Identifier) {
    if ($Purpose -notin @('install', 'pip')) { throw "invalid temporary directory purpose" }
    $suffix = if ($Identifier) { $Identifier.ToLowerInvariant() } else { [System.Guid]::NewGuid().ToString('N') }
    if ($suffix -notmatch '^[0-9a-f]{32}$') { throw "invalid bootstrap directory identifier" }
    $temp = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
    Assert-BlogSkillsNoReparsePath $temp
    $root = Join-Path $temp ("ai-blog-writer-skills-" + $Purpose + "-" + $suffix)
    New-Item -ItemType Directory -Path $root -ErrorAction Stop | Out-Null
    Assert-BlogSkillsNoReparsePath $root
    $token = [System.Guid]::NewGuid().ToString('N')
    $marker = Join-Path $root ".ai-blog-writer-skills-bootstrap-owner"
    $stream = $null
    try {
        $stream = [System.IO.File]::Open($marker, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($token)
        $stream.Write($bytes, 0, $bytes.Length)
    } catch {
        Remove-Item -LiteralPath $root -Force -ErrorAction SilentlyContinue
        throw
    } finally {
        if ($stream) { $stream.Dispose() }
    }
    return [PSCustomObject]@{ Root = $root; Token = $token }
}

function Remove-BlogSkillsOwnedTempRoot($Root, $Token) {
    if (-not $Root -or -not $Token -or -not (Test-Path -LiteralPath $Root -PathType Container)) { return }
    $fullRoot = [System.IO.Path]::GetFullPath($Root).TrimEnd('\', '/')
    $tempRoot = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath()).TrimEnd('\', '/')
    if (-not (Split-Path -Parent $fullRoot).Equals($tempRoot, [System.StringComparison]::OrdinalIgnoreCase) -or
        (Split-Path -Leaf $fullRoot) -notmatch '^ai-blog-writer-skills-(install|pip)-[0-9a-f]{32}$') {
        Write-Warning "refusing to clean an unexpected bootstrap path: $fullRoot"
        return
    }
    try { Assert-BlogSkillsNoReparsePath $fullRoot }
    catch {
        Write-Warning "refusing to clean an unsafe bootstrap path: $fullRoot"
        return
    }
    $rootItem = Get-Item -LiteralPath $fullRoot -Force
    if (($rootItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) {
        Write-Warning "refusing to clean a reparse-point bootstrap path: $fullRoot"
        return
    }
    $marker = Join-Path $fullRoot ".ai-blog-writer-skills-bootstrap-owner"
    if (-not (Test-Path -LiteralPath $marker -PathType Leaf)) {
        Write-Warning "refusing to clean a bootstrap path without its ownership marker: $fullRoot"
        return
    }
    $markerItem = Get-Item -LiteralPath $marker -Force
    try { $markerToken = [System.IO.File]::ReadAllText($marker) }
    catch {
        Write-Warning "refusing to clean an unreadable bootstrap ownership marker: $fullRoot"
        return
    }
    if (($markerItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0 -or $markerToken -ne $Token) {
        Write-Warning "refusing to clean a bootstrap path with invalid ownership evidence: $fullRoot"
        return
    }
    Remove-Item -LiteralPath $fullRoot -Recurse -Force -ErrorAction SilentlyContinue
}

function Count-Files($Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return 0 }
    return @(Get-ChildItem -LiteralPath $Path -Recurse -File | Where-Object {
        $_.FullName -notmatch '[\\/]+__pycache__[\\/]+' -and $_.Name -notlike '*.pyc'
    }).Count
}

function Test-Python311($PythonCommand) {
    try {
        & $PythonCommand.Source -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" *> $null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

function Find-Python311 {
    # Windows ships python.exe and python3.exe Microsoft Store stubs that sit on
    # PATH but are not Python. Take the first candidate that really runs
    # Python 3.11+; if none does, return the first one found so the caller can
    # report its version (or the missing interpreter) as before. The py launcher
    # is last and runs the default Python 3 install.
    $first = $null
    foreach ($name in @("python", "python3", "py")) {
        foreach ($candidate in @(Get-Command $name -CommandType Application -All -ErrorAction SilentlyContinue)) {
            if (-not $first) { $first = $candidate }
            if (Test-Python311 $candidate) { return $candidate }
        }
    }
    return $first
}

function Test-PythonHasPip($PythonCommand) {
    try {
        & $PythonCommand.Source -m pip --version *> $null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

function Test-PythonInVirtualEnvironment($PythonCommand) {
    try {
        & $PythonCommand.Source -c "import sys; raise SystemExit(0 if sys.prefix != sys.base_prefix else 1)" *> $null
        return $LASTEXITCODE -eq 0
    } catch { return $false }
}

function Write-VirtualEnvironmentHelp {
    Write-Color Yellow "  Install the extras in a virtual environment instead:"
    Write-Color Yellow "    python -m venv `$HOME\.ai-blog-writer-skills-venv"
    Write-Color Yellow "    `$HOME\.ai-blog-writer-skills-venv\Scripts\python.exe -m pip install -r requirements.txt"
    Write-Color Yellow "  Run the helper scripts with that python.exe. To skip this step on later runs: `$env:BLOG_SKIP_PIP = '1'"
}

function Get-PythonVersion($PythonCommand) {
    try { return (& $PythonCommand.Source -c "import sys; print('%d.%d.%d' % sys.version_info[:3])" 2>$null).Trim() }
    catch { return "unknown" }
}

function Print-Commands($SkillMd) {
    if (-not (Test-Path -LiteralPath $SkillMd)) { return }
    Get-Content -LiteralPath $SkillMd | ForEach-Object {
        if ($_ -match '^\|\s*`/blog\s+([^`]+)`\s*\|\s*([^|]+)\|') {
            $cmd = ("/blog " + $Matches[1]).Replace('\|', '|').Trim()
            Write-Color Cyan ("    {0,-38} {1}" -f $cmd, $Matches[2].Trim())
        }
    }
}

function Main {
    Write-Color Cyan @"

   ╔══════════════════════════════════════╗
   ║         ai-blog-writer-skills Installer        ║
   ║  Blog Content Engine for the agent runtime ║
   ╚══════════════════════════════════════╝

"@
    Write-Color White "Release: $BlogSkillsVersion"
    Write-Color White ""

    $BootstrapRoot = $null
    $BootstrapToken = $null
    $BootstrapOwned = $false
    try {
        if ($PSScriptRoot -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot "skills/blog"))) {
            $ScriptDir = $PSScriptRoot
        } else {
            $Repo = if ($env:BLOG_REPO) { $env:BLOG_REPO } else { "xiaohongaiweno/my-workspace" }
            $Ref = if ($env:BLOG_REF) { $env:BLOG_REF } else { "main" }
            $Url = if ($env:BLOG_URL) { $env:BLOG_URL } else { "https://github.com/$Repo.git" }
            Assert-BlogSkillsGitInputs $Repo $Ref $Url ([bool]$env:BLOG_URL)
            Write-Color White "Cloning ai-blog-writer-skills from $Repo ($Ref)..."
            $bootstrap = New-BlogSkillsOwnedTempRoot 'install' $env:BLOG_TEST_BOOTSTRAP_GUID
            $BootstrapRoot = $bootstrap.Root
            $BootstrapToken = $bootstrap.Token
            $BootstrapOwned = $true
            $CheckoutDir = Join-Path $BootstrapRoot "checkout"
            Assert-BlogSkillsNoReparsePath $BootstrapRoot
            $GitCommand = Resolve-BlogSkillsGitApplication
            $clone = Invoke-BlogSkillsGit $GitCommand @("clone", "--depth", "1", "--branch", $Ref, "--", $Url, $CheckoutDir)
            if ($clone.ExitCode -ne 0) {
                $CheckoutDir = Join-Path $BootstrapRoot "checkout-fallback"
                Assert-BlogSkillsNoReparsePath $BootstrapRoot
                $clone = Invoke-BlogSkillsGit $GitCommand @("clone", "--", $Url, $CheckoutDir)
                if ($clone.ExitCode -ne 0) { throw "unable to clone repository (git exit $($clone.ExitCode))" }
                $checkout = Invoke-BlogSkillsGit $GitCommand @("-C", $CheckoutDir, "checkout", "--detach", $Ref, "--")
                if ($checkout.ExitCode -ne 0) { throw "unable to check out requested ref (git exit $($checkout.ExitCode))" }
            }
            $ScriptDir = $CheckoutDir
            $revParse = Invoke-BlogSkillsGit $GitCommand @("-C", $ScriptDir, "rev-parse", "--short", "HEAD") -CaptureOutput
            if ($revParse.ExitCode -ne 0) { throw "unable to identify checked out revision (git exit $($revParse.ExitCode))" }
            $CheckedOut = ($revParse.Output -join "`n").Trim()
            Write-Color Green "  + checked out $CheckedOut"
            if ($Ref -eq "main") { Write-Color Yellow "  Tip: set BLOG_REF to a tag or commit SHA for a pinned install." }

            # The selected ref owns its installation semantics. This also keeps
            # pinned older refs working when they predate the current ownership
            # helper or reviewed legacy inventory.
            $SelectedInstaller = Join-Path $ScriptDir "install.ps1"
            if (-not (Test-Path -LiteralPath $SelectedInstaller -PathType Leaf)) {
                throw "selected ref does not contain install.ps1: $Ref"
            }
            Assert-BlogSkillsNoReparsePath $SelectedInstaller
            $HostExecutable = (Get-Process -Id $PID).Path
            $childArguments = @("-NoProfile", "-File", ('"' + $SelectedInstaller + '"'))
            # Forward the option only when set: an older selected ref may not declare it.
            if ($script:ForceAdoptRequested) { $childArguments += "-ForceAdopt" }
            $child = Start-Process -FilePath $HostExecutable -ArgumentList $childArguments -NoNewWindow -Wait -PassThru
            if ($child.ExitCode -ne 0) { throw "selected ref installer failed with exit $($child.ExitCode)" }
            return
        }

        $OwnershipHelper = Join-Path $ScriptDir "scripts/windows_installer_ownership.ps1"
        $LegacyInventory = Join-Path $ScriptDir "data/legacy-install-ownership.json"
        if (-not (Test-Path -LiteralPath $OwnershipHelper -PathType Leaf)) { throw "Windows ownership helper is missing: $OwnershipHelper" }
        if (-not (Test-Path -LiteralPath $LegacyInventory -PathType Leaf)) { throw "Reviewed legacy ownership inventory is missing: $LegacyInventory" }
        $cursor = [IO.Path]::GetFullPath($OwnershipHelper)
        while ($cursor -and $cursor -ne [IO.Path]::GetPathRoot($cursor)) {
            $item = Get-Item -LiteralPath $cursor -Force -ErrorAction SilentlyContinue
            if ($item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                throw "refusing to dot-source reparse path: $cursor"
            }
            $cursor = Split-Path -Path $cursor -Parent
        }
        . $OwnershipHelper

        $PythonCmd = Find-Python311
        if (-not $PythonCmd) {
            throw "Python 3.11+ is required for the skill scripts."
        } elseif (-not (Test-Python311 $PythonCmd)) {
            throw "Python $(Get-PythonVersion $PythonCmd) found; 3.11+ is required."
        }

        $BlogSkillsDir = if ($env:AI_BLOG_WRITER_HOME) { $env:AI_BLOG_WRITER_HOME } elseif ($env:BLOG_SKILLS_HOME) { $env:BLOG_SKILLS_HOME } else { Join-Path $env:USERPROFILE ".ai-blog-writer-skills" }
        $BlogSkillsDir = [IO.Path]::GetFullPath($BlogSkillsDir)
        $Manifest = Join-Path $BlogSkillsDir "ai-blog-writer-skills-manifest.txt"
        Write-Color White "Preflighting ownership and staging package files..."
        $Stats = Invoke-BlogSkillsInstall $ScriptDir $BlogSkillsDir $Manifest $LegacyInventory $BlogSkillsVersion $script:ForceAdoptRequested

        # One of: installed, skipped, failed. A failed step is reported in the
        # final banner instead of a clean completion.
        $DependencyStatus = "skipped"
        $reqFile = Join-Path $ScriptDir "requirements.txt"
        if (-not (Test-Path -LiteralPath $reqFile)) {
            Write-Color White "No requirements.txt in this checkout; skipping Python dependencies."
        } elseif ($env:BLOG_SKIP_PIP -eq "1") {
            Write-Color Yellow "Skipping Python dependencies (BLOG_SKIP_PIP=1)."
        } elseif (-not $PythonCmd) {
            Write-Color Yellow "  Skipped: Python not found. Manual install: pip install --user -r requirements.txt"
        } elseif (-not (Test-Python311 $PythonCmd)) {
            Write-Color Yellow "  Skipped: Python 3.11+ is required for the dependencies."
            Write-VirtualEnvironmentHelp
        } elseif (-not (Test-PythonHasPip $PythonCmd)) {
            Write-Color Yellow "  Skipped: pip is not available for $($PythonCmd.Source)."
            Write-VirtualEnvironmentHelp
        } else {
            Write-Color White "Installing Python dependencies..."
            if ($PythonCmd) {
                # Same policy as install.sh: pip --user outside a virtual
                # environment, never an elevated or system-wide install.
                $pipArguments = @("-m", "pip", "install", "--quiet")
                $inVirtualEnvironment = Test-PythonInVirtualEnvironment $PythonCmd
                if (-not $inVirtualEnvironment) { $pipArguments += "--user" }
                $pipArguments += @("-r", ('"' + $reqFile + '"'))
                $pipTemp = New-BlogSkillsOwnedTempRoot 'pip' $env:BLOG_TEST_PIP_GUID
                $pipRoot = $pipTemp.Root
                $pipToken = $pipTemp.Token
                $pipLog = Join-Path $pipRoot "pip-stderr.log"
                $retainPipLog = $true
                try {
                    Assert-BlogSkillsNoReparsePath $pipRoot
                    if (Test-Path -LiteralPath $pipLog) { throw "refusing a pre-existing pip log path: $pipLog" }
                    $proc = Start-Process -FilePath $PythonCmd.Source -ArgumentList $pipArguments -RedirectStandardError $pipLog -NoNewWindow -Wait -PassThru
                    Assert-BlogSkillsNoReparsePath $pipLog
                    if ($proc.ExitCode -eq 0) {
                        $DependencyStatus = "installed"
                        Write-Color Green "  Python dependencies installed."
                        if (-not $inVirtualEnvironment) { Write-Color Green "  Installed into your user site-packages (pip --user), not system-wide." }
                        $retainPipLog = $false
                    } else {
                        $DependencyStatus = "failed"
                        Write-Color Yellow "  WARNING: pip install failed (exit $($proc.ExitCode)). The skills are installed; only the optional Python extras are missing."
                        Write-Color Yellow "  See retained log: $pipLog"
                        $firstError = Get-Content -LiteralPath $pipLog -TotalCount 1 -ErrorAction SilentlyContinue
                        if ($firstError) { Write-Color Yellow "  First error: $firstError" }
                        if (Select-String -LiteralPath $pipLog -Pattern "externally-managed-environment" -Quiet -ErrorAction SilentlyContinue) {
                            Write-Color Yellow "  This Python is externally managed (PEP 668), so pip refuses to install into it."
                        }
                        Write-VirtualEnvironmentHelp
                    }
                } catch {
                    $DependencyStatus = "failed"
                    Write-Color Yellow "  WARNING: pip could not be started: $($_.Exception.Message)"
                    if (Test-Path -LiteralPath $pipLog -PathType Leaf) {
                        try {
                            Assert-BlogSkillsNoReparsePath $pipLog
                            Write-Color Yellow "  See retained log: $pipLog"
                        } catch {
                            Write-Color Yellow "  The pip log path was unsafe and was not opened."
                        }
                    } else {
                        $retainPipLog = $false
                    }
                    Write-VirtualEnvironmentHelp
                } finally {
                    if (-not $retainPipLog) { Remove-BlogSkillsOwnedTempRoot $pipRoot $pipToken }
                }
            }
        }

        $SkillDir = Join-Path $BlogSkillsDir "skills"
        if ($DependencyStatus -eq "failed") {
            Write-Color Yellow @"

   ╔══════════════════════════════════════════════╗
   ║  Skills installed. Python dependencies FAILED ║
   ╚══════════════════════════════════════════════╝

"@
        } else {
            Write-Color Cyan @"

   ╔══════════════════════════════════════╗
   ║       Installation Complete!         ║
   ╚══════════════════════════════════════╝

"@
        }
        Write-Color White "Installed:"
        Write-Color Green "  Main skill:   blog/ (orchestrator + $(Count-Files (Join-Path $SkillDir 'blog/references')) references + $(Count-Files (Join-Path $SkillDir 'blog/templates')) templates)"
        Write-Color Green "  Sub-skills:   $($Stats.SubSkillCount) installed"
        Write-Color Green "  Agents:       $($Stats.AgentCount) specialists"
        Write-Color Green "  Scripts:      $($Stats.RootScriptCount) root-level + per-skill scripts"
        Write-Color Green "  Manifest:     $Manifest"
        if ($DependencyStatus -eq "failed") {
            Write-Color Yellow "  Python deps:  FAILED (the optional extras are missing; see the warning above)"
        } elseif ($DependencyStatus -eq "skipped") {
            Write-Color Yellow "  Python deps:  not installed (skipped)"
        } else {
            Write-Color Green "  Python deps:  installed"
        }
        Write-Color White ""
        Write-Color White "Commands available:"
        Print-Commands (Join-Path $ScriptDir "skills/blog/SKILL.md")
        Write-Color White ""
        Write-Color White "Optional: AI Features (same API key for both)"
        Write-Color Cyan  "  /blog image setup             Configure Gemini image generation"
        Write-Color Cyan  "  /blog audio setup             Configure Gemini TTS audio narration"
        Write-Color White "  Requires: Google AI API key (free at https://aistudio.google.com/apikey)"
        Write-Color White ""
        Write-Color Yellow "Restart the agent runtime to activate the new skill."
    } finally {
        if ($BootstrapOwned) { Remove-BlogSkillsOwnedTempRoot $BootstrapRoot $BootstrapToken }
    }
}

$script:ForceAdoptRequested = [bool]$ForceAdopt
foreach ($Argument in @($RemainingArguments | Where-Object { $null -ne $_ })) {
    switch ($Argument) {
        "--force-adopt" { $script:ForceAdoptRequested = $true }
        { $_ -in @("-h", "--help", "-?") } {
            Write-Host "Usage: pwsh -File ./install.ps1 [-ForceAdopt | --force-adopt] [--help]"
            Write-Host "  -ForceAdopt  Replace installed files edited after install (each is backed up to ~/.ai-blog-writer-skills/ai-blog-writer-skills-backups/<timestamp>/ first)."
            Write-Host "  BLOG_SKIP_PIP=1 skips the optional Python dependency step."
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
    Write-Error "ai-blog-writer-skills installation failed before ownership could be committed: $($_.Exception.Message)"
    exit 1
}
