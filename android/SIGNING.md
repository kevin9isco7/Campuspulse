# Campus Pulse Android signing

The APK build runs on GitHub Actions with Java 17, Gradle 8.9, and the Android SDK. Website content is loaded from the live Campus Pulse site, so website updates do not require a new APK.

## Set up a persistent signing key

Generate one private key on a trusted computer with a JDK. Keep the `.jks` file and its passwords private and backed up. Do not commit the key file.

```powershell
keytool -genkeypair -v -keystore campus-pulse-upload.jks -alias campus-pulse -keyalg RSA -keysize 4096 -validity 10000
$env:ANDROID_KEYSTORE_BASE64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes("campus-pulse-upload.jks"))
Set-Clipboard $env:ANDROID_KEYSTORE_BASE64
```

In GitHub, open **Campuspulse → Settings → Secrets and variables → Actions → New repository secret** and add:

- `ANDROID_KEYSTORE_BASE64`: the clipboard value from the PowerShell command
- `ANDROID_KEYSTORE_PASSWORD`: the keystore password
- `ANDROID_KEY_ALIAS`: `campus-pulse`
- `ANDROID_KEY_PASSWORD`: the key password

After all four secrets are present, future APK builds use that persistent release key. Until then, GitHub Actions publishes a debug-signed APK that Android can install; debug-signed APKs cannot be upgraded in place with a later APK signed by a different key.

## Download

After the Android build workflow finishes, the latest APK is available from the repository’s latest GitHub Release at `https://github.com/kevin9isco7/Campuspulse/releases/latest/download/CampusPulse.apk`.
