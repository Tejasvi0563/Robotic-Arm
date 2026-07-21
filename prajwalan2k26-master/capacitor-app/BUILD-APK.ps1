# ============================================================
#  BUILD-APK.ps1  —  Robotic Arm Simulator Android APK Builder
#  Run this script AFTER installing Node.js, JDK 17, Android Studio
# ============================================================

Set-Location "$PSScriptRoot"

Write-Host "`n[1/5] Checking prerequisites..." -ForegroundColor Cyan
try { node --version | Out-Null } catch { Write-Error "Node.js not found. Install from https://nodejs.org"; exit 1 }
try { java -version 2>&1 | Out-Null } catch { Write-Error "Java (JDK 17) not found. Install from https://adoptium.net"; exit 1 }

if (-not $env:ANDROID_HOME -and -not $env:ANDROID_SDK_ROOT) {
    Write-Warning "ANDROID_HOME / ANDROID_SDK_ROOT not set. Make sure Android Studio SDK is configured."
}

Write-Host "`n[2/5] Installing npm dependencies..." -ForegroundColor Cyan
npm install

Write-Host "`n[3/5] Initializing Capacitor..." -ForegroundColor Cyan
npx cap init "Robotic Arm" "com.roboticarm.simulator" --web-dir www 2>&1 | Out-Null

Write-Host "`n[4/5] Adding Android platform & syncing..." -ForegroundColor Cyan
npx cap add android
npx cap sync android

Write-Host "`n[5/5] Building debug APK with Gradle..." -ForegroundColor Cyan
Set-Location "android"
.\gradlew.bat assembleDebug

$apkPath = "app\build\outputs\apk\debug\app-debug.apk"
if (Test-Path $apkPath) {
    $fullPath = Resolve-Path $apkPath
    Write-Host "`n✅ APK built successfully!" -ForegroundColor Green
    Write-Host "📦 APK Location: $fullPath" -ForegroundColor Yellow
    Write-Host "`nTo install on your Android phone:"
    Write-Host "  1. Transfer $apkPath to your phone"
    Write-Host "  2. Settings → Security → Allow unknown sources (Enable)"
    Write-Host "  3. Open the APK file on your phone to install"
} else {
    Write-Error "❌ APK build failed. Check the Gradle output above for errors."
}
