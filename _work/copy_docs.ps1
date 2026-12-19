$ErrorActionPreference = 'Stop'
$base = "C:\Users\黄海龙\Desktop\pp项目\粤港澳大湾区大学生艺术节\广东省第六届粤港澳大湾区艺术节各类型作品具体要求"
$dest = "C:\Users\黄海龙\Desktop\pp项目\粤港澳大湾区大学生艺术节\_work"
$files = Get-ChildItem -Path $base -Filter "1189-*" 
foreach ($f in $files) {
  $target = Join-Path $dest $f.Name
  try {
    Copy-Item -LiteralPath $f.FullName -Destination $target -Force
    Write-Output "COPIED: $($f.Name)"
  } catch {
    Write-Output "COPY-FAIL: $($f.Name) -- $($_.Exception.Message)"
  }
}
Get-ChildItem $dest -Filter "1189-*" | ForEach-Object { "{0}  {1} bytes" -f $_.Name, $_.Length }
