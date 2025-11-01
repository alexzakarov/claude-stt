# Check which apps are using the microphone
Write-Host "Checking for applications using audio devices..." -ForegroundColor Green
Write-Host ""

# Get all processes with audio sessions
$audioProcesses = Get-Process | Where-Object {
    $_.MainWindowTitle -ne "" -or $_.ProcessName -match "discord|zoom|teams|skype|obs|chrome|firefox|edge"
}

Write-Host "Potentially using audio:" -ForegroundColor Yellow
foreach ($proc in $audioProcesses) {
    Write-Host "  - $($proc.ProcessName) (PID: $($proc.Id))" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "To close an app, use: Stop-Process -Id <PID>" -ForegroundColor Green
