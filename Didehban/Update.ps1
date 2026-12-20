[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Destination,[string]$PrivateArchive)
$ErrorActionPreference='Stop'
# Install into a versioned directory, never modify the prior live installation.
& (Join-Path $PSScriptRoot 'Install.ps1') -Destination $Destination
if($PrivateArchive){
    $python=Join-Path $Destination 'Runtime/python.exe'
    & $python -B -X utf8 (Join-Path $PSScriptRoot 'Migrate.py') --archive $PrivateArchive --destination $Destination
    if($LASTEXITCODE -ne 0){throw 'Private snapshot migration failed; the prior installation is intact.'}
}
Write-Output 'New version validated. Existing scheduled tasks and prior installation are preserved. Activate only after a coordinated maintenance window.'

