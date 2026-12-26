# Install Campus Pulse

## Android

Download the latest APK from [Campus Pulse Releases](https://github.com/kevin9isco7/Campuspulse/releases/latest/download/CampusPulse.apk), open it on the phone, and follow Android’s install prompts. The app loads the live Campus Pulse website, so site content updates arrive without reinstalling.

## iPhone and iPad

Open [Campus Pulse](https://campus-pulse-lac.vercel.app/) in Safari, tap **Share**, then **Add to Home Screen**. Open the new home screen icon to use the standalone app. The icon and welcome screen are included. iOS uses an installed web app because iPhones cannot install Android APK files.

## Sign-in and return visits

After the splash image, enter the email saved in your Campus Pulse join request. Campus Pulse sends a one-time code to that email. The code expires after ten minutes and works once. The app remembers the verified member session and greets them by name on later launches.

## Android signing

The GitHub Actions build publishes an installable APK. Configure the persistent keystore secrets described in `android/SIGNING.md` before rebuilding the APK for future in-place native app upgrades.
