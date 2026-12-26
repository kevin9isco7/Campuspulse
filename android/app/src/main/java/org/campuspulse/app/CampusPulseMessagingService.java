package org.campuspulse.app;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;

import androidx.core.app.NotificationCompat;

import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

public class CampusPulseMessagingService extends FirebaseMessagingService {
    private static final String PREFERENCES = "campus_pulse_app";
    private static final String PUSH_TOKEN = "push_token";
    private static final String CHANNEL_ID = "campus_pulse_updates";

    @Override
    public void onNewToken(String token) {
        super.onNewToken(token);
        getSharedPreferences(PREFERENCES, MODE_PRIVATE).edit().putString(PUSH_TOKEN, token).apply();
        Intent update = new Intent(MainActivity.ACTION_PUSH_TOKEN_UPDATED);
        update.setPackage(getPackageName());
        sendBroadcast(update);
    }

    @Override
    public void onMessageReceived(RemoteMessage message) {
        super.onMessageReceived(message);
        String title = message.getNotification() != null && message.getNotification().getTitle() != null
                ? message.getNotification().getTitle() : "Campus Pulse";
        String body = message.getNotification() != null ? message.getNotification().getBody() : "";
        String target = message.getData().get("url");
        if (target == null || target.isEmpty()) target = "/app/announcements/";

        NotificationManager manager = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager == null) return;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(new NotificationChannel(
                    CHANNEL_ID, "Campus Pulse updates", NotificationManager.IMPORTANCE_DEFAULT));
        }
        Intent open = new Intent(this, MainActivity.class);
        open.setAction(Intent.ACTION_VIEW);
        Uri targetUri = Uri.parse(target);
        if (!"https".equals(targetUri.getScheme())) targetUri = Uri.parse("https://" + MainActivity.SITE_HOST + target);
        open.setData(targetUri);
        open.addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent pendingIntent = PendingIntent.getActivity(
                this, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        NotificationCompat.Builder notification = new NotificationCompat.Builder(this, CHANNEL_ID)
                .setSmallIcon(R.drawable.app_icon)
                .setContentTitle(title)
                .setContentText(body)
                .setStyle(new NotificationCompat.BigTextStyle().bigText(body))
                .setContentIntent(pendingIntent)
                .setAutoCancel(true)
                .setPriority(NotificationCompat.PRIORITY_DEFAULT);
        manager.notify((int) (System.currentTimeMillis() & 0x7fffffff), notification.build());
    }
}
