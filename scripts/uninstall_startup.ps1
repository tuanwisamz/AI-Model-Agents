# Stops the bot and removes it from Windows startup. Your models and settings are kept.
$ErrorActionPreference = "Stop"
$name = "AI Model Agent"

if (-not (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue)) {
    Write-Host "Nothing to remove"
    exit
}
Stop-ScheduledTask -TaskName $name
Unregister-ScheduledTask -TaskName $name -Confirm:$false
Write-Host "Done. The bot is stopped and will not start at login"
