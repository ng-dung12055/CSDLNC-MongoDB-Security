# Update TOC, lists of tables/figures and export PDF with the real Microsoft Word.
# (On this machine the COM name "Word.Application" opens WPS, so WINWORD.EXE is started directly.)
param([string]$Docx, [string]$Pdf)
$exe = 'C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE'
$d = $null; $mine = $false
try { $d = [Runtime.InteropServices.Marshal]::BindToMoniker($Docx) } catch {}
if (-not $d -or $d.Application.Path -notlike '*Office16*') {
  if (Get-Process WINWORD -ErrorAction SilentlyContinue) { 'Microsoft Word is already open: close it and run again.'; exit 1 }
  Start-Process $exe -ArgumentList '/q', '/n', "`"$Docx`"" -WindowStyle Minimized; $mine = $true
  for ($i = 0; $i -lt 40; $i++) { Start-Sleep 2; try { $d = [Runtime.InteropServices.Marshal]::BindToMoniker($Docx) } catch {}; if ($d -and $d.Application.Path -like '*Office16*') { break } }
} else { $mine = $true }
$w = $d.Application; $w.DisplayAlerts = 0
try {
  [void]$d.Fields.Update(); $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  foreach ($t in $d.TablesOfFigures) { $t.Update() }
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.UpdatePageNumbers() }
  foreach ($t in $d.TablesOfFigures) { $t.UpdatePageNumbers() }
  "$($w.Name) $($w.Version); TOC: $($d.TablesOfContents.Count); TOF: $($d.TablesOfFigures.Count); trang: $($d.ComputeStatistics(2)); hinh: $($d.InlineShapes.Count); bang: $($d.Tables.Count)"
  $d.Save()
  $d.ExportAsFixedFormat($Pdf, 17)
} finally { $d.Close(0); if ($mine -and $w.Documents.Count -eq 0) { try { $w.Quit() } catch {} } }
