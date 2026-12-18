param(
  [Parameter(Mandatory = $true)][string]$DocxPath,
  [string]$PdfPath
)
# Opens the report in Microsoft Word, refreshes the table of contents and all fields,
# saves the .docx and (optionally) exports a PDF for visual checking.
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open((Resolve-Path $DocxPath).Path, $false, $false)
  foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  $doc.Fields.Update() | Out-Null
  foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
  $doc.Save()
  if ($PdfPath) {
    $doc.ExportAsFixedFormat($PdfPath, 17)  # 17 = wdExportFormatPDF
  }
  "pages=" + $doc.ComputeStatistics(2)
  $doc.Close($false)
} finally {
  $word.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
