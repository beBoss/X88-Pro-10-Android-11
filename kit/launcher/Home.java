package local.dusk.community;

import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.net.*;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.widget.Toast;
import java.io.*;
import java.text.SimpleDateFormat;
import java.util.*;
import java.util.concurrent.TimeUnit;

public class Home extends Activity {
    static final String STORE="com.android.vending", VIDEO="com.google.android.youtube.tv";
    static final int HOME=0, APPS=1, CLOSE=2, INFO=3, OPTIONS=4, CONFIRM=5;
    static final int WHITE=0xfff8fbff, MUTED=0xffc1cee2, INK=0xff10192c, PEACH=0xffffbb8b;
    final ArrayList<String> apps=new ArrayList<>(), closable=new ArrayList<>();
    final HashMap<String,String> names=new HashMap<>();
    final HashMap<String,Drawable> icons=new HashMap<>();
    final Handler handler=new Handler(Looper.getMainLooper());
    final String[] actions={"All apps","Close app","Device","Settings"};
    PackageManager pm;
    Screen screen;
    int page,focus,backPage,backIndex;
    String selected;
    final HashSet<String> running=new HashSet<>();
    int generation=0;
    String favorite(){
        String pin=getSharedPreferences("home",0).getString("pin","");
        if(names.containsKey(pin))return pin;
        return names.containsKey(VIDEO)?VIDEO:"com.android.tv.settings";
    }
    void checkRunning(){
        int version=++generation;
        new Thread(()->{
            HashSet<String> snapshot=new HashSet<>();
            try{
                java.lang.Process cmd=new ProcessBuilder("/system/xbin/su","0","ps","-A","-o","NAME").start();
                try(BufferedReader r=new BufferedReader(new InputStreamReader(cmd.getInputStream()))){
                    String line;
                    while((line=r.readLine())!=null)snapshot.add(line.trim().split(":")[0]);
                }
                if(cmd.waitFor()!=0)return;
                handler.post(()->{
                    if(page!=CLOSE||version!=generation)return;
                    running.clear();running.addAll(snapshot);screen.invalidate();
                });
            }catch(Exception ignored){}
        }).start();
    }
    boolean pinnable(){return !STORE.equals(selected);}
    
    boolean held,busy;

