# Build the macro-enabled template with Excel.
# Usage: powershell -ExecutionPolicy Bypass -File tools\build_xlsm.ps1 [in.xlsx] [out.xlsm]
# Needs Excel with "Trust access to the VBA project object model" enabled
# (File > Options > Trust Center > Trust Center Settings > Macro Settings).
param(
    [string]$In  = "samples\window_schedule_template.xlsx",
    [string]$Out = "samples\window_schedule_template.xlsm"
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$inPath  = (Resolve-Path (Join-Path $root $In)).Path
$outPath = Join-Path $root $Out
$code = Get-Content -Raw (Join-Path $PSScriptRoot "vba\WindowsSheet.vba")

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
try {
    $wb = $xl.Workbooks.Open($inPath)
    $ws = $wb.Worksheets.Item("Windows")
    $mod = $wb.VBProject.VBComponents.Item($ws.CodeName).CodeModule
    if ($mod.CountOfLines -gt 0) { $mod.DeleteLines(1, $mod.CountOfLines) }
    $mod.AddFromString($code)
    if (Test-Path $outPath) { Remove-Item $outPath }
    $wb.SaveAs($outPath, 52)  # xlOpenXMLWorkbookMacroEnabled
    $wb.Close($false)
    Write-Output "Wrote $outPath"
} finally {
    $xl.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
