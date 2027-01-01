using System;
using System.IO;
using System.Threading;
using System.Runtime.InteropServices;
class VlcProbe {
 [UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate IntPtr Lock(IntPtr opaque,IntPtr planes);
 [UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate void Display(IntPtr opaque,IntPtr picture);
 [DllImport(dll,CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_video_set_callbacks(IntPtr p,Lock l,IntPtr u,Display d,IntPtr opaque);
 [DllImport(dll,CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_video_set_format(IntPtr p,string chroma,uint w,uint h,uint pitch);
 static IntPtr buffer=Marshal.AllocHGlobal(640*360*4);
 static Lock get=delegate(IntPtr o,IntPtr planes){Marshal.WriteIntPtr(planes,buffer);return IntPtr.Zero;};
 static int frameId;
 static byte[] last=new byte[640*360*4];
 static byte[] Snapshot(){
    lock(last){return (byte[])last.Clone();}
 }
 static int CountLight(byte[] pixels){
    int n=0;
    for(int i=640*4*180;i<pixels.Length;i+=4)
      if(pixels[i]>180 && pixels[i+1]>180 && pixels[i+2]>180)n++;
    return n;
 }
 static bool Same(byte[] a,byte[] b){
    for(int i=0;i<a.Length;i+=4)
      if(a[i]!=b[i] || a[i+1]!=b[i+1] || a[i+2]!=b[i+2])return false;
    return true;
 }
 static Display display=delegate(IntPtr o,IntPtr pic){lock(last){Marshal.Copy(buffer,last,0,last.Length);Interlocked.Increment(ref frameId);}};
 static void Frame(string name){
    lock(last){
      using(var bitmap=new System.Drawing.Bitmap(640,360,System.Drawing.Imaging.PixelFormat.Format32bppRgb)){
        var data=bitmap.LockBits(new System.Drawing.Rectangle(0,0,640,360),System.Drawing.Imaging.ImageLockMode.WriteOnly,bitmap.PixelFormat);
        Marshal.Copy(last,0,data.Scan0,last.Length);
        bitmap.UnlockBits(data);
        bitmap.Save("evidence/"+name+"-081.png",System.Drawing.Imaging.ImageFormat.Png);
      }
    }
 }

 const string dll="libvlc.dll";
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern IntPtr libvlc_new(int n,string[] args);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern IntPtr libvlc_media_new_location(IntPtr v,string uri);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern IntPtr libvlc_media_player_new_from_media(IntPtr m);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern int libvlc_media_player_play(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern int libvlc_media_player_add_slave(IntPtr p,int type,string uri,byte select);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern int libvlc_video_get_spu(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern int libvlc_video_set_spu(IntPtr p,int id);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern int libvlc_media_player_set_rate(IntPtr p,float rate);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_media_player_set_time(IntPtr p,long ms);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern long libvlc_media_player_get_time(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_media_player_set_pause(IntPtr p,int pause);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_media_player_stop(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_media_player_release(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_media_release(IntPtr p);
 [DllImport(dll, CallingConvention=CallingConvention.Cdecl)] static extern void libvlc_release(IntPtr p);
 static string UriOf(string path){return new Uri(Path.GetFullPath(path)).AbsoluteUri;}
 static int Add(IntPtr p,string path){
    int rc=libvlc_media_player_add_slave(p,0,UriOf(path),1);
    Thread.Sleep(600);
    int id=libvlc_video_get_spu(p);
    Console.WriteLine("add={0} selected={1}",rc,id);
    return rc==0?id:-1;
 }
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode)] static extern bool SetDllDirectory(string path);
 static int Main(string[] a){
    if(!SetDllDirectory(Path.GetDirectoryName(Environment.GetEnvironmentVariable("VLC_PLUGIN_PATH"))))return 7;
    string[] opts={"--avcodec-hw=none","--aout=dummy","--no-sub-autodetect-file","--no-video-title-show","--no-media-library","--ignore-config","--no-osd","--verbose=2"};
    var v=libvlc_new(opts.Length,opts); if(v==IntPtr.Zero)return 3;
    var m=libvlc_media_new_location(v,UriOf(a[0]));
    var p=libvlc_media_player_new_from_media(m);
    try{
      libvlc_video_set_callbacks(p,get,IntPtr.Zero,display,IntPtr.Zero);libvlc_video_set_format(p,"RV32",640,360,2560);
      if(libvlc_media_player_play(p)!=0)return 4;
      for(int i=0;i<100 && libvlc_media_player_get_time(p)<300;i++)Thread.Sleep(100);
      Console.WriteLine("initial_ms={0}",libvlc_media_player_get_time(p));
      int original=Add(p,a[1]);
      libvlc_media_player_set_time(p,12500);Thread.Sleep(500);
      byte[] reference=Snapshot();Frame("vlc-reference");
      libvlc_media_player_set_time(p,1000);Thread.Sleep(400);
      int changed=Add(p,a[2]);
      int rate=libvlc_media_player_set_rate(p,1.25f);
      libvlc_media_player_set_time(p,15100);Thread.Sleep(600); Frame("vlc-answer");
      byte[] answer=Snapshot();
      long forward=libvlc_media_player_get_time(p);
      libvlc_media_player_set_pause(p,1);
      libvlc_media_player_set_time(p,12500);Thread.Sleep(450);
      Frame("vlc-setup");long back=libvlc_media_player_get_time(p);
      byte[] setup=Snapshot();
      var timer=System.Diagnostics.Stopwatch.StartNew();
      int restore=libvlc_video_set_spu(p,original);
      while(libvlc_video_get_spu(p)!=original && timer.ElapsedMilliseconds<1000)Thread.Sleep(10);
      libvlc_media_player_set_time(p,back);
      while(!Same(reference,Snapshot()) && timer.ElapsedMilliseconds<2000)Thread.Sleep(15);
      long elapsed=timer.ElapsedMilliseconds;
      byte[] paused=Snapshot();Frame("vlc-paused-restore");
      long restoredTime=libvlc_media_player_get_time(p);
      // Compare the same resumed image that we report. The former probe
      // captured separate frames for the log and the assertion.
      int startFrame=Interlocked.CompareExchange(ref frameId,0,0);
      libvlc_media_player_set_pause(p,0);
      // LibVLC 3 can discard the active subtitle on leaving paused preroll.
      // Reassert the saved position once, only during this user resume.
      // Both the paused and two advancing frames still have to match.
      libvlc_media_player_set_time(p,back);
      Thread.Sleep(550);
      byte[] resumed=Snapshot();
      long atResume=libvlc_media_player_get_time(p);
      int delivered=Interlocked.CompareExchange(ref frameId,0,0)-startFrame;
      Frame("vlc-restored");
      Thread.Sleep(350);
      byte[] later=Snapshot();
      int current=libvlc_video_get_spu(p);
      long laterTime=libvlc_media_player_get_time(p);
      Console.WriteLine("resume_position={0} delivered_frames={1} pixels={2} later_position={3} later_matches={4}",atResume,delivered,CountLight(resumed),laterTime,Same(reference,later));
      Console.WriteLine("pixels original={0} setup={1} answer={2} paused={3} match_paused={4} position={5} elapsed_ms={6} match_resumed={7}",CountLight(reference),CountLight(setup),CountLight(answer),CountLight(paused),Same(reference,paused),restoredTime,elapsed,Same(reference,resumed));
      if(CountLight(answer)<20||CountLight(setup)<20||CountLight(reference)<20||Same(setup,reference)||Same(answer,setup)||Same(answer,reference)||!Same(reference,resumed)||!Same(reference,later)||delivered<1||laterTime<=restoredTime||!Same(reference,paused)||Math.Abs(restoredTime-back)>40)return 8;
      Console.WriteLine("rate_rc={0} forward={1} paused_back={2} restore_rc={3} final={4}",rate,forward,back,restore,current);
      return original>=0 && original!=changed && changed>=0 && current==original && restore==0 && rate==0 && forward>=15100 && back<forward && back>=12000?0:1;
    }finally{libvlc_media_player_stop(p);libvlc_media_player_release(p);libvlc_media_release(m);libvlc_release(v);}
 }
}



