package com.paperafterbell.requiem;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.graphics.Insets;
import android.media.AudioDeviceInfo;
import android.media.AudioManager;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.DisplayCutout;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Paper Requiem en plein écran. Pendant une partie, un service garde la connexion même écran éteint ou appli en arrière-plan. */
public final class MainActivity extends Activity {
    // Domaine réservé par Google à cet usage. Rien n'y est téléchargé : les fichiers viennent de l'APK.
    private static final String HOTE = "appassets.androidplatform.net";
    private static final String DEBUT = "https://" + HOTE + "/index.html";
    private static final int ENCRE = 0xFF0B0812;

    private FrameLayout racine;
    private WebView web;
    private int plantages;
    private long dernier;
    private boolean enPartie;
    private PermissionRequest micro;
    private AudioManager audio;
    private ConnectivityManager.NetworkCallback reseau;

    /** Une page qui se croit toujours visible : Android ne ralentit ni ses minuteries ni son réseau. */
    private final class Toile extends WebView {
        Toile(Context c) {
            super(c);
        }

        @Override
        protected void onWindowVisibilityChanged(int v) {
            super.onWindowVisibilityChanged(enPartie ? View.VISIBLE : v);
        }
    }

    @Override
    protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        audio = (AudioManager) getSystemService(AUDIO_SERVICE);
        setVolumeControlStream(AudioManager.USE_DEFAULT_STREAM_TYPE); // les boutons règlent ce qu'on entend, voix comprise
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams lp = w.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            w.setAttributes(lp);
        }
        racine = new FrameLayout(this);
        racine.setBackgroundColor(ENCRE);
        racine.setOnApplyWindowInsetsListener((v, i) -> eviteEncoche(v, i));
        setContentView(racine);
        lance();
        pleinEcran();
        suisReseau();
    }

    /** Passage du Wi-Fi à la 4G ou retour du réseau : le jeu renoue tout de suite ses liaisons. */
    private void suisReseau() {
        ConnectivityManager c = (ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE);
        if (c == null) return;
        reseau = new ConnectivityManager.NetworkCallback() {
            private Network actuel;

            @Override
            public void onAvailable(Network n) {
                boolean change = actuel != null && !actuel.equals(n) || perdu;
                actuel = n;
                perdu = false;
                if (change) racine.postDelayed(() -> js("window.PONT_RESEAU && PONT_RESEAU()"), 250);
            }

            private boolean perdu;

            @Override
            public void onLost(Network n) {
                perdu = true;
            }
        };
        try {
            c.registerDefaultNetworkCallback(reseau);
        } catch (RuntimeException e) {
            reseau = null;
        }
    }

    private void js(String code) {
        if (web != null) web.evaluateJavascript(code, null);
    }

    /** Le jeu reste à côté de l'encoche ou du trou de la caméra. */
    private static WindowInsets eviteEncoche(View v, WindowInsets i) {
        if (Build.VERSION.SDK_INT >= 30) {
            Insets c = i.getInsets(WindowInsets.Type.displayCutout());
            v.setPadding(c.left, c.top, c.right, c.bottom);
            return WindowInsets.CONSUMED;
        }
        if (Build.VERSION.SDK_INT >= 28) {
            DisplayCutout c = i.getDisplayCutout();
            if (c == null) v.setPadding(0, 0, 0, 0);
            else v.setPadding(c.getSafeInsetLeft(), c.getSafeInsetTop(), c.getSafeInsetRight(), c.getSafeInsetBottom());
            return i.consumeDisplayCutout().consumeSystemWindowInsets();
        }
        return i.consumeSystemWindowInsets();
    }

    private void lance() {
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        web = new Toile(this);
        web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, false); // même en arrière-plan
        web.setBackgroundColor(ENCRE);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100); // la mise en page a déjà ses propres tailles
        web.addJavascriptInterface(new Pont(), "Telephone");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest q) {
                runOnUiThread(() -> demandeMicro(q));
            }
        });
        racine.addView(web, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        web.loadUrl(DEBUT);
        final WebView celle = web;
        racine.postDelayed(() -> verifie(celle), 12000);
    }

    /** Un moteur web trop ancien laisserait un écran vide : on le dit plutôt que de ne rien afficher. */
    private void verifie(WebView v) {
        if (v != web || isFinishing()) return;
        v.evaluateJavascript("window.jeu ? 1 : document.readyState === 'complete' ? 0 : 2", r -> {
            if ("0".equals(r)) panne(); // page entièrement chargée, mais le jeu n'a pas pu s'exécuter
            else if (!"1".equals(r)) racine.postDelayed(() -> verifie(v), 5000); // téléphone lent : on patiente
        });
    }

    private void demandeMicro(PermissionRequest q) {
        boolean son = false;
        for (String r : q.getResources()) if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) son = true;
        if (!son || !HOTE.equals(q.getOrigin().getHost())) {
            q.deny();
            return;
        }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) accorde(q);
        else {
            micro = q;
            requestPermissions(new String[] {Manifest.permission.RECORD_AUDIO}, 1);
        }
    }

    private void accorde(PermissionRequest q) {
        q.grant(new String[] {PermissionRequest.RESOURCE_AUDIO_CAPTURE});
        if (enPartie) garde(true); // le service prend aussi le micro en charge
        for (int t : new int[] {400, 1500, 4000}) racine.postDelayed(this::hautParleur, t);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] p, int[] r) {
        super.onRequestPermissionsResult(code, p, r);
        if (code != 1 || micro == null) return;
        if (r.length > 0 && r[0] == PackageManager.PERMISSION_GRANTED) accorde(micro);
        else micro.deny();
        micro = null;
    }

    /** Micro ouvert, Android passe en mode « appel » : écouteur et petit volume. On force le haut-parleur, sauf casque branché. */
    @SuppressWarnings("deprecation")
    private void hautParleur() {
        if (audio == null || isFinishing()) return;
        try {
            if (Build.VERSION.SDK_INT >= 31) {
                AudioDeviceInfo haut = null, casque = null;
                for (AudioDeviceInfo d : audio.getAvailableCommunicationDevices()) {
                    int t = d.getType();
                    if (t == AudioDeviceInfo.TYPE_BUILTIN_SPEAKER) haut = d;
                    else if (t != AudioDeviceInfo.TYPE_BUILTIN_EARPIECE && t != AudioDeviceInfo.TYPE_TELEPHONY) casque = d;
                }
                AudioDeviceInfo choix = casque != null ? casque : haut;
                if (choix != null) audio.setCommunicationDevice(choix);
            } else {
                boolean casque = false;
                List<Integer> dehors = new ArrayList<>();
                Collections.addAll(dehors, AudioDeviceInfo.TYPE_WIRED_HEADSET, AudioDeviceInfo.TYPE_WIRED_HEADPHONES, AudioDeviceInfo.TYPE_BLUETOOTH_A2DP, AudioDeviceInfo.TYPE_BLUETOOTH_SCO, 22);
                for (AudioDeviceInfo d : audio.getDevices(AudioManager.GET_DEVICES_OUTPUTS)) if (dehors.contains(d.getType())) casque = true;
                audio.setSpeakerphoneOn(!casque);
            }
            int m = audio.getStreamMaxVolume(AudioManager.STREAM_VOICE_CALL);
            if (audio.getStreamVolume(AudioManager.STREAM_VOICE_CALL) < m * .8) audio.setStreamVolume(AudioManager.STREAM_VOICE_CALL, Math.round(m * .85f), 0);
        } catch (RuntimeException e) {
            // réglage refusé par ce téléphone : le son reste où il est
        }
    }

    private void garde(boolean oui) {
        Intent i = new Intent(this, Garde.class);
        try {
            if (!oui) stopService(i);
            else if (Build.VERSION.SDK_INT >= 26) startForegroundService(i);
            else startService(i);
        } catch (RuntimeException e) {
            // service refusé : la partie continue tant que l'appli est à l'écran
        }
    }

    private void panne() {
        if (isFinishing()) return;
        new AlertDialog.Builder(this)
            .setMessage("Le jeu n’a pas pu démarrer. Mets à jour « Android System WebView » dans le Play Store, puis relance-le.")
            .setPositiveButton("Ouvrir le Play Store", (d, n) -> ouvre(Uri.parse("market://details?id=com.google.android.webview")))
            .setNegativeButton("Fermer", null)
            .show();
    }

    private void ouvre(Uri u) {
        try {
            startActivity(new Intent(Intent.ACTION_VIEW, u));
        } catch (ActivityNotFoundException e) {
            // aucune application pour ouvrir ce lien
        }
    }

    private final class Client extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!HOTE.equals(u.getHost())) return null;
            String p = u.getPath() == null ? "" : u.getPath().replaceFirst("^/+", "");
            try {
                String type = type(p);
                return new WebResourceResponse(type, type.startsWith("text/") ? "utf-8" : null, 200, "OK",
                    Collections.singletonMap("Cache-Control", "no-cache"), getAssets().open("jeu/" + p));
            } catch (IOException e) {
                return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found",
                    Collections.<String, String>emptyMap(), new ByteArrayInputStream(new byte[0]));
            }
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            if (HOTE.equals(r.getUrl().getHost())) return false;
            ouvre(r.getUrl());
            return true;
        }

        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            racine.removeView(v); // Android a repris la mémoire : on relance, la partie est sauvegardée
            v.destroy();
            if (v != web) return true;
            long t = SystemClock.elapsedRealtime();
            plantages = t - dernier < 60000 ? plantages + 1 : 1; // seuls comptent les plantages à la chaîne
            dernier = t;
            if (plantages < 4) lance();
            else {
                web = null;
                panne();
            }
            return true;
        }
    }

    private static String type(String p) {
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js")) return "text/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".woff2")) return "font/woff2";
        if (p.endsWith(".json")) return "application/json";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".ogg")) return "audio/ogg";
        if (p.endsWith(".mp3")) return "audio/mpeg";
        return "application/octet-stream";
    }

    /** Ce que le jeu peut demander au téléphone. */
    private final class Pont {
        @JavascriptInterface
        public void partie(boolean oui) {
            runOnUiThread(() -> {
                enPartie = oui;
                garde(oui);
                if (oui && Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && micro == null)
                    requestPermissions(new String[] {Manifest.permission.POST_NOTIFICATIONS}, 2);
            });
        }

        @JavascriptInterface
        public void partager(String texte) {
            runOnUiThread(() -> startActivity(Intent.createChooser(
                new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, texte), "Envoyer le code")));
        }
    }

    @Override
    public void onBackPressed() {
        if (web == null) {
            finish();
            return;
        }
        web.evaluateJavascript("window.RETOUR ? RETOUR() : false", r -> {
            if (!"true".equals(r)) moveTaskToBack(true);
        });
    }

    @Override
    protected void onPause() {
        if (web != null && !enPartie) web.onPause(); // pendant une partie, rien ne s'arrête
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
        js("window.PONT_RESEAU && PONT_RESEAU()");
        if (enPartie) hautParleur();
    }

    @Override
    public void onWindowFocusChanged(boolean actif) {
        super.onWindowFocusChanged(actif);
        if (actif) pleinEcran();
    }

    @Override
    protected void onDestroy() {
        enPartie = false;
        garde(false);
        if (reseau != null) ((ConnectivityManager) getSystemService(CONNECTIVITY_SERVICE)).unregisterNetworkCallback(reseau);
        racine.removeAllViews();
        if (web != null) web.destroy();
        super.onDestroy();
    }

    @SuppressWarnings("deprecation")
    private void pleinEcran() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController c = getWindow().getInsetsController();
            if (c == null) return;
            c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
            c.hide(WindowInsets.Type.systemBars());
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }
}
