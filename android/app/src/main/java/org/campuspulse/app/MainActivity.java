package org.campuspulse.app;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.Build;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.webkit.CookieManager;
import android.webkit.PermissionRequest;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.JavascriptInterface;
import org.json.JSONTokener;
import com.google.firebase.FirebaseApp;
import com.google.firebase.messaging.FirebaseMessaging;

import java.util.ArrayList;
import java.util.List;

public class MainActivity extends Activity {
    private static final int FILE_PICKER_REQUEST = 1001;
    private static final int MEDIA_PERMISSION_REQUEST = 1002;
    private static final int PUSH_PERMISSION_REQUEST = 1003;
    public static final String SITE_HOST = "campus-pulse-lac.vercel.app";
    public static final String ACTION_PUSH_TOKEN_UPDATED = "org.campuspulse.app.PUSH_TOKEN_UPDATED";
    private static final String SITE_URL = "https://" + SITE_HOST + "/app/login/";
    private static final String PREFERENCES = "campus_pulse_app";
    private static final String USER_NAME = "user_name";

    private WebView webView;
    private ValueCallback<Uri[]> fileUploadCallback;
    private PermissionRequest pendingWebPermission;
    private static final String PUSH_TOKEN = "push_token";

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(0xFF101817);
        getWindow().setNavigationBarColor(0xFF101817);

        createNotificationChannel();