    final Runnable tick=new Runnable(){ public void run(){
        screen.invalidate();handler.postDelayed(this,60100-System.currentTimeMillis()%60000);
    }};
    public void onCreate(Bundle b) {
        super.onCreate(b); pm=getPackageManager();
        screen=new Screen(); setContentView(screen);
    }
    void full(){getWindow().getDecorView().setSystemUiVisibility(5894);}
    public void onWindowFocusChanged(boolean has){super.onWindowFocusChanged(has);if(has)full();}
    final BroadcastReceiver unlocked=new BroadcastReceiver(){
        public void onReceive(Context context,Intent i){refresh();screen.invalidate();}
    };
    protected void onStart(){
        super.onStart();registerReceiver(unlocked,new IntentFilter(Intent.ACTION_USER_UNLOCKED));
    }
    protected void onStop(){
        unregisterReceiver(unlocked);icons.clear();super.onStop();
    }
    protected void onResume(){super.onResume(); full(); refresh(); held=false;handler.removeCallbacks(tick);tick.run();}
    protected void onPause(){handler.removeCallbacks(tick);super.onPause();}
    protected void onNewIntent(Intent i){super.onNewIntent(i);show(HOME,0);}
    void refresh(){
        apps.clear();names.clear();closable.clear();icons.clear();
        for(String cat:new String[]{Intent.CATEGORY_LAUNCHER,Intent.CATEGORY_LEANBACK_LAUNCHER}){
            for(ResolveInfo r:pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(cat),0)){
                ApplicationInfo a=r.activityInfo.applicationInfo;String p=a.packageName;
                if(p.equals(getPackageName())||p.equals("com.smartbox.launcher")||names.containsKey(p))continue;
                apps.add(p);names.put(p,p.equals("com.ES.FileExplorer")?"ES File Explorer":r.loadLabel(pm).toString());
                if(a.uid>=10000 && (a.flags&ApplicationInfo.FLAG_SYSTEM)==0 && p.matches("[a-zA-Z0-9_.]+"))closable.add(p);
            }
        }
        Comparator<String> sort=(a,b)->Integer.compare(rank(a),rank(b))!=0?Integer.compare(rank(a),rank(b)):names.get(a).compareToIgnoreCase(names.get(b));
        Collections.sort(apps,sort);Collections.sort(closable,sort);
        if(page>INFO&&!names.containsKey(selected))show(HOME,0);
        focus=Math.min(focus,Math.max(0,count()-1));
    }
    int rank(String p){return p.equals(STORE)?0:p.equals(VIDEO)?1:2;}
    String label(String p){return names.containsKey(p)?names.get(p):p;}
    void show(int p,int i){if(p==CLOSE&&page!=CLOSE){running.clear();checkRunning();}page=p;focus=Math.max(0,Math.min(i,count()-1));screen.invalidate();}
    ArrayList<String> list(){return page==CLOSE?closable:apps;}
    int count(){return page==HOME?6:page==APPS||page==CLOSE?list().size():page==OPTIONS?2+(pinnable()?1:0)+(closable.contains(selected)?1:0):page==CONFIRM?2:1;}
    void toast(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
    void open(Intent i){try{startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));}catch(Exception e){toast("App unavailable");}}
    void launch(String p){
        Intent i=pm.getLeanbackLaunchIntentForPackage(p);
        if(i==null)i=pm.getLaunchIntentForPackage(p);
        if(i==null){open(new Intent(Intent.ACTION_VIEW,Uri.parse("market://details?id="+p)).setPackage("com.android.vending"));return;}
        
        open(i);
    }
    void detail(String p){open(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+p)));}
    void options(String p,boolean close){
        if(!names.containsKey(p)){launch(p);return;}
        selected=p;backPage=page;backIndex=focus;show(close?CONFIRM:OPTIONS,0);
    }
    void closeApp(){
        final String p=selected;
        if(!closable.contains(p)||busy)return;
        busy=true;
        new Thread(()->{
            boolean ok=false;
            try{
                ProcessBuilder pb=new ProcessBuilder("/system/xbin/su","0","am","force-stop","--user","0",p);
                java.lang.Process proc=pb.redirectErrorStream(true).start();
                if(proc.waitFor(5,TimeUnit.SECONDS)){
                    try(BufferedReader r=new BufferedReader(new InputStreamReader(proc.getInputStream()))){
                        ok=proc.exitValue()==0 && r.readLine()==null;
                    }
                }else proc.destroy();
            }catch(Exception ignored){}
            final boolean done=ok;
            handler.post(()->{
                busy=false;
                if(isFinishing()||isDestroyed())return;
                if(p.equals(selected)&&page==CONFIRM)show(backPage,backIndex);
                if(done){toast("Closed "+label(p));if(page==CLOSE){running.remove(p);screen.invalidate();}}
                else if(hasWindowFocus()){toast("Select Force stop in App info");detail(p);}
            });
        }).start();
    }
    void activate(boolean hold){
        if(busy)return;
        if(page==HOME){
            if(focus<2){String p=focus==0?STORE:favorite();if(hold)options(p,false);else launch(p);}
            else if(focus==2)show(APPS,0);
            else if(focus==3)show(CLOSE,0);
            else if(focus==4)show(INFO,0);
            else open(new Intent(Settings.ACTION_SETTINGS));
        }else if(page==APPS||page==CLOSE){
            if(focus>=list().size())return;
            String p=list().get(focus);
            if(page==CLOSE||hold)options(p,page==CLOSE);else launch(p);
        }else if(page==INFO)show(HOME,4);
        else if(page==OPTIONS){
            if(focus==0)launch(selected);else if(focus==1)detail(selected);
            else if(focus==2&&pinnable()){
                getSharedPreferences("home",0).edit().putString("pin",selected).apply();show(HOME,1);
            }else show(CONFIRM,0);
        }else if(focus==0)show(backPage,backIndex);else closeApp();
    }
    public void onBackPressed(){
        if(page==CONFIRM||page==OPTIONS)show(backPage,backIndex);
        else show(HOME,page==APPS?2:page==CLOSE?3:page==INFO?4:0);
    }
    void move(int dx,int dy){
        int n=focus;
        if(page==HOME){
            if(dy>0&&focus<2)n=focus*2+2;
            if(dy<0&&focus>=2)n=(focus-2)/2;
            if(dx!=0)n=Math.min(focus<2?1:5,Math.max(focus<2?0:2,focus+dx));
        }else if(page==APPS||page==CLOSE){
            n=focus+dx+dy*3;
            if(n>=count() && dy>0)n=count()-1;
        }else n+=dx+dy;
        if(n>=0&&n<count())show(page,n);
    }
    boolean ok(int k){return k==23||k==66||k==160||k==96;}
    public boolean onKeyDown(int k,KeyEvent e){
        if(ok(k)){
            if(e.getRepeatCount()==0)held=false;
            if(!held && (e.isLongPress()||e.getEventTime()-e.getDownTime()>550)){
                held=true;if(page==APPS||(page==HOME&&focus<2))activate(true);
            }return true;
        }
        switch(k){
            case 19:move(0,-1);break;case 20:move(0,1);break;
            case 21:move(-1,0);break;case 22:move(1,0);break;
            case 82:if(e.getRepeatCount()==0)show(page==CLOSE?HOME:CLOSE,0);break;
            case 92:case 93:
                if(page==HOME)show(APPS,0);else if(page==APPS||page==CLOSE)show(page,focus+(k==92?-9:9));break;
            case 67:case 112:
                if(e.getRepeatCount()==0 && (page==HOME||page==APPS||page==CLOSE)){
                    String p=page==HOME?(focus==0?STORE:focus==1?favorite():""):focus<list().size()?list().get(focus):"";
                    if(closable.contains(p))options(p,true);
                }break;
            default:return super.onKeyDown(k,e);
        }return true;
    }
    public boolean onKeyUp(int k,KeyEvent e){if(ok(k)){if(!held&&!e.isCanceled())activate(false);held=false;return true;}return super.onKeyUp(k,e);}
    String network(){
        NetworkInfo n=((ConnectivityManager)getSystemService(CONNECTIVITY_SERVICE)).getActiveNetworkInfo();
        return n==null||!n.isConnected()?"Offline":n.getType()==9?"Ethernet":n.getType()==1?"Wi-Fi":n.getTypeName();
    }
    class Screen extends View {
        Paint p=new Paint(3);
        Canvas c;
        Typeface medium=Typeface.create("sans-serif-medium",0),thin=Typeface.create("sans-serif-light",0);
        ArrayList<RectF> hits=new ArrayList<>();
        Screen(){super(Home.this);setFocusable(true);}
        void box(float x,float y,float w,float h,float r,int color){p.setColor(color);c.drawRoundRect(x,y,x+w,y+h,r,r,p);}
        void txt(String s,float x,float y,float size,int color,Typeface f){
            p.setColor(color);p.setTypeface(f);p.setTextSize(size);c.drawText(s,x,y,p);
        }
        void line(float x,float y,float a,float b,int col,float sw){p.setColor(col);p.setStrokeWidth(sw);p.setStrokeCap(Paint.Cap.ROUND);c.drawLine(x,y,a,b,p);}
        void dot(float x,float y,float r,int col){p.setColor(col);c.drawCircle(x,y,r,p);}
        void ring(float x,float y,float r,int col){p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2.2f);dot(x,y,r,col);p.setStyle(Paint.Style.FILL);}
        void icon(int i,int x,int y,int col){
            if(i==0){for(int j=0;j<4;j++)box(x-11+j%2*13,y-11+j/2*13,9,9,2,col);}
            if(i==1){ring(x,y,12,col);line(x-4,y-4,x+4,y+4,col,2);line(x+4,y-4,x-4,y+4,col,2);}
            if(i==2){p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2.2f);box(x-13,y-10,26,17,3,col);p.setStyle(Paint.Style.FILL);line(x-6,y+11,x+6,y+11,col,2);}
            if(i==3){ring(x,y,9,col);ring(x,y,3,col);for(int a=0;a<360;a+=45){c.save();c.rotate(a,x,y);line(x,y-10,x,y-12,col,3);c.restore();}}
        }
        void tile(int i,int x,int y,int w,int h){
            boolean on=i==focus;hits.add(new RectF(x,y,x+w,y+h));
            if(on){box(x-5,y-5,w+10,h+10,24,PEACH);box(x-2,y-2,w+4,h+4,21,INK);}
            box(x,y,w,h,19,on?WHITE:0xeb1b263f);
        }
        void art(String pkg,int x,int y,int n){
            if(!icons.containsKey(pkg))try{icons.put(pkg,pm.getApplicationIcon(pkg));}catch(Exception ignored){}
            Drawable d=icons.get(pkg);
            if(d!=null){d.setBounds(x,y,x+n,y+n);d.draw(c);}
            else {box(x,y,n,n,n*.24f,0xff3456c9);txt(pkg.equals(STORE)?"GET":"APP",x+n*.12f,y+n*.61f,n*.32f,WHITE,medium);}
        }
        void home(){
            Calendar a=Calendar.getInstance();Date now=a.getTime();
            txt(new SimpleDateFormat("HH:mm",Locale.getDefault()).format(now),72,249,110,WHITE,thin);
            txt(new SimpleDateFormat("EEEE, d MMMM",Locale.getDefault()).format(now),79,292,26,WHITE,Typeface.DEFAULT);
            for(int i=0;i<2;i++){
                String app=i==0?STORE:favorite();int x=78+572*i;int col=i==focus?INK:WHITE;
                tile(i,x,379,552,124);art(app,x+26,405,72);
                String title=label(app);if(title.length()>20)title=title.substring(0,19)+"…";
                txt(title,x+121,434,title.length()>16?25:31,col,medium);
                txt(i==0?"Find apps":"Favourite",x+122,468,19,i==focus?0xff47556e:MUTED,Typeface.DEFAULT);
                line(x+501,441,x+521,441,col,2.5f);line(x+513,433,x+521,441,col,2.5f);line(x+513,449,x+521,441,col,2.5f);
            }
            for(int i=0;i<4;i++){
                int x=78+286*i,col=focus==i+2?INK:WHITE;
                tile(i+2,x,529,266,78);icon(i,x+40,568,col);txt(actions[i],x+71,576,22,col,medium);
            }
            txt("Hold OK for app options",79,666,18,MUTED,Typeface.DEFAULT);
            txt("Menu   /   Close app",1030,666,18,MUTED,Typeface.DEFAULT);
        }
        void button(int i,String s,int x,int y,int w){
            tile(i,x,y,w,76);txt(s,x+27,y+46,22,i==focus?INK:WHITE,medium);
        }
        String fmt(long v){return String.format(Locale.getDefault(),"%.1f GB",v/1073741824.0);}
        void sub(){
            String title=page==APPS?"All apps":page==CLOSE?"Close app":page==INFO?"Device":page==CONFIRM?"Close this app?":label(selected);
            txt(title,78,173,48,WHITE,medium);
            if(page==APPS||page==CLOSE){
                txt(page==APPS?"OK opens an app. Hold OK for options.":"Green dots show running processes. Select an app to stop it.",80,216,21,MUTED,Typeface.DEFAULT);
                int start=focus/9*9;
                for(int i=start;i<Math.min(start+9,count());i++){
                    int x=78+i%3*381,y=255+(i-start)/3*121;
                    tile(i,x,y,362,101);String pkg=list().get(i);
                    art(pkg,x+20,y+23,55);if(page==CLOSE&&running.contains(pkg)){dot(x+67,y+72,10,INK);dot(x+67,y+72,7,0xff6df4c3);}String name=label(pkg);
                    p.setTypeface(medium);p.setTextSize(21);
                    int cut=p.breakText(name,true,242,null);
                    txt(cut<name.length()?name.substring(0,Math.max(1,cut-1))+"…":name,x+92,y+58,21,i==focus?INK:WHITE,medium);
                }
                txt("Page "+(focus/9+1)+" of "+Math.max(1,(count()+8)/9)+"    /    PAGE ±",990,666,19,MUTED,medium);
            }else if(page==INFO){
                ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();
                ((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(m);
                StatFs s=new StatFs(Environment.getDataDirectory().getAbsolutePath());
                String[] keys={"System","Network","Memory available","Storage available","Local time"};
                String[] vals={"X88 Pro 10    /    Android "+Build.VERSION.RELEASE,network(),fmt(m.availMem)+" of "+fmt(m.totalMem),fmt(s.getAvailableBytes()),new SimpleDateFormat("HH:mm  ·  d MMM yyyy",Locale.getDefault()).format(new Date())};
                for(int i=0;i<5;i++){int y=245+i*57;txt(keys[i],79,y,22,MUTED,Typeface.DEFAULT);txt(vals[i],442,y,23,WHITE,medium);line(80,y+16,1200,y+16,0x334a6184,1);}
                button(0,"Done",78,540,252);
            }else if(page==CONFIRM){
                txt(label(selected),79,264,34,WHITE,medium);
                txt("Playback and background work will stop. Unsaved changes may be lost.",79,319,23,MUTED,Typeface.DEFAULT);
                button(0,"Cancel",78,399,262);button(1,"Close app",365,399,262);
            }else{
                button(0,"Open",78,284,264);button(1,"App info",366,284,264);
                if(pinnable())button(2,"Pin on Home",654,284,264);if(closable.contains(selected))button(count()-1,"Close app",78+288*(count()-1),284,264);
            }
            txt("Back   /   Return",79,666,19,MUTED,Typeface.DEFAULT);
        }
        protected void onDraw(Canvas canvas){
            c=canvas;c.save();c.scale(getWidth()/1280f,getHeight()/720f);hits.clear();
            c.drawColor(INK);
            if(page==HOME){
                p.setStyle(Paint.Style.FILL);
                p.setShader(new LinearGradient(90,0,980,560,new int[]{0xff13203e,0xff414582,0xffbe7691,0xffffb683},null,Shader.TileMode.CLAMP));
                c.drawRect(0,0,1280,720,p);p.setShader(null);
                p.setColor(0xffffd49e);c.drawCircle(965,223,77,p);
                for(int layer=0;layer<4;layer++){
                    Path ridge=new Path();ridge.moveTo(0,720);
                    for(int x=0;x<=1280;x+=8){
                        double t=x*.007+layer*2;
                        ridge.lineTo(x,(float)(282+layer*52+34*Math.sin(t)+13*Math.cos(2.7*t)+4*Math.sin(8*t)));
                    }
                    ridge.lineTo(1280,720);ridge.close();
                    p.setColor(new int[]{0xff86547b,0xff543f73,0xff2e3159,0xff1a2548}[layer]);c.drawPath(ridge,p);
                }
            }
            if(page!=HOME)c.drawColor(0xe3081022);
            else {
                p.setShader(new LinearGradient(0,0,0,720,new int[]{0x30071022,0x00071022,0xe8071022,0xff071022},new float[]{0,.4f,.83f,1},Shader.TileMode.CLAMP));p.setAlpha(255);c.drawRect(0,0,1280,720,p);p.setShader(null);
                p.setShader(new LinearGradient(0,0,750,0,0x8a06122b,0x0006122b,Shader.TileMode.CLAMP));c.drawRect(0,0,750,720,p);p.setShader(null);
            }
            p.setColor(PEACH);c.drawArc(79,47,115,81,180,180,true,p);line(79,69,115,69,PEACH,2);line(86,75,108,75,PEACH,2);
            p.setLetterSpacing(.14f);txt("DUSK",128,73,22,WHITE,medium);p.setLetterSpacing(0);
            String net=network();p.setTextSize(19);p.setTypeface(medium);float nx=1200-p.measureText(net);
            dot(nx-16,64,5,net.equals("Offline")?PEACH:0xff7ae6c2);txt(net,nx,71,19,WHITE,medium);
            if(page==HOME)home();else sub();
            c.restore();
        }
        public boolean onTouchEvent(MotionEvent e){
            if(e.getAction()==MotionEvent.ACTION_UP){
                float x=e.getX()*1280/getWidth(),y=e.getY()*720/getHeight();
                for(int i=0;i<hits.size();i++)if(hits.get(i).contains(x,y)){
                    focus=(page==APPS||page==CLOSE?focus/9*9:0)+i;
                    invalidate();activate(e.getEventTime()-e.getDownTime()>550);break;
                }
            }return true;
        }
    }
}
