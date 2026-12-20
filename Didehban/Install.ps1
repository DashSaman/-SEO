[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Destination,
    [ValidateSet('Install','Verify','Backup','Uninstall')][string]$Action='Install',
    [switch]$Enable,
    [string]$BackupPath
)
$ErrorActionPreference='Stop'
$sourceRoot=(Resolve-Path -LiteralPath $PSScriptRoot).Path
$targetRoot=[IO.Path]::GetFullPath($Destination)
if($targetRoot -eq [IO.Path]::GetPathRoot($targetRoot)){throw 'Choose a dedicated installation directory.'}
$taskFiles=@{
    'Didban-Panel'='Enable-Panel.ps1'
    'Didban-Daily-SEO'='Enable-Daily.ps1'
    'Didban-Manager'='Enable-Manager.ps1'
    'Didban-Agents'='Enable-Agents.ps1'
    'Didban-Catalog'='Enable-Catalog.ps1'
}
$entryScripts=@{
    'Didban-Panel'='portal.py'
    'Didban-Daily-SEO'='daily.py'
    'Didban-Manager'='supervisor.py'
    'Didban-Agents'='agent_jobs.py'
    'Didban-Catalog'='catalog.py'
}
function Get-ValidatedFile([string]$Root,[string]$Relative){
    if($Relative -match '(^[\\/]|:|(^|[\\/])\.\.([\\/]|$))'){throw 'Invalid manifest path'}
    $file=[IO.Path]::GetFullPath((Join-Path $Root $Relative))
    if(!$file.StartsWith($Root.TrimEnd('\','/')+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Path outside package'}
    return $file
}
function Get-PackageDigest([string]$File){
    $stream=[IO.File]::OpenRead($File)
    $algorithm=[Security.Cryptography.SHA256]::Create()
    try {return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-','').ToLowerInvariant()}
    finally {$stream.Dispose();$algorithm.Dispose()}
}
function Test-Package([string]$Root){
    $manifestPath=Join-Path $Root 'Package.json'
    $manifest=Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8|ConvertFrom-Json
    if($manifest.schema -ne 1 -or @($manifest.files.PSObject.Properties).Count -lt 1){throw 'Invalid package manifest'}
    foreach($item in $manifest.files.PSObject.Properties){
        $file=Get-ValidatedFile $Root $item.Name
        if(!(Test-Path -LiteralPath $file -PathType Leaf)){throw ('Missing file '+$item.Name)}
        if((Get-Item -LiteralPath $file).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Reparse point denied'}
        if((Get-PackageDigest $file) -ne $item.Value){throw ('Integrity mismatch '+$item.Name)}
    }
    return $manifest
}
function Test-Python{
    $python=(Get-Command python.exe -ErrorAction Stop).Source
    & $python -B -c "import sys; assert sys.version_info[:2] == (3,12); import sqlite3,requests,lxml; print('Python 3.12 dependencies OK')" | Write-Host
    if($LASTEXITCODE -ne 0){throw 'Python 3.12 and pinned dependencies are required. See README-FA.md.'}
    return $python
}
function Test-TaskOwnership([string]$Root){
    foreach($name in $taskFiles.Keys){
        $task=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
        if($task){
            $script=Join-Path (Join-Path $Root 'Desk') $entryScripts[$name]
            if(!($task.Actions[0].Arguments.Contains('"'+$script+'"'))){throw ('Existing task belongs to another installation: '+$name)}
        }
    }
}
if($Action -eq 'Verify'){
    $manifest=Test-Package $targetRoot
    Write-Output ('Verified '+$manifest.version+' '+@($manifest.files.PSObject.Properties).Count+' files')
    return
}
if($Action -eq 'Backup'){
    if(!$BackupPath){throw '-BackupPath is required; choose a fresh private destination.'}
    Test-Package $targetRoot | Out-Null
    $python=(Get-Command python.exe -ErrorAction Stop).Source
    & $python -B -X utf8 (Join-Path $targetRoot 'Desk/execution.py') backup $BackupPath
    if($LASTEXITCODE -ne 0){throw 'Queue backup failed'}
    return
}
if($Action -eq 'Uninstall'){
    Test-Package $targetRoot | Out-Null
    Test-TaskOwnership $targetRoot
    foreach($name in $taskFiles.Keys){
        if(Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue){
            Disable-ScheduledTask -TaskName $name | Out-Null
        }
    }
    Write-Output 'Owned tasks disabled. All installed files and data are preserved.'
    return
}
$manifest=Test-Package $sourceRoot
$python=Test-Python
if(Test-Path -LiteralPath $targetRoot){
    if(@(Get-ChildItem -LiteralPath $targetRoot -Force).Count){throw 'Install into an empty/versioned directory. Existing data remains intact.'}
}else{New-Item -ItemType Directory -Path $targetRoot | Out-Null}
if($Enable){Test-TaskOwnership $targetRoot}
foreach($item in $manifest.files.PSObject.Properties){
    $source=Get-ValidatedFile $sourceRoot $item.Name
    $to=Get-ValidatedFile $targetRoot $item.Name
    $parent=Split-Path -Parent $to
    if(!(Test-Path -LiteralPath $parent)){New-Item -ItemType Directory -Path $parent -Force|Out-Null}
    Copy-Item -LiteralPath $source -Destination $to
}
Copy-Item -LiteralPath (Join-Path $sourceRoot 'Package.json') -Destination (Join-Path $targetRoot 'Package.json')
Test-Package $targetRoot|Out-Null
$previousData=$env:PERSIAN_DESK_TEST_DATA
$testData=Join-Path $targetRoot ('Install-Test-'+[guid]::NewGuid().ToString('N'))
try{
    $env:PERSIAN_DESK_TEST_DATA=$testData
    & $python -B -X utf8 (Join-Path $targetRoot 'Health.py')
    if($LASTEXITCODE -ne 0){throw 'Isolated install health check failed'}
}finally{$env:PERSIAN_DESK_TEST_DATA=$previousData}
if($Enable){
    foreach($name in @('Didban-Panel','Didban-Daily-SEO','Didban-Agents','Didban-Catalog','Didban-Manager')){
        & (Join-Path (Join-Path $targetRoot 'Desk') $taskFiles[$name])
    }
}
Write-Output ('Installed '+$manifest.version+' at '+$targetRoot)