        SharedPreferences preferences = getSharedPreferences(PREFERENCES, MODE_PRIVATE);
        String savedName = preferences.getString(USER_NAME, "").trim();
        showSplashScreen(savedName, preferences);
    }

    private void showSplashScreen(String savedName, SharedPreferences preferences) {
        ImageView splash = new ImageView(this);
        splash.setImageResource(R.drawable.app_splash);
        splash.setScaleType(ImageView.ScaleType.CENTER_CROP);
        splash.setContentDescription("Campus Pulse gathering");
        getWindow().setStatusBarColor(0xFF101817);
        setContentView(splash, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        new Handler(Looper.getMainLooper()).postDelayed(() -> {
            if (isFinishing()) return;
            if (savedName.isEmpty()) openWebsite();
            else showWelcomeScreen(savedName);
        }, 1900);
    }

    private void showWelcomeScreen(String savedName) {
        LinearLayout screen = new LinearLayout(this);
        screen.setOrientation(LinearLayout.VERTICAL);
        screen.setGravity(Gravity.CENTER);
        int padding = dp(26);
        screen.setPadding(padding, padding, padding, padding);
        screen.setBackgroundColor(0xFF101817);

        ImageView logo = new ImageView(this);
        logo.setImageResource(R.drawable.app_icon);
        logo.setScaleType(ImageView.ScaleType.FIT_CENTER);
        screen.addView(logo, new LinearLayout.LayoutParams(dp(288), dp(288)));

        TextView title = new TextView(this);
        title.setGravity(Gravity.CENTER);
        title.setTextColor(0xFFDFBD70);
        title.setTextSize(26);
        title.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        LinearLayout.LayoutParams titleParams = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        titleParams.setMargins(0, dp(16), 0, dp(8));
        screen.addView(title, titleParams);

        TextView message = new TextView(this);
        message.setGravity(Gravity.CENTER);
        message.setTextColor(0xFFD4D9D7);
        message.setTextSize(16);
        screen.addView(message, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        title.setText("Welcome back, " + savedName);
        message.setText("We’re glad you’re here with the Campus Pulse family.");
        new Handler(Looper.getMainLooper()).postDelayed(this::openWebsite, 1400);

        setContentView(screen);
    }

    private int dp(int value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private void openWebsite() {
        if (isFinishing()) return;
        webView = new WebView(this);
        webView.setBackgroundColor(0xFF101817);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.getSettings().setDomStorageEnabled(true);
        webView.getSettings().setAllowFileAccess(false);
        webView.getSettings().setAllowContentAccess(true);
        webView.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        webView.addJavascriptInterface(new PushBridge(), "CampusPulseNative");
        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(webView, true);

        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                view.evaluateJavascript(
                        "(function(){try{return localStorage.getItem('campusPulseAppName')}catch(e){return null}})()",
                        result -> {
                            try {
                                Object value = new JSONTokener(result).nextValue();
                                if (value instanceof String && !((String) value).trim().isEmpty()) {
                                    getSharedPreferences(PREFERENCES, MODE_PRIVATE).edit()
                                            .putString(USER_NAME, ((String) value).trim()).apply();
                                }
                            } catch (Exception ignored) {
                                // A page without a saved app name needs no native profile update.
                            }
                        });
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if ("https".equals(uri.getScheme()) && SITE_HOST.equals(uri.getHost())) {
                    return false;
                }
                openExternal(uri);
                return true;
            }
        });

        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback,
                                             FileChooserParams params) {
                if (fileUploadCallback != null) fileUploadCallback.onReceiveValue(null);
                fileUploadCallback = callback;
                try {
                    startActivityForResult(params.createIntent(), FILE_PICKER_REQUEST);
                    return true;
                } catch (ActivityNotFoundException error) {
                    fileUploadCallback = null;
                    return false;
                }
            }

            @Override
            public void onPermissionRequest(PermissionRequest request) {
                runOnUiThread(() -> grantWebMediaPermission(request));
            }
        });

        setContentView(webView);
        String target = getIntent() == null ? null : getIntent().getDataString();
        if (getIntent() != null && getIntent().hasExtra("url")) target = getIntent().getStringExtra("url");
        webView.loadUrl(isTrustedSiteUrl(target) ? target : SITE_URL);
    }

    private boolean isTrustedSiteUrl(String value) {
        if (value == null) return false;
        Uri uri = Uri.parse(value);
        return "https".equals(uri.getScheme()) && SITE_HOST.equals(uri.getHost());
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return;
        NotificationManager manager = getSystemService(NotificationManager.class);
        if (manager != null) manager.createNotificationChannel(new NotificationChannel(
                "campus_pulse_updates", "Campus Pulse updates", NotificationManager.IMPORTANCE_DEFAULT));
    }

    private class PushBridge {
        @JavascriptInterface
        public boolean isPushConfigured() {
            return !FirebaseApp.getApps(MainActivity.this).isEmpty();
        }

        @JavascriptInterface
        public String getPushToken() {
            return getSharedPreferences(PREFERENCES, MODE_PRIVATE).getString(PUSH_TOKEN, "");
        }

        @JavascriptInterface
        public void requestPushPermission() {
            runOnUiThread(() -> {
                if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)
                        != PackageManager.PERMISSION_GRANTED) {
                    requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, PUSH_PERMISSION_REQUEST);
                } else {
                    retrievePushToken();
                }
            });
        }
    }

    private void retrievePushToken() {
        if (FirebaseApp.getApps(this).isEmpty()) return;
        FirebaseMessaging.getInstance().getToken().addOnSuccessListener(token -> {
            if (token == null || token.isEmpty()) return;
            getSharedPreferences(PREFERENCES, MODE_PRIVATE).edit().putString(PUSH_TOKEN, token).apply();
            if (webView != null) {
                String quoted = org.json.JSONObject.quote(token);
                webView.post(() -> webView.evaluateJavascript(
                        "window.CampusPulsePush && window.CampusPulsePush.registerNativeToken(" + quoted + ");", null));
            }
        });
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        String target = intent == null ? null : intent.getDataString();
        if (intent != null && intent.hasExtra("url")) target = intent.getStringExtra("url");
        if (webView != null && isTrustedSiteUrl(target)) webView.loadUrl(target);
    }

    private void openExternal(Uri uri) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, uri));
        } catch (ActivityNotFoundException ignored) {
            // Leave the current page open if Android has no app for this link.
        }
    }

    private void grantWebMediaPermission(PermissionRequest request) {
        List<String> missing = new ArrayList<>();
        for (String resource : request.getResources()) {
            if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource) &&
                    checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
                missing.add(Manifest.permission.CAMERA);
            }
            if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(resource) &&
                    checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                missing.add(Manifest.permission.RECORD_AUDIO);
            }
        }
        if (!missing.isEmpty()) {
            pendingWebPermission = request;
            requestPermissions(missing.toArray(new String[0]), MEDIA_PERMISSION_REQUEST);
            return;
        }
        request.grant(request.getResources());
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == MEDIA_PERMISSION_REQUEST && pendingWebPermission != null) {
            boolean granted = grantResults.length > 0;
            for (int result : grantResults) granted &= result == PackageManager.PERMISSION_GRANTED;
            if (granted) pendingWebPermission.grant(pendingWebPermission.getResources());
            else pendingWebPermission.deny();
            pendingWebPermission = null;
        } else if (requestCode == PUSH_PERMISSION_REQUEST && grantResults.length > 0) {
            if (grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                retrievePushToken();
            } else if (webView != null) {
                webView.evaluateJavascript(
                        "window.CampusPulsePush && window.CampusPulsePush.permissionDenied();", null);
            }
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_PICKER_REQUEST && fileUploadCallback != null) {
            Uri[] results = resultCode == RESULT_OK && data != null
                    ? WebChromeClient.FileChooserParams.parseResult(resultCode, data) : null;
            fileUploadCallback.onReceiveValue(results);
            fileUploadCallback = null;
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (fileUploadCallback != null) fileUploadCallback.onReceiveValue(null);
        if (webView != null) {
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
