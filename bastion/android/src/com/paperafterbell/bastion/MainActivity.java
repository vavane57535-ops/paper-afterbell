package com.paperafterbell.bastion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.graphics.Insets;
import android.media.AudioManager;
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
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Collections;

/** Paper Bastion en plein écran : le jeu web, embarqué dans l'application, affiché par une WebView. */
public final class MainActivity extends Activity {
    // Domaine réservé par Google à cet usage. Rien n'y est téléchargé : les fichiers viennent de l'APK.
    private static final String HOTE = "appassets.androidplatform.net";
    private static final String DEBUT = "https://" + HOTE + "/index.html";
    private static final int ENCRE = 0xFF1B1530;

    private FrameLayout racine;
    private WebView web;
    private int plantages;
    private long dernier;

    @Override
    protected void onCreate(Bundle etat) {
        super.onCreate(etat);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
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
        web = new WebView(this);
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
        web.addJavascriptInterface(new Pont(), "PBApp");
        web.setWebViewClient(new Client());
        racine.addView(web, new FrameLayout.LayoutParams(FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        web.loadUrl(DEBUT);
        final WebView celle = web;
        racine.postDelayed(() -> verifie(celle), 12000);
    }

    /** Un moteur web trop ancien laisserait un écran vide : on le dit plutôt que de ne rien afficher. */
    private void verifie(WebView v) {
        if (v != web || isFinishing()) return;
        v.evaluateJavascript("window.__pb ? 1 : document.readyState === 'complete' ? 0 : 2", r -> {
            if ("0".equals(r)) panne(); // page entièrement chargée, mais le jeu n'a pas pu s'exécuter
            else if (!"1".equals(r)) racine.postDelayed(() -> verifie(v), 5000); // téléphone lent : on patiente
        });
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
        return "application/octet-stream";
    }

    /** Ce que le jeu peut demander au téléphone. */
    private final class Pont {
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
        web.evaluateJavascript("window.__pbRetour ? __pbRetour() : false", r -> {
            if (!"true".equals(r)) moveTaskToBack(true);
        });
    }

    @Override
    protected void onPause() {
        if (web != null) web.onPause(); // le code continue de tourner, donc la partie en ligne tient le plus longtemps possible
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
    }

    @Override
    public void onWindowFocusChanged(boolean actif) {
        super.onWindowFocusChanged(actif);
        if (actif) pleinEcran();
    }

    @Override
    protected void onDestroy() {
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
