[CmdletBinding()]
param([string]$Workspace = (Join-Path $PSScriptRoot '..\..'))
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $Workspace).Path
$python = Join-Path $root '.venv\Scripts\pythonw.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Python E6 introuvable: $python" }
$taskName = 'AlphaTrade-E6-Forward-20261223'
$argument = '-m scripts.research.us_e6_forward'
$existing = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($existing) {
    if ($existing.State -eq 'Running') { throw 'E6 en cours: attendre la fin avant de modifier sa planification.' }
    if ($existing.Actions.Count -ne 1 -or $existing.Actions[0].Arguments -ne $argument -or
        $existing.Actions[0].WorkingDirectory -ne $root) { throw 'Tache E6 existante non reconnue.' }
}
$action = New-ScheduledTaskAction -Execute $python -Argument $argument -WorkingDirectory $root
$triggers = foreach ($hour in @('06:25','06:55','11:20','14:10','22:50')) {
    $at = [DateTime]::ParseExact("2026-12-23 $hour",'yyyy-MM-dd HH:mm',[Globalization.CultureInfo]::InvariantCulture)
    $trigger = New-ScheduledTaskTrigger -Daily -At $at
    $trigger.EndBoundary = '2027-03-30T00:00:00'
    $trigger
}
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 4)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $triggers -Settings $settings -Principal $principal -Description 'E6 research-only frozen signals and simulated portfolios, 60 NYSE sessions' -Force | Out-Null
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName,State,@{n='WorkingDirectory';e={$_.Actions[0].WorkingDirectory}},@{n='Schedules';e={($_.Triggers.StartBoundary -join ', ')}}
