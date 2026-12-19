# Update TOC, lists of tables/figures and export PDF with the real Microsoft Word, for a document with tracked changes.
# Tracking is switched off while fields are updated (so field results are not recorded as revisions), the view is set to
# Final / no markup (pagination and page numbers follow the accepted text), tracking is switched back on before saving,
# and the PDF is exported without markup.
# On this machine the COM name "Word.Application" and the .docx file moniker open WPS, so WINWORD.EXE is
# started directly and the script binds to the document only after Word's window shows it (Word then owns
# the file moniker in the Running Object Table). The script refuses to run if Word is already open.
param([string]$Docx, [string]$Pdf)
$exe = 'C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE'
if (Get-Process WINWORD -ErrorAction SilentlyContinue) { 'Microsoft Word is already open: close it and run again.'; exit 1 }
$name = [IO.Path]::GetFileNameWithoutExtension($Docx)
$p = Start-Process $exe -ArgumentList '/q', '/n', "`"$Docx`"" -WindowStyle Minimized -PassThru
$d = $null
for ($i = 0; $i -lt 60; $i++) {
  Start-Sleep 2; $p.Refresh()
  if ($p.MainWindowTitle -like "*$name*") { Start-Sleep 2; $d = [Runtime.InteropServices.Marshal]::BindToMoniker($Docx); break }
}
if (-not $d) { 'Word did not open the document.'; Stop-Process -Id $p.Id; exit 1 }
$w = $d.Application
if ($w.Version -ne '16.0' -or $d.ReadOnly) { "Bound to $($w.Name) $($w.Version), read-only: $($d.ReadOnly). Stopping."; Stop-Process -Id $p.Id; exit 1 }
$w.DisplayAlerts = 0
try {
  $d.TrackRevisions = $false
  $v = $d.ActiveWindow.View; $v.RevisionsFilter.Markup = 0; $v.RevisionsFilter.View = 0
  [void]$d.Fields.Update(); $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  foreach ($t in $d.TablesOfFigures) { $t.Update() }
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.UpdatePageNumbers() }
  foreach ($t in $d.TablesOfFigures) { $t.UpdatePageNumbers() }
  "$($w.Name) $($w.Version); TOC: $($d.TablesOfContents.Count); TOF: $($d.TablesOfFigures.Count); trang: $($d.ComputeStatistics(2)); hinh: $($d.InlineShapes.Count); bang: $($d.Tables.Count)"
  $d.TrackRevisions = $true
  "Revisions: $($d.Revisions.Count); TrackRevisions: $($d.TrackRevisions)"
  $d.Save()
  $d.ExportAsFixedFormat($Pdf, 17, $false, 0, 0, 1, 1, 0)
} finally {
  $d.Close(0)
  try { $w.Quit() } catch {}
  Start-Sleep 3; if (-not $p.HasExited) { Stop-Process -Id $p.Id }
}
