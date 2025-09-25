# PowerShell script to create Windows shortcuts

$WshShell = New-Object -comObject WScript.Shell

# 起動用ショートカット
$StartShortcut = $WshShell.CreateShortcut("$PWD\棚卸システム_起動.lnk")
$StartShortcut.TargetPath = "$PWD\start.bat"
$StartShortcut.WorkingDirectory = "$PWD"
$StartShortcut.Description = "棚卸システムを起動します"
$StartShortcut.IconLocation = "C:\Windows\System32\SHELL32.dll, 25"
$StartShortcut.Save()

# ブラウザ起動用ショートカット
$BrowserShortcut = $WshShell.CreateShortcut("$PWD\棚卸システム_ブラウザ起動.lnk")
$BrowserShortcut.TargetPath = "http://localhost:5001"
$BrowserShortcut.Description = "棚卸システムをブラウザで開きます"
$BrowserShortcut.IconLocation = "C:\Windows\System32\SHELL32.dll, 13"
$BrowserShortcut.Save()

Write-Host "ショートカットが作成されました！"
Write-Host "- 棚卸システム_起動.lnk: アプリケーション起動"
Write-Host "- 棚卸システム_ブラウザ起動.lnk: ブラウザで開く"