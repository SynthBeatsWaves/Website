package app.synthbeatswaves.player;
import android.app.*;
import android.content.*;
import android.content.res.AssetFileDescriptor;
import android.graphics.Insets;
import android.media.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import org.json.*;

public final class Player extends Activity {
    WebView ui;
    final Handler handler=new Handler(Looper.getMainLooper());
    MediaPlayer player;
    AudioManager audio;
    AudioFocusRequest focus;
    JSONArray tracks;
    String export;
    boolean prepared;
    final Runnable clock=new Runnable(){
        public void run(){
            if(prepared && player!=null) send("tick("+player.getCurrentPosition()+","+player.isPlaying()+")");
            handler.postDelayed(this,250);
        }
    };
    void send(String js){ if(ui!=null)ui.evaluateJavascript(js,null); }
    void status(String text){send("report("+JSONObject.quote(text)+")");}
    void release(){
        prepared=false;
        if(player!=null){player.release();player=null;}
        audio.abandonAudioFocusRequest(focus);
    }
    void resumeAudio(){
        if(prepared && audio.requestAudioFocus(focus)==AudioManager.AUDIOFOCUS_REQUEST_GRANTED)player.start();
        else status("Audio is busy. Try again.");
    }
    void load(JSONObject item,boolean stream)throws Exception{
        release();
        String file=item.getString("file");
        MediaPlayer p=player=new MediaPlayer();
        p.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
        p.setOnPreparedListener(x->{if(x==player){prepared=true;resumeAudio();}});
        p.setOnCompletionListener(x->{if(x==player)send("ended()");});
        p.setOnErrorListener((x,a,b)->{if(x==player){release();status("Playback failed. Try the included offline copy.");}return true;});
        if(stream)p.setDataSource("https://synthbeatswaves.netlify.app/"+file);
        else try(AssetFileDescriptor f=getAssets().openFd(file)){
            p.setDataSource(f.getFileDescriptor(),f.getStartOffset(),f.getLength());
        }
        p.prepareAsync();
    }
    public final class Bridge {
        @JavascriptInterface public void command(String op,int index,String arg){
            runOnUiThread(()->{
                if(ui==null)return;
                try{
                    JSONObject item=tracks.getJSONObject(index);
                    switch(op){
                        case "local": case "stream": load(item,op.equals("stream"));break;
                        case "pause":if(prepared){player.pause();audio.abandonAudioFocusRequest(focus);}break;
                        case "resume":resumeAudio();break;
                        case "seek":if(prepared)player.seekTo(Integer.parseInt(arg));break;
                        case "link":
                            Uri url=Uri.parse(arg);
                            if("https".equals(url.getScheme()))startActivity(new Intent(Intent.ACTION_VIEW,url));
                            break;
                        case "export":
                            export=item.getString("file");
                            Intent save=new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                                .setType(export.endsWith(".mp3")?"audio/mpeg":"audio/mp4")
                                .putExtra(Intent.EXTRA_TITLE,"XALPHYN - "+item.getString("title")+export.substring(export.lastIndexOf('.')));
                            startActivityForResult(save,5);break;
                    }
                }catch(Exception e){status("Could not complete that action. Please retry.");}
            });
        }
    }
    @Override protected void onActivityResult(int code,int result,Intent data){
        super.onActivityResult(code,result,data);
        if(code!=5||result!=RESULT_OK||data==null||export==null)return;
        String file=export;
        new Thread(()->{
            try(InputStream in=getAssets().open(file); OutputStream out=getContentResolver().openOutputStream(data.getData())){
                byte[] buffer=new byte[32768]; int n;
                while((n=in.read(buffer))!=-1)out.write(buffer,0,n);
                out.flush();
                runOnUiThread(()->status("Audio exported."));
            }catch(Exception ex){runOnUiThread(()->status("Export failed. Check device storage."));}
        }).start();
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        try(InputStream in=getAssets().open("tracks.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[8192];int n;
            while((n=in.read(b))!=-1)out.write(b,0,n);
            tracks=new JSONArray(out.toString("UTF-8"));
        }catch(Exception ex){throw new IllegalStateException(ex);}
        audio=(AudioManager)getSystemService(AUDIO_SERVICE);
        focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setOnAudioFocusChangeListener(
            change->{if(change<0 && prepared && player.isPlaying())player.pause();}).build();
        ui=new WebView(this);ui.setBackgroundColor(0xff080817);
        android.widget.FrameLayout viewport=new android.widget.FrameLayout(this);
        viewport.setBackgroundColor(0xff080817);
        viewport.addView(ui,new android.widget.FrameLayout.LayoutParams(-1,-1));
        if(Build.VERSION.SDK_INT>=35)viewport.setOnApplyWindowInsetsListener((v,i)->{
            Insets bars=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            v.setPadding(bars.left,bars.top,bars.right,bars.bottom);return WindowInsets.CONSUMED;
        });
        ui.getSettings().setJavaScriptEnabled(true);
        ui.getSettings().setDomStorageEnabled(true);
        ui.getSettings().setAllowFileAccess(false);
        ui.getSettings().setAllowContentAccess(false);
        ui.getSettings().setBlockNetworkLoads(true);
        ui.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest request){return true;}
        });
        ui.addJavascriptInterface(new Bridge(),"SBW");
        setContentView(viewport);
        ui.loadUrl("file:///android_asset/index.html");
        handler.post(clock);
    }
    @Override public void onBackPressed(){ui.evaluateJavascript("back()",value->{if(!"true".equals(value))moveTaskToBack(true);});}
    @Override protected void onDestroy(){
        handler.removeCallbacksAndMessages(null);release();ui.destroy();ui=null;super.onDestroy();
    }
}
