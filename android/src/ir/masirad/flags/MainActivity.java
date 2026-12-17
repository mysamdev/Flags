package ir.masirad.flags;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowInsets;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.util.*;

public final class MainActivity extends Activity {
    private static final String HOST="appassets.androidplatform.net";
    private WebView web;
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        web=new WebView(this);
        web.setBackgroundColor(0xffedf3f7);
        web.setOnApplyWindowInsetsListener((v,insets)->{
            if(android.os.Build.VERSION.SDK_INT>=30){
                android.graphics.Insets b=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                v.setPadding(b.left,b.top,b.right,b.bottom);
            }else v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
            return insets;
        });
        setContentView(web);web.requestApplyInsets();
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings s=web.getSettings();
        s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);s.setAllowContentAccess(false);
        s.setAllowFileAccessFromFileURLs(false);s.setAllowUniversalAccessFromFileURLs(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setBlockNetworkLoads(true);s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient(){
            @Override public WebResourceResponse shouldInterceptRequest(WebView view,WebResourceRequest request){
                Uri u=request.getUrl();if(!local(u)||!"GET".equals(request.getMethod()))return missing();
                String path=u.getPath();
                if(path==null||"/".equals(path))path="/index.html";
                if("/api/countries".equals(path))path="/countries.json";
                if("/api/config".equals(path))path="/config.json";
                if(!path.matches("/(index\\.html|game\\.js|theme\\.js|shell-android\\.js|about\\.js|home\\.js|atlas-history\\.js|atlas\\.js|atlas-practice\\.js|atlas-profile\\.js|atlas-tv\\.js|atlas-review\\.js|atlas-navigation\\.js|progress\\.js|flag-variants\\.js|geography\\.js|atlas-art\\.js|geography-data\\.json|globe\\.js|d3-array\\.min\\.js|d3-geo\\.min\\.js|globe-data\\.json|globe-licenses\\.json|build-info\\.json|style\\.css|icon\\.svg|countries\\.json|config\\.json|flags/[A-Z]{2}(?:-[0-9]{4})?\\.svg)"))return missing();
                try{
                    InputStream stream=getAssets().open("game"+path);
                    String type=path.endsWith(".html")?"text/html":path.endsWith(".js")?"application/javascript":path.endsWith(".css")?"text/css":path.endsWith(".svg")?"image/svg+xml":"application/json";
                    Map<String,String> headers=new HashMap<>();
                    headers.put("X-Content-Type-Options","nosniff");
                    headers.put("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'");
                    return new WebResourceResponse(type,"UTF-8",200,"OK",headers,stream);
                }catch(Exception e){return missing();}
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest request){
                Uri u=request.getUrl();if(local(u))return !"/".equals(u.getPath())&&!"/index.html".equals(u.getPath());
                if(request.isForMainFrame()&&request.hasGesture()&&"https".equals(u.getScheme())&&("github.com".equals(u.getHost())||"www.wikidata.org".equals(u.getHost())||"flags.masirad.ir".equals(u.getHost())||"masirad.ir".equals(u.getHost()))){
                    try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception e){Toast.makeText(MainActivity.this,"مرورگر در دسترس نیست",Toast.LENGTH_SHORT).show();}
                }return true;
            }
        });
        web.loadUrl("https://"+HOST+"/");
    }
    private static boolean local(Uri u){return "https".equals(u.getScheme())&&HOST.equals(u.getHost())&&u.getPort()==-1;}
    private static WebResourceResponse missing(){return new WebResourceResponse("text/plain","UTF-8",404,"Not Found",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
    @Override public void onBackPressed(){web.evaluateJavascript("(function(){var d=document.getElementById('about-dialog');if(d&&d.open){d.close();return true;}return typeof window.flagsAtlasBack==='function'&&window.flagsAtlasBack();})()", result->{if(!"true".equals(result)){if(web.canGoBack())web.goBack();else MainActivity.super.onBackPressed();}});}
    @Override protected void onDestroy(){web.destroy();super.onDestroy();}
}