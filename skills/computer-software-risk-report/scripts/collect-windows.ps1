<#
.SYNOPSIS
  Stage 1 collector of the computer-software-risk-report skill (Windows).

.DESCRIPTION
  Read-only inventory of installed software on Windows. Writes one JSON
  snapshot (schema_version 1) to -OutputPath and nothing else.

  - No network: winget is never run; Chocolatey is only asked for local
    packages; package-manager update notifiers and downloads are disabled
    through child-process environment variables.
  - No system changes: nothing is installed, updated or accepted.
  - No interactive prompts: every external command runs with stdin closed
    and a 60-second timeout.
  - Privacy: the user profile path becomes "~" (case-insensitive, 8.3 short
    path included); paths in user content folders (Documents, Desktop,
    Downloads, Pictures, Videos, Music, OneDrive, and any other folder under
    the profile outside the allowlist) are masked as "~/<user-content>/...";
    user name, host name and account SIDs are never written.
  - Administrator rights are not required.

  Compatible with Windows PowerShell 5.1. This file is ASCII-only on purpose
  (Windows PowerShell 5.1 reads BOM-less files as the ANSI code page).

.PARAMETER OutputPath
  Required. File path of the JSON snapshot to write (UTF-8, no BOM).

.PARAMETER MachineAlias
  Optional. Machine alias written to the snapshot. Default: win-01.

.EXAMPLE
  powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File collect-windows.ps1 -OutputPath .\win-01-inventory-2025-01-15-v1.json -MachineAlias win-01
#>
[CmdletBinding()]
param(
    [string]$OutputPath,
    [string]$MachineAlias
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    [Console]::Error.WriteLine('collect-windows.ps1: -OutputPath is required.')
    exit 2
}
if ([string]::IsNullOrWhiteSpace($MachineAlias)) { $MachineAlias = 'win-01' }
$MachineAlias = ($MachineAlias.Trim() -replace '[^A-Za-z0-9._-]', '-')

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
$CollectorName = 'collect-windows.ps1'
$CollectorVersion = '1.1'
$TimeoutSec = 60
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$Ellipsis = [string][char]0x2026
$MaskedUserContent = '~/<user-content>/' + $Ellipsis
$MaskedOtherProfile = '<other-profile>/<user-content>/' + $Ellipsis

# Child-process environment: stage-1 guards plus offline/no-telemetry hints.
$ChildEnv = [ordered]@{
    'PIP_DISABLE_PIP_VERSION_CHECK'    = '1'
    'PIP_NO_INPUT'                     = '1'
    'NO_UPDATE_NOTIFIER'               = '1'
    'npm_config_update_notifier'       = 'false'
    'COREPACK_ENABLE_NETWORK'          = '0'
    'COREPACK_ENABLE_DOWNLOAD_PROMPT'  = '0'
    'UV_OFFLINE'                       = '1'
    'GOTOOLCHAIN'                      = 'local'
    'RUSTUP_AUTO_INSTALL'              = '0'
    'DOTNET_CLI_TELEMETRY_OPTOUT'      = '1'
    'DOTNET_NOLOGO'                    = '1'
    'DOTNET_SKIP_FIRST_TIME_EXPERIENCE' = '1'
    'NO_COLOR'                         = '1'
    'PYTHONIOENCODING'                 = 'utf-8'
}

# Neutral working directory so project files (package.json, .python-version,
# go.mod, rust-toolchain.toml, ...) in the caller's current folder are not used.
$SafeCwd = $env:SystemRoot
if ([string]::IsNullOrWhiteSpace($SafeCwd) -or -not (Test-Path -LiteralPath $SafeCwd)) {
    $SafeCwd = [IO.Path]::GetTempPath()
}

$script:Items = New-Object System.Collections.Generic.List[object]
$script:Sources = New-Object System.Collections.Generic.List[object]
$script:SubSources = New-Object System.Collections.Generic.List[object]
$script:PythonCandidates = New-Object System.Collections.Generic.List[string]
$script:SignatureCache = @{}

