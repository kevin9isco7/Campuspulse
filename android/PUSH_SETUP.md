# Campus Pulse push notifications

Campus Pulse uses Firebase Cloud Messaging for Android APK notifications and for
the installable website app on Android and iPhone/iPad. On the first launch of an
installed app, a member sees an in-app prompt to enable notifications. They can
also opt in later from **You → Enable notifications**. Dashboard announcements,
newly published devotions, and public events/live meetings alert members who
enabled notifications on that device.

## Firebase project setup

1. Create a Firebase project for Campus Pulse.
2. Add an Android app with package name `org.campuspulse.app`, then copy the full
   contents of its `google-services.json` file into the GitHub repository secret
   `FIREBASE_ANDROID_CONFIG`. Do not add this file to the repository.
3. Add a Web app in Firebase Project settings and copy its web configuration into
   the Vercel project environment variable `FIREBASE_WEB_CONFIG` as one JSON object.
4. In Firebase Project settings → Cloud Messaging, generate a Web Push certificate
   and set its public key as Vercel environment variable `FCM_VAPID_KEY`.
5. Create a service-account private key with Firebase Admin SDK permissions. Add
   its complete JSON contents to Vercel as `FIREBASE_SERVICE_ACCOUNT_JSON`, and set
   `FIREBASE_PROJECT_ID` to the project ID. Keep this private key only in Vercel.
6. Redeploy the Vercel project and build a new APK from the GitHub Actions workflow.
   The APK workflow reads `FIREBASE_ANDROID_CONFIG` when it creates the APK.

Set the Vercel variables for Production and Preview if both deployments should
send notifications. These values are separate from Android APK signing secrets.

## iPhone and iPad

Apple devices use web push through the installed Campus Pulse Home Screen app.
The member must add the website to the Home Screen and open that installed app.
The first-launch prompt can collect notification permission before sign-in; the
device token is linked to the member after sign-in. iOS/iPadOS 16.4 or later is
required. This setup does not create a native iOS IPA; native iOS push would
require an Xcode project and Apple push credentials.
