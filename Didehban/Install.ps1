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
if($Action -eq 'Install'){
    if(![Environment]::Is64BitOperatingSystem -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64'){
        throw 'This offline package requires 64-bit x86 Windows.'
    }
    $drive=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($targetRoot))
    if(!$drive.IsReady -or $drive.AvailableFreeSpace -lt 256MB){throw 'At least 256 MB free is required for core installation.'}
}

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
function Get-InstalledPython([string]$Root){
    $runtime=Join-Path $Root 'Runtime/python.exe'
    if(Test-Path -LiteralPath $runtime -PathType Leaf){return $runtime}
    throw 'Verified offline runtime is missing.'
}
function Test-Python([string]$Root){
    $python=Get-InstalledPython $Root
    & $python -I -B -c "import sys; assert sys.version_info[:2] == (3,13); import sqlite3,requests,lxml.etree; print('Offline Python, SQLite, requests and lxml OK')" | Write-Host
    if($LASTEXITCODE -ne 0){throw 'Bundled runtime health check failed.'}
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
    $python=Get-InstalledPython $targetRoot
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
$python=Test-Python $targetRoot
$previousData=$env:PERSIAN_DESK_TEST_DATA
$testData=Join-Path $targetRoot ('Install-Test-'+[guid]::NewGuid().ToString('N'))
try{
    $env:PERSIAN_DESK_TEST_DATA=$testData
    & $python -B -X utf8 (Join-Path $targetRoot 'Health.py')
    if($LASTEXITCODE -ne 0){throw 'Isolated install health check failed'}
}finally{$env:PERSIAN_DESK_TEST_DATA=$previousData}
if($Enable){
    $previousPath=$env:Path
    $existing=@{}
    foreach($name in $taskFiles.Keys){$existing[$name]=[bool](Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)}
    try {
        $env:Path=(Join-Path $targetRoot 'Runtime')+';'+$previousPath
        foreach($name in @('Didban-Panel','Didban-Daily-SEO','Didban-Agents','Didban-Catalog','Didban-Manager')){
            & (Join-Path (Join-Path $targetRoot 'Desk') $taskFiles[$name])
        }
    } catch {
        # Only disable newly registered tasks owned by this exact installation.
        foreach($name in $taskFiles.Keys){
            if($existing[$name]){continue}
            $task=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
            $script=Join-Path (Join-Path $targetRoot 'Desk') $entryScripts[$name]
            if($task -and $task.Actions[0].Arguments.Contains('"'+$script+'"')){
                Disable-ScheduledTask -InputObject $task | Out-Null
            }
        }
        throw
    } finally { $env:Path=$previousPath }
}
Write-Output ('Installed '+$manifest.version+' at '+$targetRoot)
Write-Output 'Panel URL: http://127.0.0.1:17861/ (after enabling/starting this installation)'

