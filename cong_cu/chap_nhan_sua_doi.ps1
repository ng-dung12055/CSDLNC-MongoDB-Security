# Accept every tracked revision in a COPY of a document with the real Microsoft Word and save it in place.
# Used to make the clean baseline of a new version (the previous version keeps its revisions as history).
# Binding follows cap_nhat_muc_luc_v4.ps1: on this machine the COM name and the .docx moniker open WPS, so WINWORD.EXE
# is started directly and the script binds to the document only after Word's window shows it. Refuses to run if Word is open.
param([string]$Docx)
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
  "$($w.Name) $($w.Version); revisions before: $before; after: $($d.Revisions.Count); comments: $($d.Comments.Count)"
  $d.Save()
} finally {
  $d.Close(0)
  try { $w.Quit() } catch {}
  Start-Sleep 3; if (-not $p.HasExited) { Stop-Process -Id $p.Id }
}
