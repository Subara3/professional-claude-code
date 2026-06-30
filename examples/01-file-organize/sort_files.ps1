# 指定フォルダのファイルを、拡張子ごとにサブフォルダへ振り分ける。
# 使い方:  powershell -ExecutionPolicy Bypass -File sort_files.ps1 <フォルダ> [-Yes]
param(
    [Parameter(Mandatory = $true)][string]$Folder,  # 対象フォルダ
    [switch]$Yes                                     # 確認なしで実行
)
$map = @{                                            # 拡張子 → 行き先サブフォルダ
    '.jpg' = 'images'; '.png' = 'images'; '.gif' = 'images'; '.webp' = 'images'
    '.pdf' = 'pdfs'
    '.txt' = 'docs'; '.md' = 'docs'; '.docx' = 'docs'
    '.xlsx' = 'spreadsheets'; '.csv' = 'spreadsheets'
    '.mp3' = 'audio'; '.mp4' = 'video'; '.zip' = 'archives'
}
$logName = 'move_log.txt'

# まず「どのファイルをどこへ動かすか」の計画を立てる
$plan = foreach ($f in Get-ChildItem -LiteralPath $Folder -File) {
    if ($f.Name -eq $logName) { continue }
    $sub = $map[$f.Extension.ToLower()]
    if (-not $sub) { $sub = 'others' }               # 表にない拡張子は others へ
    [pscustomobject]@{ Name = $f.Name; Sub = $sub; Full = $f.FullName }
}

# 動かす前に一覧で見せる
Write-Host '--- これから、こう動かします ---'
foreach ($p in $plan | Sort-Object Name) { '  {0}  ->  {1}/' -f $p.Name, $p.Sub }

# y を押したとき（または -Yes 指定）だけ実際に動かす
if (-not $Yes -and (Read-Host '実行しますか？ (y/N)') -ne 'y') { return }

# 振り分けて、動かした記録を move_log.txt に残す（あとで元に戻せる）
$log = foreach ($p in $plan) {
    $dir = Join-Path $Folder $p.Sub
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory $dir | Out-Null }
    $to = Join-Path $dir $p.Name
    Move-Item -LiteralPath $p.Full -Destination $to
    "$($p.Full)`t$to"
}
$log | Set-Content -LiteralPath (Join-Path $Folder $logName) -Encoding UTF8
