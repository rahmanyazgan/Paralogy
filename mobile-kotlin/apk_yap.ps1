Write-Host "Paralogy Android APK derleniyor..." -ForegroundColor Cyan
Set-Location -Path $PSScriptRoot
$env:GRADLE_USER_HOME = "C:\Users\Rahman\source\apps\_cache\gradle"
$env:JAVA_HOME        = "C:\Program Files\Android\Android Studio\jbr"
$env:ANDROID_HOME     = "C:\Users\Rahman\AppData\Local\Android\Sdk"
$env:PATH             = "$env:JAVA_HOME\bin;$env:PATH"

.\gradlew.bat testDebugUnitTest assembleRelease --no-daemon

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n==========================================" -ForegroundColor Red
    Write-Host "[HATA] Gradle derleme hatasi aldi!" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit $LASTEXITCODE
}

$apkPath = "app\build\outputs\apk\release\app-release.apk"
$destPath = "$PSScriptRoot\com.rahmanyazgan.paralogy.apk"

if (Test-Path $apkPath) {
    Copy-Item -Path $apkPath -Destination $destPath -Force
    Write-Host "`n==========================================" -ForegroundColor Cyan
    Write-Host "[BASARILI] APK basariyla olusturuldu!" -ForegroundColor Green
    Write-Host "Dosya: $destPath" -ForegroundColor Yellow
    Write-Host "==========================================" -ForegroundColor Cyan

    # WhatsApp Otomatik Gonderim (varsa)
    $sendScript = "$PSScriptRoot\scripts\send_whatsapp.py"
    if (Test-Path $sendScript) {
        Write-Host "`n[WHATSAPP] APK WhatsApp (@rahmanyazgan) uzerinden gonderiliyor..." -ForegroundColor Cyan
        python "$sendScript" "$destPath" "@rahmanyazgan"
    }
} else {
    Write-Host "`n==========================================" -ForegroundColor Red
    Write-Host "[HATA] APK dosyasi bulunamadi: $apkPath" -ForegroundColor Red
    Write-Host "==========================================" -ForegroundColor Red
    exit 1
}

Write-Host "`nTamamlandi."
