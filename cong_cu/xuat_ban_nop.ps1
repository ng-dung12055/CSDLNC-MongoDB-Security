# Make the submission copy with the real Microsoft Word: accept every tracked revision, switch tracking off,
# update fields, TOC and lists of tables/figures, save in place and export the PDF.
# Run it on a COPY (the tracked file stays as history). Binding follows cap_nhat_muc_luc_v4.ps1: on this machine
# the COM name and the .docx moniker open WPS, so WINWORD.EXE is started directly and the script binds to the
# document only after Word's window shows it. Refuses to run if Word is already open.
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
  $before = $d.Revisions.Count
  $d.TrackRevisions = $false
  $d.Revisions.AcceptAll()
  "$($w.Name) $($w.Version); revisions before: $before; after accept: $($d.Revisions.Count); comments: $($d.Comments.Count)"
  [void]$d.Fields.Update(); $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  foreach ($t in $d.TablesOfFigures) { $t.Update() }
  $d.Repaginate()
  foreach ($t in $d.TablesOfContents) { $t.UpdatePageNumbers() }
  foreach ($t in $d.TablesOfFigures) { $t.UpdatePageNumbers() }
  "TOC: $($d.TablesOfContents.Count); TOF: $($d.TablesOfFigures.Count); trang: $($d.ComputeStatistics(2)); revisions: $($d.Revisions.Count); TrackRevisions: $($d.TrackRevisions)"
  $d.Save()
  $d.ExportAsFixedFormat($Pdf, 17, $false, 0, 0, 1, 1, 0)
} finally {
  $d.Close(0)
  try { $w.Quit() } catch {}
  Start-Sleep 3; if (-not $p.HasExited) { Stop-Process -Id $p.Id }
}