# ---------------------------------------------------------------------------
# Path normalisation and masking
# ---------------------------------------------------------------------------
function Get-NormPath {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return $null }
    $p = [Environment]::ExpandEnvironmentVariables($Path.Trim())
    $p = $p.Trim().Trim('"').Trim()
    $p = $p -replace '/', '\'
    if ($p.StartsWith('\\?\UNC\', [StringComparison]::OrdinalIgnoreCase)) { $p = '\\' + $p.Substring(8) }
    if ($p.StartsWith('\\?\')) { $p = $p.Substring(4) }
    if ($p.StartsWith('\??\')) { $p = $p.Substring(4) }
    if ($p.StartsWith('\SystemRoot\', [StringComparison]::OrdinalIgnoreCase) -and $env:SystemRoot) {
        $p = $env:SystemRoot + $p.Substring(11)
    }
    while ($p.Length -gt 3 -and $p.EndsWith('\')) { $p = $p.Substring(0, $p.Length - 1) }
    if ($p -eq '') { return $null }
    return $p
}

function Test-UnderRoot {
    param([string]$Path, [string]$Root)
    if ([string]::IsNullOrEmpty($Path) -or [string]::IsNullOrEmpty($Root)) { return $false }
    if ($Path.Equals($Root, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    $prefix = $Root
    if (-not $prefix.EndsWith('\')) { $prefix = $prefix + '\' }
    return $Path.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
}

function Get-ShortPath {
    param([string]$Path)
    try {
        if (-not (Test-Path -LiteralPath $Path -PathType Container)) { return $null }
        $fso = New-Object -ComObject Scripting.FileSystemObject
        $s = [string]$fso.GetFolder($Path).ShortPath
        return (Get-NormPath $s)
    } catch { return $null }
}

$script:HomeLong = Get-NormPath $env:USERPROFILE
if (-not $script:HomeLong) {
    try { $script:HomeLong = Get-NormPath ([Environment]::GetFolderPath('UserProfile')) } catch { $script:HomeLong = $null }
}
if (-not $script:HomeLong) {
    # Fail safe: without the profile path no path can be masked, so write nothing.
    [Console]::Error.WriteLine('collect-windows.ps1: cannot determine the user profile path; no snapshot written.')
    exit 3
}
$script:HomeShort = $null
if ($script:HomeLong) {
    $script:HomeShort = Get-ShortPath $script:HomeLong
    if ($script:HomeShort -and $script:HomeShort.Equals($script:HomeLong, [StringComparison]::OrdinalIgnoreCase)) {
        $script:HomeShort = $null
    }
}
$script:ProfilesRoot = $null
if ($script:HomeLong) {
    try { $script:ProfilesRoot = Get-NormPath (Split-Path -Parent $script:HomeLong) } catch { $script:ProfilesRoot = $null }
}
$script:LocalAppData = Get-NormPath $env:LOCALAPPDATA
$script:RoamingAppData = Get-NormPath $env:APPDATA

function Add-Root {
    param($List, [string]$Path)
    $n = Get-NormPath $Path
    if (-not $n) { return }
    foreach ($e in $List) { if ($e.Equals($n, [StringComparison]::OrdinalIgnoreCase)) { return } }
    [void]$List.Add($n)
}

# Protected roots: Known Folders (actual location, redirection included),
# their default locations under the profile, and every OneDrive root.
$script:ProtectedRoots = New-Object System.Collections.Generic.List[string]
foreach ($kf in @('Personal', 'MyDocuments', 'Desktop', 'DesktopDirectory', 'MyPictures', 'MyVideos', 'MyMusic')) {
    try { Add-Root $script:ProtectedRoots ([Environment]::GetFolderPath($kf)) } catch { }
}
try {
    # Downloads has no SpecialFolder value in .NET Framework; read its Known Folder entry.
    $downloadsGuid = '{374DE290-123F-4565-9164-39C4925E467B}'
    foreach ($sub in @('Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders',
                       'Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders')) {
        $k = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey($sub, $false)
        if ($null -ne $k) {
            try { Add-Root $script:ProtectedRoots ([string]$k.GetValue($downloadsGuid)) } finally { $k.Close() }
        }
    }
} catch { }
if ($script:HomeLong) {
    foreach ($d in @('Documents', 'Desktop', 'Downloads', 'Pictures', 'Videos', 'Music', 'OneDrive')) {
        Add-Root $script:ProtectedRoots (Join-Path $script:HomeLong $d)
    }
}
foreach ($od in @($env:OneDrive, $env:OneDriveCommercial, $env:OneDriveConsumer)) {
    Add-Root $script:ProtectedRoots $od
}

# Allowlisted install locations under the profile.
$script:AllowedRoots = New-Object System.Collections.Generic.List[string]
Add-Root $script:AllowedRoots $script:LocalAppData
Add-Root $script:AllowedRoots $script:RoamingAppData
if ($script:HomeLong) {
    foreach ($d in @('.cargo', '.rustup', '.bun', '.dotnet', '.local', 'go\bin', '.pyenv', 'scoop', '.vscode', '.cursor')) {
        Add-Root $script:AllowedRoots (Join-Path $script:HomeLong $d)
    }
}

function ConvertTo-LongHome {
    param([string]$Norm)
    if ($script:HomeShort -and (Test-UnderRoot $Norm $script:HomeShort)) {
        return $script:HomeLong + $Norm.Substring($script:HomeShort.Length)
    }
    return $Norm
}

# Returns @{ Class = 'protected'|'other-profile'|'home-allowed'|'home'|'system'; Norm = <long path> }
function Get-PathClass {
    param([string]$Path)
    $n = Get-NormPath $Path
    if (-not $n) { return $null }
    $n = ConvertTo-LongHome $n
    foreach ($r in $script:ProtectedRoots) {
        if (Test-UnderRoot $n $r) { return @{ Class = 'protected'; Norm = $n } }
    }
    if ($script:HomeLong -and (Test-UnderRoot $n $script:HomeLong)) {
        if ($n.Equals($script:HomeLong, [StringComparison]::OrdinalIgnoreCase)) { return @{ Class = 'home'; Norm = $n } }
        foreach ($r in $script:AllowedRoots) {
            if (Test-UnderRoot $n $r) { return @{ Class = 'home-allowed'; Norm = $n } }
        }
        return @{ Class = 'protected'; Norm = $n }
    }
    foreach ($r in @($script:LocalAppData, $script:RoamingAppData)) {
        if ($r -and (Test-UnderRoot $n $r)) { return @{ Class = 'home-allowed'; Norm = $n } }
    }
    if ($script:ProfilesRoot -and (Test-UnderRoot $n $script:ProfilesRoot) -and
        -not $n.Equals($script:ProfilesRoot, [StringComparison]::OrdinalIgnoreCase)) {
        $rest = $n.Substring($script:ProfilesRoot.Length).TrimStart('\')
        $first = ($rest -split '\\')[0]
        if (@('Public', 'Default', 'Default User', 'All Users') -notcontains $first) {
            return @{ Class = 'other-profile'; Norm = $n }
        }
    }
    return @{ Class = 'system'; Norm = $n }
}

function ConvertTo-SafePath {
    param([string]$Path)
    $c = Get-PathClass $Path
    if ($null -eq $c) { return $null }
    switch ($c.Class) {
        'protected'     { return $MaskedUserContent }
        'other-profile' { return $MaskedOtherProfile }
        'home'          { return '~' }
        'home-allowed' {
            $n = $c.Norm
            if ($script:HomeLong -and (Test-UnderRoot $n $script:HomeLong)) {
                return '~' + ($n.Substring($script:HomeLong.Length) -replace '\\', '/')
            }
            if ($script:LocalAppData -and (Test-UnderRoot $n $script:LocalAppData)) {
                return '~/AppData/Local' + ($n.Substring($script:LocalAppData.Length) -replace '\\', '/')
            }
            if ($script:RoamingAppData -and (Test-UnderRoot $n $script:RoamingAppData)) {
                return '~/AppData/Roaming' + ($n.Substring($script:RoamingAppData.Length) -replace '\\', '/')
            }
            return $MaskedUserContent
        }
        default { return $c.Norm }
    }
}

$script:DriveTypeCache = @{}
function Test-NetworkPath {
    param([string]$Norm)
    if ([string]::IsNullOrEmpty($Norm)) { return $false }
    if ($Norm.StartsWith('\\')) { return $true }
    $m = [regex]::Match($Norm, '^([A-Za-z]):')
    if (-not $m.Success) { return $false }
    $letter = $m.Groups[1].Value.ToUpperInvariant()
    if (-not $script:DriveTypeCache.ContainsKey($letter)) {
        $t = 'Unknown'
        try { $t = [string](New-Object System.IO.DriveInfo($letter)).DriveType } catch { $t = 'Unknown' }
        $script:DriveTypeCache[$letter] = $t
    }
    return ($script:DriveTypeCache[$letter] -eq 'Network')
}

# True only for install locations that may be probed, read or executed:
# outside user content folders and not on a network path (stage 1 is offline).
function Test-PathCheckable {
    param([string]$Path)
    $c = Get-PathClass $Path
    if ($null -eq $c) { return $false }
    if ($c.Class -ne 'system' -and $c.Class -ne 'home-allowed') { return $false }
    return (-not (Test-NetworkPath $c.Norm))
}

# Identity scrub: account full name, user name, profile folder name, host
# names (NetBIOS and DNS) and account SIDs. Fixed markers such as
# "~/<user-content>/...", "<other-profile>", "<developer>" are never altered.
# Generic account names (user, admin, ...) identify nobody and would corrupt
# product names, so they are not scrubbed.
$GenericAccountNames = @('user', 'users', 'admin', 'administrator', 'owner', 'guest', 'default',
    'public', 'test', 'pc', 'windows', 'home', 'desktop', 'laptop', 'local')
$MarkerPattern = '(<[a-z][a-z-]*>)'

function Get-LocalFullNames {
    # Local sources only (SAM via Get-LocalUser, LogonUI registry); no directory lookups.
    $names = New-Object System.Collections.Generic.List[string]
    try {
        if (Get-Command -Name Get-LocalUser -ErrorAction SilentlyContinue) {
            $u = Get-LocalUser -Name $env:USERNAME -ErrorAction Stop
            if ($u -and $u.FullName) { [void]$names.Add([string]$u.FullName) }
        }
    } catch { }
    try {
        $k = [Microsoft.Win32.Registry]::LocalMachine.OpenSubKey('SOFTWARE\Microsoft\Windows\CurrentVersion\Authentication\LogonUI', $false)
        if ($null -ne $k) {
            try {
                $sam = [string]$k.GetValue('LastLoggedOnSAMUser')
                $disp = [string]$k.GetValue('LastLoggedOnDisplayName')
                if ($disp -and $env:USERNAME -and $sam.EndsWith('\' + $env:USERNAME, [StringComparison]::OrdinalIgnoreCase)) {
                    [void]$names.Add($disp)
                }
            } finally { $k.Close() }
        }
    } catch { }
    return $names.ToArray()
}

function Get-LocalHostNames {
    # Local only: environment, Dns.GetHostName (no lookup) and Tcpip registry values.
    $names = New-Object System.Collections.Generic.List[string]
    if ($env:COMPUTERNAME) { [void]$names.Add($env:COMPUTERNAME) }
    try { [void]$names.Add([System.Net.Dns]::GetHostName()) } catch { }
    try {
        $k = [Microsoft.Win32.Registry]::LocalMachine.OpenSubKey('SYSTEM\CurrentControlSet\Services\Tcpip\Parameters', $false)
        if ($null -ne $k) {
            try {
                $h = [string]$k.GetValue('Hostname')
                $nh = [string]$k.GetValue('NV Hostname')
                $d = [string]$k.GetValue('Domain')
                foreach ($x in @($h, $nh)) {
                    if ($x) {
                        [void]$names.Add($x)
                        if ($d) { [void]$names.Add($x + '.' + $d) }
                    }
                }
            } finally { $k.Close() }
        }
    } catch { }
    return $names.ToArray()
}

$script:IdentityRules = New-Object System.Collections.Generic.List[object]
function Add-IdentityRule {
    param($Values, [string]$Replace)
    $seen = New-Object System.Collections.Generic.List[string]
    foreach ($v in @($Values)) {
        if ($null -eq $v) { continue }
        $t = ([string]$v).Trim()
        if ($t.Length -lt 2) { continue }
        if ($GenericAccountNames -contains $t.ToLowerInvariant()) { continue }
        if ($seen.Contains($t.ToLowerInvariant())) { continue }
        [void]$seen.Add($t.ToLowerInvariant())
    }
    foreach ($t in ($seen | Sort-Object -Property Length -Descending)) {
        [void]$script:IdentityRules.Add(@{ Pattern = '(?i)(?<![A-Za-z0-9])' + [regex]::Escape($t) + '(?![A-Za-z0-9])'; Replace = $Replace })
    }
}
Add-IdentityRule (Get-LocalFullNames) '<user>'
Add-IdentityRule @($env:USERNAME, (Split-Path -Leaf $script:HomeLong)) '<user>'
Add-IdentityRule (Get-LocalHostNames) '<host>'
[void]$script:IdentityRules.Add(@{ Pattern = '(?i)S-1-(?:5-21|12-1)(?:-\d+){3,4}'; Replace = '<sid>' })

function Remove-Identity {
    param($Value)
    if ($null -eq $Value) { return $null }
    $s = ([string]$Value).Trim()
    if ($s -eq '') { return $null }
    foreach ($r in $script:IdentityRules) {
        $parts = [regex]::Split($s, $MarkerPattern)
        for ($i = 0; $i -lt $parts.Length; $i++) {
            if ($parts[$i] -match ('^' + $MarkerPattern + '$')) { continue }
            $parts[$i] = [regex]::Replace($parts[$i], $r.Pattern, $r.Replace)
        }
        $s = $parts -join ''
    }
    return [string]$s
}

# ---------------------------------------------------------------------------
# Output model
# ---------------------------------------------------------------------------
function Add-Item {
    param(
        [string]$Category,
        [string]$Source,
        $Ecosystem = $null,
        $Name,
        $Id = $null,
        $Version = $null,
        $Publisher = $null,
        $InstallPath = $null,
        [string]$SigStatus = 'not-checked',
        $Signer = $null
    )
    $n = Remove-Identity $Name
    if ($null -eq $n) { return }
    $v = Remove-Identity $Version
    $eco = $null
    if ($Ecosystem) { $eco = [string]$Ecosystem }
    $sgn = Remove-Identity $Signer
    if ($sgn) { $sgn = $sgn.Replace('<user>', '<developer>') }
    $sig = [ordered]@{ status = $SigStatus; signer = $sgn }
    $o = [ordered]@{
        category     = $Category
        source       = $Source
        ecosystem    = $eco
        name         = $n
        id           = (Remove-Identity $Id)
        version      = $v
        latest_known = $null
        publisher    = (Remove-Identity $Publisher)
        install_path = (Remove-Identity $InstallPath)
        signature    = $sig
    }
    [void]$script:Items.Add($o)
}

function New-Result {
    param([string]$Status, [string]$Note)
    return New-Object PSObject -Property @{ Status = $Status; Note = $Note }
}

# Sources sharing a Group are merged into one "sources" entry at the end
# (ids follow the item "source" values, as in collect-macos.zsh).
function Invoke-Source {
    param([string]$Id, [scriptblock]$Body, [string]$Group)
    $before = $script:Items.Count
    $status = 'ok'
    $note = ''
    $script:ToolSkipNote = ''
    try {
        $r = & $Body
        if ($r -is [array]) { if ($r.Count -gt 0) { $r = $r[$r.Count - 1] } else { $r = $null } }
        if ($null -ne $r -and $r.PSObject.Properties['Status']) {
            $status = [string]$r.Status
            if ($r.Note) { $note = [string]$r.Note }
        }
    } catch {
        $status = 'error'
        $note = 'exception: ' + $_.Exception.GetType().Name
    }
    if ($script:ToolSkipNote) {
        if ($note) { $note = $note + '; ' + $script:ToolSkipNote } else { $note = $script:ToolSkipNote }
    }
    $count = $script:Items.Count - $before
    $cleanNote = [string](Remove-Identity $note)
    if ($Group) {
        [void]$script:SubSources.Add(@{ Group = $Group; Part = $Id; Status = $status; Count = [int]$count; Note = $cleanNote })
        foreach ($e in $script:Sources) { if ($e.id -eq $Group) { return } }
        $Id = $Group
    }
    $src = [ordered]@{
        id         = $Id
        status     = $status
        item_count = [int]$count
        note       = $cleanNote
    }
    [void]$script:Sources.Add($src)
}

function Merge-SubSources {
    foreach ($src in $script:Sources) {
        $parts = @($script:SubSources | Where-Object { $_.Group -eq $src.id })
        if ($parts.Count -eq 0) { continue }
        $total = 0
        $notes = New-Object System.Collections.Generic.List[string]
        $anyOk = $false
        $anyError = $false
        foreach ($p in $parts) {
            $total += $p.Count
            if ($p.Status -eq 'ok') { $anyOk = $true }
            if ($p.Status -eq 'error') { $anyError = $true }
            if ($p.Status -ne 'ok' -or $p.Note) {
                $t = $p.Part + ': ' + $p.Status
                if ($p.Note) { $t = $t + ' (' + $p.Note + ')' }
                [void]$notes.Add($t)
            }
        }
        $st = 'missing'
        if ($anyOk) { $st = 'ok' } elseif ($anyError) { $st = 'error' }
        $src.status = $st
        $src.item_count = [int]$total
        $src.note = ($notes.ToArray() -join '; ')
    }
}

# ---------------------------------------------------------------------------
# External command execution (stdin closed, timeout, neutral cwd, guard env)
# ---------------------------------------------------------------------------
function Format-Arg {
    param([string]$A)
    if ($A -eq '') { return '""' }
    if ($A -notmatch '[\s"]') { return $A }
    return '"' + ($A -replace '"', '\"') + '"'
}

function Stop-ProcessTree {
    param([System.Diagnostics.Process]$Proc)
    try {
        $tk = Join-Path $env:SystemRoot 'System32\taskkill.exe'
        if (Test-Path -LiteralPath $tk) {
            $k = New-Object System.Diagnostics.ProcessStartInfo
            $k.FileName = $tk
            $k.Arguments = '/PID ' + $Proc.Id + ' /T /F'
            $k.UseShellExecute = $false
            $k.CreateNoWindow = $true
            $k.RedirectStandardOutput = $true
            $k.RedirectStandardError = $true
            $kp = [System.Diagnostics.Process]::Start($k)
            [void]$kp.WaitForExit(10000)
        }
    } catch { }
    try { if (-not $Proc.HasExited) { $Proc.Kill() } } catch { }
}

# Returns PSObject: TimedOut, ExitCode, StdOut, StdErr, Incomplete
function Invoke-External {
    param([string]$Path, [string[]]$ArgList)
    $argLine = ''
    if ($ArgList) { $argLine = (($ArgList | ForEach-Object { Format-Arg $_ }) -join ' ') }
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $ext = [IO.Path]::GetExtension($Path).ToLowerInvariant()
    if ($ext -eq '.cmd' -or $ext -eq '.bat') {
        $cmdExe = $env:ComSpec
        if ([string]::IsNullOrWhiteSpace($cmdExe)) { $cmdExe = Join-Path $env:SystemRoot 'System32\cmd.exe' }
        $psi.FileName = $cmdExe
        $psi.Arguments = '/d /s /c ""' + $Path + '" ' + $argLine + '"'
    } else {
        $psi.FileName = $Path
        $psi.Arguments = $argLine
    }
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = $Utf8NoBom
    $psi.StandardErrorEncoding = $Utf8NoBom
    $psi.WorkingDirectory = $SafeCwd
    foreach ($k in $ChildEnv.Keys) { $psi.EnvironmentVariables[$k] = [string]$ChildEnv[$k] }

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()
    try { $proc.StandardInput.Close() } catch { }
    $outTask = $proc.StandardOutput.ReadToEndAsync()
    $errTask = $proc.StandardError.ReadToEndAsync()
    $exited = $proc.WaitForExit($TimeoutSec * 1000)
    if (-not $exited) {
        Stop-ProcessTree $proc
        return New-Object PSObject -Property @{ TimedOut = $true; ExitCode = -1; StdOut = ''; StdErr = ''; Incomplete = $true }
    }
    $incomplete = $false
    $out = ''
    $err = ''
    if ($outTask.Wait(10000)) { $out = [string]$outTask.Result } else { $incomplete = $true }
    if ($errTask.Wait(5000)) { $err = [string]$errTask.Result }
    return New-Object PSObject -Property @{ TimedOut = $false; ExitCode = $proc.ExitCode; StdOut = $out; StdErr = $err; Incomplete = $incomplete }
}

function Get-ToolCandidates {
    param([string]$Name)
    $list = New-Object System.Collections.Generic.List[string]
    $cmds = @(Get-Command -Name $Name -CommandType Application -All -ErrorAction SilentlyContinue)
    foreach ($c in $cmds) {
        $p = [string]$c.Path
        if ([string]::IsNullOrWhiteSpace($p)) { continue }
        $ext = ''
        try { $ext = [IO.Path]::GetExtension($p).ToLowerInvariant() } catch { continue }
        if (@('.exe', '.cmd', '.bat', '.com') -notcontains $ext) { continue }
        $dup = $false
        foreach ($e in $list) { if ($e.Equals($p, [StringComparison]::OrdinalIgnoreCase)) { $dup = $true } }
        if (-not $dup) { [void]$list.Add($p) }
    }
    return , $list.ToArray()
}

# Walk every PATH match in order and take the first one that may run (like
# find_cmd in collect-macos.zsh). Returns @{ Path; Result }; Result is a non-ok
# source result when no match may run. Skipped matches are noted.
function Get-RunnableTool {
    param([string]$Name, [switch]$Python)
    $found = 0
    $skipped = 0
    $stubs = 0
    foreach ($p in (Get-ToolCandidates $Name)) {
        $found++
        if ($Python -and (Test-PythonStub $p)) { $stubs++; continue }
        if (-not (Test-PathCheckable $p)) { $skipped++; continue }
        if ($skipped -gt 0) {
            $script:ToolSkipNote = $Name + ': ' + $skipped + ' earlier PATH match(es) in user folders or on network paths skipped'
        }
        return @{ Path = $p; Result = $null }
    }
    if ($found -eq 0) { return @{ Path = $null; Result = (New-Result 'missing' 'command not found') } }
    if ($skipped -gt 0) {
        return @{ Path = $null; Result = (New-Result 'error' 'command found only in user folders or on network paths; not executed') }
    }
    return @{ Path = $null; Result = (New-Result 'missing' 'Microsoft Store alias only; not executed') }
}

function Get-Lines {
    param([string]$Text)
    if ([string]::IsNullOrEmpty($Text)) { return @() }
    return @($Text -split "`r?`n" | ForEach-Object { $_.TrimEnd() } | Where-Object { $_ -ne '' })
}

function Get-VersionText {
    param([string]$Text)
    if ([string]::IsNullOrEmpty($Text)) { return $null }
    $m = [regex]::Match($Text, 'version "([^"]+)"')
    if ($m.Success) { return $m.Groups[1].Value }
    $m = [regex]::Match($Text, '(\d+(?:\.\d+)+[0-9A-Za-z.+_-]*)')
    if ($m.Success) { return $m.Groups[1].Value }
    return $null
}

function Get-FailureResult {
    param($Run)
    if ($Run.TimedOut) { return (New-Result 'error' 'timeout') }
    if ($Run.Incomplete) { return (New-Result 'error' 'output incomplete') }
    return (New-Result 'error' ('exit code ' + $Run.ExitCode))
}

function Get-CnFromDn {
    param([string]$Dn)
    if ([string]::IsNullOrWhiteSpace($Dn)) { return $null }
    $m = [regex]::Match($Dn, '(?:^|,\s*)CN=("([^"]*)"|[^,]*)')
    if ($m.Success) {
        if ($m.Groups[2].Success -and $m.Groups[2].Value) { return $m.Groups[2].Value.Trim() }
        return $m.Groups[1].Value.Trim()
    }
    return $Dn.Trim()
}

# Extract the executable path from a command line; arguments are discarded.
function Get-ExecutablePath {
    param([string]$CommandLine)
    if ([string]::IsNullOrWhiteSpace($CommandLine)) { return $null }
    $s = [Environment]::ExpandEnvironmentVariables($CommandLine).Trim()
    $exe = $null
    if ($s.StartsWith('"')) {
        $end = $s.IndexOf('"', 1)
        if ($end -gt 1) { $exe = $s.Substring(1, $end - 1) } else { $exe = $s.Trim('"') }
    } else {
        $m = [regex]::Match($s, '^(.+?\.(?:exe|com|bat|cmd|vbs|vbe|js|jse|wsf|wsh|ps1|msc|cpl|scr|dll|sys|lnk))(?=[\s,]|$)', 'IgnoreCase')
        if ($m.Success) { $exe = $m.Groups[1].Value } else { $exe = ($s -split '\s+')[0] }
    }
    $exe = Get-NormPath $exe
    if ($exe -and $env:SystemRoot -and $exe -match '^(?i)system32\\') { $exe = Join-Path $env:SystemRoot $exe }
    return $exe
}

# Signature for an autostart executable (protected locations are not checked).
function Get-SignatureInfo {
    param([string]$ExePath)
    if (-not $ExePath) { return @{ Status = 'unknown'; Signer = $null } }
    $res = @{ Status = 'unknown'; Signer = $null }
    $key = $null
    try {
        # Protected, other-profile and network paths: never opened.
        if (-not (Test-PathCheckable $ExePath)) { return @{ Status = 'not-checked'; Signer = $null } }
        $norm = (Get-PathClass $ExePath).Norm
        if (-not [IO.Path]::IsPathRooted($norm)) { return @{ Status = 'unknown'; Signer = $null } }
        $key = $norm.ToLowerInvariant()
        if ($script:SignatureCache.ContainsKey($key)) { return $script:SignatureCache[$key] }
        if (Test-Path -LiteralPath $norm -PathType Leaf) {
            $s = Get-AuthenticodeSignature -LiteralPath $norm -ErrorAction Stop
            switch ([string]$s.Status) {
                'Valid'        { $res.Status = 'valid' }
                'NotSigned'    { $res.Status = 'unsigned' }
                'HashMismatch' { $res.Status = 'invalid' }
                'NotTrusted'   { $res.Status = 'invalid' }
                'Incompatible' { $res.Status = 'invalid' }
                # UnknownError and any other status: a signature that does not verify.
                default        { $res.Status = 'invalid' }
            }
            if ($null -ne $s.SignerCertificate) {
                $subj = [string]$s.SignerCertificate.Subject
                if ($subj -and $subj -eq [string]$s.SignerCertificate.Issuer) {
                    # Self-signed certificate: the CN is usually a person's name.
                    $res.Signer = '<developer>'
                } else {
                    $res.Signer = Get-CnFromDn $subj
                }
            }
        }
    } catch { $res = @{ Status = 'unknown'; Signer = $null } }
    if ($key) { $script:SignatureCache[$key] = $res }
    return $res
}

function Add-Autostart {
    param([string]$Source, [string]$Name, $Id, [string]$ExePath)
    $sig = Get-SignatureInfo $ExePath
    Add-Item -Category 'autostart' -Source $Source -Name $Name -Id $Id -Version '' `
        -InstallPath (ConvertTo-SafePath $ExePath) -SigStatus $sig.Status -Signer $sig.Signer
}

function Add-PythonCandidate {
    param([string]$Path)
    $n = Get-NormPath $Path
    if (-not $n) { return }
    foreach ($e in $script:PythonCandidates) { if ($e.Equals($n, [StringComparison]::OrdinalIgnoreCase)) { return } }
    [void]$script:PythonCandidates.Add($n)
}

# Windows python stub guard: an App Execution Alias in
# %LOCALAPPDATA%\Microsoft\WindowsApps without a Python Appx package.
function Test-PythonStub {
    param([string]$Path)
    if (-not $script:LocalAppData) { return $false }
    $wa = Join-Path $script:LocalAppData 'Microsoft\WindowsApps'
    $n = ConvertTo-LongHome (Get-NormPath $Path)
    if (-not (Test-UnderRoot $n $wa)) { return $false }
    try {
        $pk = @(Get-AppxPackage -Name 'PythonSoftwareFoundation.Python.*' -ErrorAction Stop)
        return ($pk.Count -eq 0)
    } catch { return $true }
}

function Test-VenvPython {
    param([string]$Path)
    try {
        $d = Split-Path -Parent $Path
        foreach ($c in @($d, (Split-Path -Parent $d))) {
            if ($c -and (Test-Path -LiteralPath (Join-Path $c 'pyvenv.cfg') -PathType Leaf)) { return $true }
        }
    } catch { }
    return $false
}

# Corepack guard: yarn/pnpm corepack shims run only when cached.
function Test-CorepackShim {
    param([string]$Path)
    try {
        $ext = [IO.Path]::GetExtension($Path).ToLowerInvariant()
        if (@('.cmd', '.bat', '.ps1') -notcontains $ext) { return $false }
        $fi = Get-Item -LiteralPath $Path
        if ($fi.Length -gt 65536) { return $false }
        $t = [IO.File]::ReadAllText($Path)
        return ($t.IndexOf('corepack', [StringComparison]::OrdinalIgnoreCase) -ge 0)
    } catch { return $false }
}

function Test-CorepackCached {
    param([string]$Pm)
    $roots = @()
    if ($env:COREPACK_HOME) { $roots += $env:COREPACK_HOME }
    if ($script:LocalAppData) { $roots += (Join-Path $script:LocalAppData 'node\corepack') }
    foreach ($r in $roots) {
        if (-not (Test-PathCheckable $r)) { continue }
        foreach ($c in @((Join-Path $r $Pm), (Join-Path $r ('v1\' + $Pm)))) {
            try {
                if (Test-Path -LiteralPath $c -PathType Container) {
                    $sub = @(Get-ChildItem -LiteralPath $c -Directory -ErrorAction SilentlyContinue)
                    if ($sub.Count -gt 0) { return $true }
                }
            } catch { }
        }
    }
    return $false
}

function Get-JsonOrNull {
    param([string]$Text)
    if ([string]::IsNullOrWhiteSpace($Text)) { return $null }
    $t = $Text.Trim()
    $starts = @($t.IndexOf('{'), $t.IndexOf('[')) | Where-Object { $_ -ge 0 } | Sort-Object
    foreach ($start in $starts) {
        $obj = $null
        $ok = $false
        try { $obj = ($t.Substring($start) | ConvertFrom-Json); $ok = $true } catch { $ok = $false }
        # Unary comma: keep arrays (including an empty []) intact through return.
        if ($ok) { return , $obj }
    }
    return $null
}

# npm link / local-path packages (like collect-macos.zsh): a package whose
# global folder is a link, or whose "resolved" is file:, is a local project.
# Its name is replaced by <linked-local-package> unless the target is a
# normal install location; an unknown target fails safe to the marker.
function Get-NpmLinkTarget {
    param([string]$Root, [string]$Name, [string]$Resolved)
    $res = @{ Linked = $false; Target = $null }
    if ($Resolved -and ($Resolved.StartsWith('file:') -or $Resolved.StartsWith('link:'))) { $res.Linked = $true }
    try {
        if ($Root -and (Test-PathCheckable $Root)) {
            $dir = Join-Path $Root ($Name -replace '/', '\')
            $it = Get-Item -LiteralPath $dir -Force -ErrorAction Stop
            if (($it.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                $res.Linked = $true
                $tg = @($it.Target) | Where-Object { $_ } | Select-Object -First 1
                if ($tg) {
                    $tg = [string]$tg
                    if (-not [IO.Path]::IsPathRooted($tg)) { $tg = Join-Path (Split-Path -Parent $dir) $tg }
                    $res.Target = $tg
                }
            }
        }
    } catch { }
    return $res
}

# A "normal install location": an allowlisted profile folder (home-allowed) or
# a system install root (Program Files, ProgramData, Windows), never a network
# path. Anything else (e.g. D:\work\proj or a user folder) is a local project.
function Test-NormalInstallLocation {
    param([string]$Path)
    if (-not (Test-PathCheckable $Path)) { return $false }
    $c = Get-PathClass $Path
    if ($c.Class -eq 'home-allowed') { return $true }
    foreach ($r in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:ProgramW6432, $env:ProgramData, $env:SystemRoot)) {
        $n = Get-NormPath $r
        if ($n -and (Test-UnderRoot $c.Norm $n)) { return $true }
    }
    return $false
}

# Linked / path-installed local package: the real name and install path are
# written only when the target is a normal install location; otherwise the
# name is <linked-local-package> and install_path is null.
function Add-LinkedPackage {
    param([string]$Source, [string]$Name, $Version, $Target)
    $nm = '<linked-local-package>'
    $id = $null
    $ip = $null
    try {
        if ($Target -and (Test-NormalInstallLocation $Target)) {
            $nm = $Name
            $id = $Name
            $ip = ConvertTo-SafePath $Target
        }
    } catch { $nm = '<linked-local-package>'; $id = $null; $ip = $null }
    Add-Item -Category 'global-package' -Source $Source -Name $nm -Id $id -Version $Version -InstallPath $ip
}

# ---------------------------------------------------------------------------
# Collection
# ---------------------------------------------------------------------------
$Platform = [ordered]@{ os = 'windows'; version = ''; build = ''; arch = '' }

Invoke-Source 'os' {
    $os = Get-CimInstance -ClassName Win32_OperatingSystem -OperationTimeoutSec $TimeoutSec
    $Platform.version = (([string]$os.Caption).Trim() + ' ' + ([string]$os.Version).Trim()).Trim()
    $build = ([string]$os.BuildNumber).Trim()
    try {
        $k = [Microsoft.Win32.Registry]::LocalMachine.OpenSubKey('SOFTWARE\Microsoft\Windows NT\CurrentVersion', $false)
        if ($null -ne $k) {
            try { $ubr = $k.GetValue('UBR') } finally { $k.Close() }
            if ($null -ne $ubr -and $build) { $build = $build + '.' + [string]$ubr }
        }
    } catch { }
    $Platform.build = $build
    # Processor architecture name; PROCESSOR_ARCHITEW6432 is set when a 32-bit host runs on 64-bit Windows.
    $pa = [string]$env:PROCESSOR_ARCHITEW6432
    if (-not $pa) { $pa = [string]$env:PROCESSOR_ARCHITECTURE }
    switch ($pa.ToUpperInvariant()) {
        'AMD64' { $Platform.arch = 'x86_64' }
        'ARM64' { $Platform.arch = 'arm64' }
        'X86'   { $Platform.arch = 'x86' }
        default { $Platform.arch = ([string]$os.OSArchitecture).Trim() }
    }
}

# --- Installed programs: registry Uninstall keys ---------------------------
function Read-UninstallKey {
    param([Microsoft.Win32.RegistryHive]$Hive, [Microsoft.Win32.RegistryView]$View, [string]$SubPath)
    $base = [Microsoft.Win32.RegistryKey]::OpenBaseKey($Hive, $View)
    try {
        $root = $base.OpenSubKey($SubPath, $false)
        if ($null -eq $root) { return (New-Result 'missing' 'key not present') }
        $failed = 0
        try {
            foreach ($name in $root.GetSubKeyNames()) {
                try {
                    $k = $root.OpenSubKey($name, $false)
                    if ($null -eq $k) { continue }
                    try {
                        $dn = $k.GetValue('DisplayName')
                        if ([string]::IsNullOrWhiteSpace([string]$dn)) { continue }
                        Add-Item -Category 'app' -Source 'registry-uninstall' -Name ([string]$dn) -Id $name `
                            -Version ([string]$k.GetValue('DisplayVersion')) -Publisher ([string]$k.GetValue('Publisher')) `
                            -InstallPath (ConvertTo-SafePath ([string]$k.GetValue('InstallLocation')))
                    } finally { $k.Close() }
                } catch { $failed++ }
            }
        } finally { $root.Close() }
        if ($failed -gt 0) { return (New-Result 'ok' ('' + $failed + ' entries unreadable')) }
    } finally { $base.Close() }
}

$UninstallPath = 'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
Invoke-Source -Group 'registry-uninstall' -Id 'HKLM' -Body {
    Read-UninstallKey ([Microsoft.Win32.RegistryHive]::LocalMachine) ([Microsoft.Win32.RegistryView]::Registry64) $UninstallPath
}
Invoke-Source -Group 'registry-uninstall' -Id 'HKLM-WOW6432Node' -Body {
    Read-UninstallKey ([Microsoft.Win32.RegistryHive]::LocalMachine) ([Microsoft.Win32.RegistryView]::Registry64) 'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'
}
Invoke-Source -Group 'registry-uninstall' -Id 'HKCU' -Body {
    Read-UninstallKey ([Microsoft.Win32.RegistryHive]::CurrentUser) ([Microsoft.Win32.RegistryView]::Default) $UninstallPath
}

# --- Store / Appx (current user; System-signed and framework packages excluded)
Invoke-Source 'appx' {
    if (-not (Get-Command -Name Get-AppxPackage -ErrorAction SilentlyContinue)) { return (New-Result 'missing' 'Get-AppxPackage not available') }
    $pkgs = @(Get-AppxPackage -ErrorAction Stop)
    foreach ($p in $pkgs) {
        $kind = [string]$p.SignatureKind
        if ($kind -eq 'System') { continue }
        if ($p.IsFramework) { continue }
        $pubCn = Get-CnFromDn ([string]$p.Publisher)
        # Developer-signed (sideloaded) packages usually carry a person's name.
        if ($kind -eq 'Developer') { $pubCn = '<developer>' }
        $status = 'valid'
        if ($kind -eq 'None') { $status = 'unsigned' }
        $signer = $kind
        if ($pubCn) { $signer = $pubCn + ' (' + $kind + ')' }
        Add-Item -Category 'app' -Source 'appx' -Name ([string]$p.Name) -Id ([string]$p.PackageFamilyName) `
            -Version ([string]$p.Version) -Publisher $pubCn -InstallPath (ConvertTo-SafePath ([string]$p.InstallLocation)) `
            -SigStatus $status -Signer $signer
    }
}

# --- Package managers (winget is not run in stage 1) -----------------------
Invoke-Source 'scoop' {
    $t = Get-RunnableTool 'scoop'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('export')
    if ($r.TimedOut -or $r.Incomplete) { return (Get-FailureResult $r) }
    $j = Get-JsonOrNull $r.StdOut
    if ($null -ne $j -and $null -ne $j.apps) {
        foreach ($a in @($j.apps)) {
            $nm = [string]$a.Name
            $bucket = [string]$a.Source
            $id = $nm
            if ($bucket -and $bucket -notmatch '[:\\/]') { $id = $bucket + '/' + $nm }
            Add-Item -Category 'package-manager' -Source 'scoop' -Name $nm -Id $id -Version ([string]$a.Version)
        }
    } else {
        foreach ($line in (Get-Lines $r.StdOut)) {
            $m = [regex]::Match($line, '^(\S+)\s+\(?(?:v:)?([^\s\)]+)\)?\s+\[([^\]]+)\]')
            if (-not $m.Success) { continue }
            $nm = $m.Groups[1].Value
            $id = $nm
            $bucket = $m.Groups[3].Value
            if ($bucket -and $bucket -notmatch '[:\\/]') { $id = $bucket + '/' + $nm }
            Add-Item -Category 'package-manager' -Source 'scoop' -Name $nm -Id $id -Version $m.Groups[2].Value
        }
    }
    if ($r.ExitCode -ne 0) { return (New-Result 'error' ('exit code ' + $r.ExitCode)) }
}

Invoke-Source 'choco' {
    $t = Get-RunnableTool 'choco'
    if ($t.Result) { return $t.Result }
    $vr = Invoke-External $t.Path @('--version')
    if ($vr.TimedOut -or $vr.Incomplete -or $vr.ExitCode -ne 0) { return (Get-FailureResult $vr) }
    $vm = [regex]::Match([string]$vr.StdOut, '^\s*v?(\d+)\.(\d+)', 'Multiline')
    if (-not $vm.Success) { return (New-Result 'error' 'version not recognised; list not run') }
    $major = [int]$vm.Groups[1].Value
    # >= 2.0: "choco list" lists local packages only. < 2.0: must add --local-only.
    if ($major -ge 2) { $listArgs = @('list', '--limit-output') } else { $listArgs = @('list', '--local-only', '--limit-output') }
    $r = Invoke-External $t.Path $listArgs
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $parts = $line.Split('|')
        if ($parts.Count -lt 2) { continue }
        Add-Item -Category 'package-manager' -Source 'choco' -Name $parts[0].Trim() -Id $parts[0].Trim() -Version $parts[1].Trim()
    }
}

# --- Language runtimes -----------------------------------------------------
$script:ResolvedRuntimePaths = New-Object System.Collections.Generic.List[string]

function Collect-PathRuntime {
    param([string]$Cmd, [string[]]$VersionArgs, [string]$DisplayName, [switch]$IsPython)
    $t = Get-RunnableTool $Cmd -Python:$IsPython
    if ($t.Result) { return $t.Result }
    $p = $t.Path
    $norm = Get-NormPath $p
    foreach ($e in $script:ResolvedRuntimePaths) {
        if ($e.Equals($norm, [StringComparison]::OrdinalIgnoreCase)) { return (New-Result 'ok' 'same executable as an earlier command') }
    }
    [void]$script:ResolvedRuntimePaths.Add($norm)
    $r = Invoke-External $p $VersionArgs
    if ($r.TimedOut -or $r.Incomplete) { return (Get-FailureResult $r) }
    $ver = Get-VersionText ($r.StdOut + "`n" + $r.StdErr)
    if ($r.ExitCode -ne 0 -and -not $ver) { return (Get-FailureResult $r) }
    Add-Item -Category 'runtime' -Source 'path-command' -Name $DisplayName -Version $ver -InstallPath (ConvertTo-SafePath $p)
    if ($IsPython) { Add-PythonCandidate $p }
}

Invoke-Source -Group 'path-command' -Id 'node' -Body { Collect-PathRuntime 'node' @('--version') 'node' }
Invoke-Source -Group 'path-command' -Id 'python' -Body { Collect-PathRuntime 'python' @('--version') 'python' -IsPython }
Invoke-Source -Group 'path-command' -Id 'python3' -Body { Collect-PathRuntime 'python3' @('--version') 'python3' -IsPython }
Invoke-Source -Group 'path-command' -Id 'ruby' -Body { Collect-PathRuntime 'ruby' @('--version') 'ruby' }
Invoke-Source -Group 'path-command' -Id 'go' -Body { Collect-PathRuntime 'go' @('version') 'go' }
Invoke-Source -Group 'path-command' -Id 'rustc' -Body { Collect-PathRuntime 'rustc' @('--version') 'rustc' }
Invoke-Source -Group 'path-command' -Id 'java' -Body { Collect-PathRuntime 'java' @('-version') 'java' }
Invoke-Source -Group 'path-command' -Id 'php' -Body { Collect-PathRuntime 'php' @('--version') 'php' }

Invoke-Source 'py-launcher' {
    $t = Get-RunnableTool 'py' -Python
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('-0p')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    $skipped = 0
    foreach ($line in (Get-Lines $r.StdOut)) {
        $pm = [regex]::Match($line, '([A-Za-z]:\\.+?\.exe)', 'IgnoreCase')
        if (-not $pm.Success) { continue }
        $tag = ''
        $tm = [regex]::Match($line, '^\s*-(?:V:)?(\S+)')
        if ($tm.Success) { $tag = $tm.Groups[1].Value }
        $ver = ''
        $vm = [regex]::Match($tag, '(\d+\.\d+(?:\.\d+)?)')
        if ($vm.Success) { $ver = $vm.Groups[1].Value }
        $exe = $pm.Groups[1].Value
        # Protected-location test first: never probe (pyvenv.cfg) inside user folders.
        if (-not (Test-PathCheckable $exe)) { $skipped++; continue }
        if (Test-VenvPython $exe) { $skipped++; continue }
        Add-Item -Category 'runtime' -Source 'py-launcher' -Name 'python' -Id $tag -Version $ver -InstallPath (ConvertTo-SafePath $exe)
        Add-PythonCandidate $exe
    }
    if ($skipped -gt 0) { return (New-Result 'ok' ('' + $skipped + ' interpreters in virtual environments, user folders or network paths skipped')) }
}

$script:DotnetTool = $null
Invoke-Source -Group 'dotnet-cli' -Id 'sdks' -Body {
    $t = Get-RunnableTool 'dotnet'
    if ($t.Result) { return $t.Result }
    $script:DotnetTool = $t.Path
    $r = Invoke-External $t.Path @('--list-sdks')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^(\S+)\s+\[(.+)\]$')
        if (-not $m.Success) { continue }
        Add-Item -Category 'runtime' -Source 'dotnet-cli' -Name '.NET SDK' -Version $m.Groups[1].Value -InstallPath (ConvertTo-SafePath $m.Groups[2].Value)
    }
}
Invoke-Source -Group 'dotnet-cli' -Id 'runtimes' -Body {
    if (-not $script:DotnetTool) {
        $t = Get-RunnableTool 'dotnet'
        if ($t.Result) { return $t.Result }
        $script:DotnetTool = $t.Path
    }
    $r = Invoke-External $script:DotnetTool @('--list-runtimes')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^(\S+)\s+(\S+)\s+\[(.+)\]$')
        if (-not $m.Success) { continue }
        Add-Item -Category 'runtime' -Source 'dotnet-cli' -Name $m.Groups[1].Value -Version $m.Groups[2].Value -InstallPath (ConvertTo-SafePath $m.Groups[3].Value)
    }
}

$script:UvTool = $null
Invoke-Source 'uv-python' {
    $t = Get-RunnableTool 'uv'
    if ($t.Result) { return $t.Result }
    $script:UvTool = $t.Path
    $r = Invoke-External $t.Path @('python', 'list', '--only-installed')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    $skipped = 0
    $aliases = 0
    $seenKeys = @{}
    $wa = $null
    if ($script:LocalAppData) { $wa = Join-Path $script:LocalAppData 'Microsoft\WindowsApps' }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^(\S+)\s+(.+)$')
        if (-not $m.Success) { continue }
        $key = $m.Groups[1].Value
        $path = $m.Groups[2].Value
        $arrow = $path.IndexOf(' -> ')
        if ($arrow -ge 0) { $path = $path.Substring(0, $arrow) }
        # Microsoft Store App Execution Aliases are not interpreters of their own.
        if ($wa -and (Test-UnderRoot (ConvertTo-LongHome (Get-NormPath $path)) $wa)) { $aliases++; continue }
        if (-not (Test-PathCheckable $path)) { $skipped++; continue }
        if (Test-VenvPython $path) { $skipped++; continue }
        $impl = ($key -split '-')[0]
        $ver = ''
        $vm = [regex]::Match($key, '-(\d+\.\d+(?:\.\d+)?[0-9A-Za-z+]*)')
        if ($vm.Success) { $ver = $vm.Groups[1].Value }
        if ($path -match '(?i)\.exe$') { Add-PythonCandidate $path }
        # One item per uv key: uv lists every executable name of the same interpreter.
        if ($seenKeys.ContainsKey($key)) { continue }
        $seenKeys[$key] = $true
        Add-Item -Category 'runtime' -Source 'uv-python' -Name $impl -Id $key -Version $ver -InstallPath (ConvertTo-SafePath $path)
    }
    $notes = @()
    if ($aliases -gt 0) { $notes += ('' + $aliases + ' Microsoft Store aliases skipped') }
    if ($skipped -gt 0) { $notes += ('' + $skipped + ' interpreters in virtual environments, user folders or network paths skipped') }
    if ($notes.Count -gt 0) { return (New-Result 'ok' ($notes -join '; ')) }
}

# --- Global packages -------------------------------------------------------
Invoke-Source 'npm' {
    $t = Get-RunnableTool 'npm'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('ls', '-g', '--json', '--depth=0')
    if ($r.TimedOut -or $r.Incomplete) { return (Get-FailureResult $r) }
    $j = Get-JsonOrNull $r.StdOut
    if ($null -eq $j) { return (New-Result 'error' ('unparsable output; exit code ' + $r.ExitCode)) }
    $npmRoot = $null
    if ($null -ne $j.dependencies) {
        $rr = Invoke-External $t.Path @('root', '-g')
        if (-not $rr.TimedOut -and $rr.ExitCode -eq 0) {
            $first = @(Get-Lines $rr.StdOut)
            if ($first.Count -gt 0) { $npmRoot = Get-NormPath $first[0] }
        }
        foreach ($pr in $j.dependencies.PSObject.Properties) {
            $resolved = [string]$pr.Value.resolved
            $link = Get-NpmLinkTarget $npmRoot $pr.Name $resolved
            if ($link.Linked) {
                Add-LinkedPackage 'npm' $pr.Name ([string]$pr.Value.version) $link.Target
            } else {
                Add-Item -Category 'global-package' -Source 'npm' -Ecosystem 'npm' -Name $pr.Name -Id $pr.Name -Version ([string]$pr.Value.version)
            }
        }
    }
    if ($r.ExitCode -ne 0) { return (New-Result 'ok' ('exit code ' + $r.ExitCode + '; output parsed')) }
}

function Get-CorepackAwareTool {
    param([string]$Name)
    $t = Get-RunnableTool $Name
    if ($t.Result) { return $t }
    if ((Test-CorepackShim $t.Path) -and -not (Test-CorepackCached $Name)) {
        return @{ Path = $null; Result = (New-Result 'error' 'not-cached') }
    }
    return $t
}

Invoke-Source 'pnpm' {
    $t = Get-CorepackAwareTool 'pnpm'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('ls', '-g', '--json')
    if ($r.TimedOut -or $r.Incomplete) { return (Get-FailureResult $r) }
    $j = Get-JsonOrNull $r.StdOut
    if ($null -eq $j) { return (New-Result 'error' ('unparsable output; exit code ' + $r.ExitCode)) }
    foreach ($entry in @($j)) {
        if ($null -eq $entry.dependencies) { continue }
        foreach ($pr in $entry.dependencies.PSObject.Properties) {
            $ver = [string]$pr.Value.version
            if ($ver.StartsWith('link:') -or $ver.StartsWith('file:')) {
                # Linked local project; the "version" holds a path, so it is not written.
                Add-LinkedPackage 'pnpm' $pr.Name $null ([string]$pr.Value.path)
            } else {
                Add-Item -Category 'global-package' -Source 'pnpm' -Ecosystem 'npm' -Name $pr.Name -Id $pr.Name -Version $ver
            }
        }
    }
    if ($r.ExitCode -ne 0) { return (New-Result 'ok' ('exit code ' + $r.ExitCode + '; output parsed')) }
}

Invoke-Source 'yarn' {
    $t = Get-CorepackAwareTool 'yarn'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('global', 'list')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^info "(.+)@([^@"]+)" has binaries')
        if (-not $m.Success) { continue }
        Add-Item -Category 'global-package' -Source 'yarn' -Ecosystem 'npm' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
    }
}

Invoke-Source 'bun' {
    $t = Get-RunnableTool 'bun'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('pm', 'ls', '-g')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $s = $line -replace '^[^A-Za-z0-9@]+', ''
        $m = [regex]::Match($s, '^(@?[^@\s\\/:]+(?:/[^@\s\\/:]+)?)@(\S+)$')
        if (-not $m.Success) { continue }
        Add-Item -Category 'global-package' -Source 'bun' -Ecosystem 'npm' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
    }
}

Invoke-Source 'uv-tool' {
    $p = $script:UvTool
    if (-not $p) {
        $t = Get-RunnableTool 'uv'
        if ($t.Result) { return $t.Result }
        $p = $t.Path
    }
    $r = Invoke-External $p @('tool', 'list')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^([A-Za-z0-9][A-Za-z0-9._-]*) v(\S+)')
        if (-not $m.Success) { continue }
        Add-Item -Category 'global-package' -Source 'uv-tool' -Ecosystem 'PyPI' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
    }
}

Invoke-Source 'pipx' {
    $t = Get-RunnableTool 'pipx'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('list', '--json')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    $j = Get-JsonOrNull $r.StdOut
    if ($null -eq $j) { return (New-Result 'error' 'unparsable output') }
    if ($null -ne $j.venvs) {
        foreach ($pr in $j.venvs.PSObject.Properties) {
            $mp = $null
            try { $mp = $pr.Value.metadata.main_package } catch { $mp = $null }
            $nm = $pr.Name
            $ver = ''
            if ($null -ne $mp) {
                if ($mp.package) { $nm = [string]$mp.package }
                $ver = [string]$mp.package_version
            }
            Add-Item -Category 'global-package' -Source 'pipx' -Ecosystem 'PyPI' -Name $nm -Id $nm -Version $ver
        }
    }
}

# pip: only interpreters found on PATH, by the py launcher, or by uv; no
# virtual environments, no interpreters in user content folders.
Invoke-Source 'pip' {
    if ($script:PythonCandidates.Count -eq 0) { return (New-Result 'missing' 'no python interpreter found') }
    $ran = 0
    $failed = 0
    $skipped = 0
    foreach ($py in $script:PythonCandidates) {
        if ((Test-PythonStub $py) -or -not (Test-PathCheckable $py) -or (Test-VenvPython $py)) { $skipped++; continue }
        $ran++
        $r = $null
        try {
            $r = Invoke-External $py @('-m', 'pip', 'list', '--format=json', '--disable-pip-version-check', '--no-input', '--no-color')
        } catch { $failed++; continue }
        if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { $failed++; continue }
        $j = Get-JsonOrNull $r.StdOut
        if ($null -eq $j) { $failed++; continue }
        $where = ConvertTo-SafePath $py
        foreach ($pkg in @($j)) {
            if (-not $pkg.name) { continue }
            Add-Item -Category 'global-package' -Source 'pip' -Ecosystem 'PyPI' -Name ([string]$pkg.name) -Id ([string]$pkg.name) `
                -Version ([string]$pkg.version) -InstallPath $where
        }
    }
    $note = 'interpreters: ' + $ran + ' run, ' + $failed + ' failed, ' + $skipped + ' skipped'
    if ($ran -eq 0) { return (New-Result 'missing' $note) }
    if ($failed -eq $ran) { return (New-Result 'error' $note) }
    return (New-Result 'ok' $note)
}

Invoke-Source 'gem' {
    $t = Get-RunnableTool 'gem'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('list', '--local')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line, '^(\S+) \((.+)\)$')
        if (-not $m.Success) { continue }
        foreach ($v in ($m.Groups[2].Value -split ',\s*')) {
            $vv = ($v -replace '^default:\s*', '').Trim()
            $vv = ($vv -split '\s+')[0]
            if (-not $vv) { continue }
            Add-Item -Category 'global-package' -Source 'gem' -Ecosystem 'RubyGems' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $vv
        }
    }
}

Invoke-Source 'cargo' {
    $t = Get-RunnableTool 'cargo'
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('install', '--list')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        # "name v1.2.3:" (crates.io) or "name v1.2.3 (source):" (git URL or local path).
        $m = [regex]::Match($line, '^(\S+) v([^\s:]+)(?:\s+\((.*)\))?:$')
        if (-not $m.Success) { continue }
        $src = $m.Groups[3].Value
        if (-not $m.Groups[3].Success -or -not $src) {
            Add-Item -Category 'global-package' -Source 'cargo' -Ecosystem 'crates.io' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
        } elseif ($src -match '^(?:[A-Za-z]:[\\/]|\\\\|/)') {
            # cargo install --path: a local project.
            Add-LinkedPackage 'cargo' $m.Groups[1].Value $m.Groups[2].Value $src
        } else {
            # git source: not a crates.io release; the URL is not written.
            Add-Item -Category 'global-package' -Source 'cargo' -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
        }
    }
}

# --- Editor extensions -----------------------------------------------------
function Collect-EditorExtensions {
    param([string]$Cmd, [string]$Source)
    $t = Get-RunnableTool $Cmd
    if ($t.Result) { return $t.Result }
    $r = Invoke-External $t.Path @('--list-extensions', '--show-versions')
    if ($r.TimedOut -or $r.Incomplete -or $r.ExitCode -ne 0) { return (Get-FailureResult $r) }
    foreach ($line in (Get-Lines $r.StdOut)) {
        $m = [regex]::Match($line.Trim(), '^([A-Za-z0-9][A-Za-z0-9_.-]*\.[A-Za-z0-9][A-Za-z0-9_.-]*)@(\S+)$')
        if (-not $m.Success) { continue }
        Add-Item -Category 'editor-extension' -Source $Source -Name $m.Groups[1].Value -Id $m.Groups[1].Value -Version $m.Groups[2].Value
    }
}
Invoke-Source 'vscode'   { Collect-EditorExtensions 'code' 'vscode' }
Invoke-Source 'cursor'   { Collect-EditorExtensions 'cursor' 'cursor' }
Invoke-Source 'windsurf' { Collect-EditorExtensions 'windsurf' 'windsurf' }

# --- Autostart: name and executable path only (arguments dropped) ----------
Invoke-Source 'run-key' {
    $specs = @(
        @{ Hive = [Microsoft.Win32.RegistryHive]::LocalMachine; View = [Microsoft.Win32.RegistryView]::Registry64; Path = 'SOFTWARE\Microsoft\Windows\CurrentVersion\Run' },
        @{ Hive = [Microsoft.Win32.RegistryHive]::LocalMachine; View = [Microsoft.Win32.RegistryView]::Registry64; Path = 'SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce' },
        @{ Hive = [Microsoft.Win32.RegistryHive]::LocalMachine; View = [Microsoft.Win32.RegistryView]::Registry64; Path = 'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run' },
        @{ Hive = [Microsoft.Win32.RegistryHive]::LocalMachine; View = [Microsoft.Win32.RegistryView]::Registry64; Path = 'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\RunOnce' },
        @{ Hive = [Microsoft.Win32.RegistryHive]::CurrentUser;  View = [Microsoft.Win32.RegistryView]::Default;  Path = 'SOFTWARE\Microsoft\Windows\CurrentVersion\Run' },
        @{ Hive = [Microsoft.Win32.RegistryHive]::CurrentUser;  View = [Microsoft.Win32.RegistryView]::Default;  Path = 'SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce' }
    )
    $failed = 0
    $badValues = 0
    foreach ($s in $specs) {
        try {
            $base = [Microsoft.Win32.RegistryKey]::OpenBaseKey($s.Hive, $s.View)
            try {
                $k = $base.OpenSubKey($s.Path, $false)
                if ($null -eq $k) { continue }
                try {
                    $label = 'HKCU'
                    if ($s.Hive -eq [Microsoft.Win32.RegistryHive]::LocalMachine) { $label = 'HKLM' }
                    $keyLeaf = Split-Path -Leaf $s.Path
                    if ($s.Path -like '*WOW6432Node*') { $keyLeaf = 'WOW6432Node\' + $keyLeaf }
                    foreach ($vn in $k.GetValueNames()) {
                        if ([string]::IsNullOrEmpty($vn)) { continue }
                        try {
                            $data = [string]$k.GetValue($vn)
                            Add-Autostart -Source 'run-key' -Name $vn -Id ($label + '\' + $keyLeaf + '\' + $vn) -ExePath (Get-ExecutablePath $data)
                        } catch { $badValues++ }
                    }
                } finally { $k.Close() }
            } finally { $base.Close() }
        } catch { $failed++ }
    }
    if ($failed -gt 0) { return (New-Result 'error' ('' + $failed + ' keys unreadable')) }
    if ($badValues -gt 0) { return (New-Result 'ok' ('' + $badValues + ' values unreadable')) }
}

Invoke-Source 'scheduled-task' {
    if (-not (Get-Command -Name Get-ScheduledTask -ErrorAction SilentlyContinue)) { return (New-Result 'missing' 'Get-ScheduledTask not available') }
    $tasks = @(Get-ScheduledTask -ErrorAction Stop)
    $sysRoot = Get-NormPath $env:SystemRoot
    $badTasks = 0
    foreach ($task in $tasks) {
      try {
        $tp = [string]$task.TaskPath
        $full = $tp + [string]$task.TaskName
        $isMs = $tp.StartsWith('\Microsoft\', [StringComparison]::OrdinalIgnoreCase)
        $seen = @{}
        $added = $false
        foreach ($a in @($task.Actions)) {
            if ($null -eq $a) { continue }
            $execProp = $a.PSObject.Properties['Execute']
            if ($null -eq $execProp -or [string]::IsNullOrWhiteSpace([string]$execProp.Value)) { continue }
            $exe = Get-ExecutablePath ([string]$execProp.Value)
            if (-not $exe) { continue }
            if ($isMs) {
                $cls = Get-PathClass $exe
                if ($null -eq $cls) { continue }
                if ($sysRoot -and (Test-UnderRoot $cls.Norm $sysRoot)) { continue }
                if (-not [IO.Path]::IsPathRooted($cls.Norm)) { continue }
            }
            $k = $exe.ToLowerInvariant()
            if ($seen.ContainsKey($k)) { continue }
            $seen[$k] = $true
            Add-Autostart -Source 'scheduled-task' -Name $full -Id $full -ExePath $exe
            $added = $true
        }
        if (-not $added -and -not $isMs) {
            # Non-Microsoft task without an executable action (e.g. COM handler).
            Add-Item -Category 'autostart' -Source 'scheduled-task' -Name $full -Id $full -Version '' -SigStatus 'unknown'
        }
      } catch { $badTasks++ }
    }
    if ($badTasks -gt 0) { return (New-Result 'ok' ('' + $badTasks + ' tasks unreadable')) }
}

Invoke-Source 'service' {
    $svcs = @(Get-CimInstance -ClassName Win32_Service -Filter "StartMode='Auto'" -OperationTimeoutSec $TimeoutSec)
    $badSvcs = 0
    foreach ($s in $svcs) {
        try {
            $nm = [string]$s.DisplayName
            if ([string]::IsNullOrWhiteSpace($nm)) { $nm = [string]$s.Name }
            Add-Autostart -Source 'service' -Name $nm -Id ([string]$s.Name) -ExePath (Get-ExecutablePath ([string]$s.PathName))
        } catch { $badSvcs++ }
    }
    if ($badSvcs -gt 0) { return (New-Result 'ok' ('' + $badSvcs + ' services unreadable')) }
}

# ---------------------------------------------------------------------------
# Write snapshot
# ---------------------------------------------------------------------------
Merge-SubSources
$collectedAt = [DateTime]::Now.ToString("yyyy'-'MM'-'dd'T'HH':'mm':'sszzz", [Globalization.CultureInfo]::InvariantCulture)

$snapshot = [ordered]@{
    schema_version = '1'
    collector      = [ordered]@{ name = $CollectorName; version = $CollectorVersion }
    collected_at   = $collectedAt
    machine_alias  = $MachineAlias
    platform       = $Platform
    sources        = $script:Sources.ToArray()
    items          = $script:Items.ToArray()
}

try {
    $json = ConvertTo-Json -InputObject $snapshot -Depth 10
    # Windows PowerShell 5.1 escapes < > & ' as \u003c etc.; restore them (valid JSON either way).
    $json = [regex]::Replace($json, '(?<!\\)((?:\\\\)*)\\u00(3[cCeE]|26|27)', {
            param($m)
            $m.Groups[1].Value + [string][char][Convert]::ToInt32($m.Groups[2].Value, 16)
        })
    $full = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
    $dir = [IO.Path]::GetDirectoryName($full)
    if ($dir -and -not [IO.Directory]::Exists($dir)) { [void][IO.Directory]::CreateDirectory($dir) }
    [IO.File]::WriteAllText($full, $json, $Utf8NoBom)
} catch {
    [Console]::Error.WriteLine('collect-windows.ps1: failed to write snapshot (' + $_.Exception.GetType().Name + ').')
    exit 1
}

$okCount = @($script:Sources | Where-Object { $_.status -eq 'ok' }).Count
Write-Host ('Snapshot written: ' + $script:Items.Count + ' items; sources ok ' + $okCount + ' of ' + $script:Sources.Count + '.')
exit 0
