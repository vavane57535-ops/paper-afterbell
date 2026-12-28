package com.paperafterbell.requiem;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

/** Pendant une partie : garde l'appli, le processeur et le Wi-Fi éveillés pour que la connexion et la voix tiennent. */
public final class Garde extends Service {
    private PowerManager.WakeLock eveil;
    private WifiManager.WifiLock wifi;

    @Override
    public int onStartCommand(Intent i, int f, int id) {
        try {
            Notification n = avis();
            if (Build.VERSION.SDK_INT >= 29) {
                int t = ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK;
                if (Build.VERSION.SDK_INT >= 30 && checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) t |= ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE;
                try {
                    startForeground(1, n, t);
                } catch (RuntimeException e) {
                    startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);
                }
            } else startForeground(1, n);
        } catch (RuntimeException e) {
            stopSelf();
            return START_NOT_STICKY;
        }
        verrous();
        return START_NOT_STICKY;
    }

    @SuppressWarnings("deprecation")
    private void verrous() {
        if (eveil == null) {
            eveil = ((PowerManager) getSystemService(POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "requiem:partie");
            eveil.setReferenceCounted(false);
        }
        eveil.acquire(4 * 60 * 60 * 1000L);
        if (wifi == null) {
            WifiManager w = (WifiManager) getApplicationContext().getSystemService(WIFI_SERVICE);
            if (w != null) {
                wifi = w.createWifiLock(Build.VERSION.SDK_INT >= 29 ? WifiManager.WIFI_MODE_FULL_LOW_LATENCY : WifiManager.WIFI_MODE_FULL_HIGH_PERF, "requiem:partie");
                wifi.setReferenceCounted(false);
            }
        }
        if (wifi != null) wifi.acquire();
    }

    @SuppressWarnings("deprecation")
    private Notification avis() {
        Notification.Builder b;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel c = new NotificationChannel("partie", "Partie en cours", NotificationManager.IMPORTANCE_LOW);
            c.setShowBadge(false);
            ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).createNotificationChannel(c);
            b = new Notification.Builder(this, "partie");
        } else b = new Notification.Builder(this);
        Intent i = new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        return b.setSmallIcon(R.drawable.plume).setContentTitle("Paper Requiem").setContentText("Partie en cours : la connexion est gardée. Touche pour revenir.")
            .setContentIntent(PendingIntent.getActivity(this, 0, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT)).setOngoing(true).build();
    }

    @Override
    public void onTaskRemoved(Intent i) {
        stopSelf();
    }

    @Override
    public void onDestroy() {
        if (eveil != null && eveil.isHeld()) eveil.release();
        if (wifi != null && wifi.isHeld()) wifi.release();
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent i) {
        return null;
    }
}
