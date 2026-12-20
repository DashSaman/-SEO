$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$script = (Resolve-Path -LiteralPath (Join-Path $root 'supervisor.py')).Path
$bundled = Join-Path (Split-Path -Parent $root) 'Runtime/pythonw.exe'
$python = if (Test-Path -LiteralPath $bundled -PathType Leaf) { $bundled } else { (Get-Command pythonw.exe -ErrorAction Stop).Source }
$taskName = 'Didban-Manager'
$arg = '-B "' + $script + '" --review'
$action = New-ScheduledTaskAction -Execute $python -Argument $arg -WorkingDirectory $root
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$logon = New-ScheduledTaskTrigger -AtLogOn -User $user
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Hours 2)
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 25) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 5)
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing -and $existing.Actions[0].Arguments -ne $arg) {throw 'Another installed copy already owns this task name'}
if (!$existing) {Register-ScheduledTask -TaskName $taskName -Action $action -Trigger @($logon,$repeat) -Settings $settings -Description 'Didban SEO two-hour operational review and private alerts' | Select-Object TaskName,State}
Start-ScheduledTask -TaskName $taskName

