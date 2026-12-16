$ports = @(8000, 8001, 5173)
foreach ($p in $ports) {
    Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $pid = $_.OwningProcess
        try {
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host ("Puerto " + $p + ": proceso " + $pid + " detenido")
        } catch {
            Write-Host ("Puerto " + $p + ": no se pudo detener el proceso " + $pid)
        }
    }
}
Get-Process -Name "python", "uvicorn", "node" -ErrorAction SilentlyContinue | ForEach-Object {
    try { Stop-Process -Id $_.Id -Force -ErrorAction Stop; Write-Host ("Detenido: " + $_.ProcessName + " (PID " + $_.Id + ")") } catch {}
}
Write-Host "--- Listo ---"
