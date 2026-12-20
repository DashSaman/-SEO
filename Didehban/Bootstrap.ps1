[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Archive,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-fA-F0-9]{64}$')][string]$Sha256,
    [Parameter(Mandatory=$true)][string]$Destination,
    [switch]$Enable
)
$ErrorActionPreference = 'Stop'
$archivePath = (Resolve-Path -LiteralPath $Archive).Path
$stream = [IO.File]::OpenRead($archivePath)
$algorithm = [Security.Cryptography.SHA256]::Create()
try { $actual = [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-','').ToLowerInvariant() }
finally { $stream.Dispose(); $algorithm.Dispose() }
if ($actual -ne $Sha256.ToLowerInvariant()) { throw 'Archive SHA-256 mismatch.' }
$staging = Join-Path ([IO.Path]::GetTempPath()) ('Didban-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $staging | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead($archivePath)
try {
    if ($zip.Entries.Count -gt 30000) { throw 'Too many ZIP members.' }
    $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    [long]$size = 0
    foreach ($entry in $zip.Entries) {
        $name = $entry.FullName
        if (!$name -or $name -match '(^[\\/]|:|\\|(^|/)\.\.?(/|$))') { throw 'Invalid ZIP member.' }
        $target = [IO.Path]::GetFullPath((Join-Path $staging $name))
        if (!$target.StartsWith($staging + '\',[StringComparison]::OrdinalIgnoreCase) -or !$seen.Add($target)) { throw 'Invalid or duplicate ZIP path.' }
        $size += $entry.Length
        if ($entry.Length -gt 256MB -or $size -gt 512MB) { throw 'Archive extraction limit exceeded.' }
    }
    foreach ($entry in $zip.Entries) {
        if (!$entry.Name) { continue }
        $target = Join-Path $staging $entry.FullName
        [IO.Directory]::CreateDirectory((Split-Path -Parent $target)) | Out-Null
        [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$target,$false)
    }
} finally { $zip.Dispose() }
$installer = Join-Path $staging 'Install.ps1'
if (!(Test-Path -LiteralPath $installer -PathType Leaf)) { throw 'Installer is missing.' }
& $installer -Destination $Destination -Enable:$Enable
Write-Output ('Verified archive hash ' + $actual)
Write-Output ('Temporary extracted source (may be removed separately): ' + $staging)

