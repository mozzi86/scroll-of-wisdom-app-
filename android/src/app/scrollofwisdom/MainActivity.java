package app.scrollofwisdom;

import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.os.Build;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Shows the bundled reader page full-window. The page itself is assets/index.html. */
public class MainActivity extends Activity {
    private WebView web;
    private boolean fullscreen;
    private boolean pageReady;
    private String handedText;   // text received from another app, read as soon as the page is ready

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        // The reader is watched, not touched, so the screen must not time out mid-text.
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web = new WebView(this);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true); // remembers speed, colours, language and position
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                if (r.getUrl().toString().startsWith("file:///android_asset/")) return false;
                startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl()));
                return true;
            }

            @Override
            public void onPageFinished(WebView v, String url) {
                pageReady = true;
                readHandedText();
            }
        });
        web.addJavascriptInterface(new Bridge(), "Android");
        setContentView(web);
        handedText = textFrom(getIntent());
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        handedText = textFrom(intent);
        readHandedText();
    }

    /** Selected text (PROCESS_TEXT) or shared text (SEND) from another app, or null. */
    private static String textFrom(Intent intent) {
        if (intent == null || intent.getAction() == null) return null;
        CharSequence text = null;
        if (Intent.ACTION_PROCESS_TEXT.equals(intent.getAction())) text = intent.getCharSequenceExtra(Intent.EXTRA_PROCESS_TEXT);
        else if (Intent.ACTION_SEND.equals(intent.getAction())) text = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
        return text == null || text.toString().trim().isEmpty() ? null : text.toString();
    }

    private void readHandedText() {
        if (!pageReady || handedText == null) return;
        web.evaluateJavascript("window.readExternal(" + org.json.JSONObject.quote(handedText) + ")", null);
    }

    /** Called by the page (window.Android) when its full-screen reading mode opens or closes. */
    private final class Bridge {
        @JavascriptInterface
        public void setFullscreen(final boolean on) {
            runOnUiThread(new Runnable() {
                @Override
                public void run() { applyFullscreen(on); }
            });
        }
    }

    @SuppressWarnings("deprecation")
    private void applyFullscreen(boolean on) {
        fullscreen = on;
        // Reading handed-over text is done once full screen closes: go straight back to the other app.
        if (!on && handedText != null) { finish(); return; }
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c == null) return;
            if (on) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            } else {
                c.show(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(on
                    ? View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    : View.SYSTEM_UI_FLAG_VISIBLE);
        }
    }

    @Override
    public void onBackPressed() {
        if (fullscreen) web.evaluateJavascript("window.exitFs && window.exitFs()", null);
        else if (web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
}
