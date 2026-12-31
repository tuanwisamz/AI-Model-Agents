# Starts the bot when you log in to Windows, with no window.
# Undo it with uninstall_startup.ps1
$ErrorActionPreference = "Stop"
$name = "AI Model Agent"
$project = Split-Path $PSScriptRoot -Parent
$python = Join-Path $project ".venv\Scripts\pythonw.exe"  # pythonw = Python without a window

if (-not (Test-Path $python)) { throw "Not found: $python. Do the set up steps in README.md first" }
if (-not (Test-Path (Join-Path $project ".env"))) { throw "The .env file is missing. Do the set up steps in README.md first" }

$user = "$env:USERDOMAIN\$env:USERNAME"
$action = New-ScheduledTaskAction -Execute $python -Argument "main.py" -WorkingDirectory $project
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
$trigger.Delay = "PT1M"  # wait 1 minute, so the internet and Ollama are ready
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
# Also run on battery, with no time limit, and start again after a crash
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew `
    -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

# Stop an older copy, so the new code is used
if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) {
    Stop-ScheduledTask -TaskName $name
    Start-Sleep -Seconds 2
}
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $name
Write-Host "Done. The bot is starting now, and will start each time you log in. See logs\agent.log"
