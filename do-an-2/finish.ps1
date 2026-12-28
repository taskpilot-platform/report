# Cập nhật mục lục, số hình, số bảng rồi xuất PDF và đếm trang.
# Dùng một cửa sổ Word riêng, không đụng tới cửa sổ Word đang mở của người dùng.
param([string]$Docx = '', [int]$MaxPages = 120)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Docx) { $Docx = (Get-ChildItem $here -Filter 'DA2_*.docx' | Where-Object { $_.Name -notlike '~$*' } | Select-Object -First 1).FullName }
$pdf = [IO.Path]::ChangeExtension($Docx, '.pdf')
$before = @(Get-Process WINWORD -ErrorAction Ignore | ForEach-Object { $_.Id })
$word = New-Object -ComObject Word.Application
$mine = @(Get-Process WINWORD -ErrorAction Ignore | Where-Object { $before -notcontains $_.Id } | ForEach-Object { $_.Id })
if (-not $mine.Count) {
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    throw 'Khong mo duoc cua so Word rieng, dung lai de khong anh huong Word dang mo'
}
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($Docx, $false, $false, $false)
    # Lượt 1 cập nhật số hình, số bảng; lượt 2 cập nhật chỗ nhắc tới chúng và các danh mục.
    foreach ($pass in 1, 2) {
        [void]$doc.Fields.Update()
        foreach ($t in $doc.TablesOfContents) { $t.Update() }
        foreach ($t in $doc.TablesOfFigures) { $t.Update() }
        $doc.Repaginate()
    }
    $bad = 0
    foreach ($f in $doc.Fields) { if ($f.Result.Text -match 'Error!|Lỗi!') { $bad++; "FIELD LOI: $($f.Code.Text)" } }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
    $pages = $doc.ComputeStatistics(2)
    $words = $doc.ComputeStatistics(0)
    $doc.Close(0)
    "trang=$pages tu=$words loi_field=$bad pdf=$pdf"
    if ($bad) { throw "$bad field bi loi" }
    if ($pages -gt $MaxPages) { throw "Bao cao dai $pages trang, vuot gioi han $MaxPages trang" }
}
finally {
    try { $word.Quit(0) } catch {}
    Remove-Variable doc, t, f -ErrorAction Ignore
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    [GC]::Collect(); [GC]::WaitForPendingFinalizers()
    # Chỉ đóng đúng tiến trình Word do script này mở nếu nó không tự thoát.
    foreach ($id in $mine) { try { if (-not (Get-Process -Id $id -ErrorAction Stop).WaitForExit(8000)) { Stop-Process -Id $id -Force } } catch {} }
}
