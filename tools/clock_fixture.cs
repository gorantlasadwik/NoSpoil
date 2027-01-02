// Controlled Windows timeline. No audio output and no registry changes.
using System;
using System.Linq;
using System.Reflection;
using System.Threading;
using Windows.Media;
using Windows.Media.Playback;
using Windows.Media.Control;
class ClockTest {
    static void Require(bool value) {if(!value)throw new Exception("Clock mismatch");}
    [MTAThread] public static void Main(string[] args){
        var method=Assembly.LoadFrom("build/NoSpoilClock.exe").GetType("NoSpoilClock")
            .GetMethod("Snapshot",BindingFlags.NonPublic|BindingFlags.Static);
        var manager=GlobalSystemMediaTransportControlsSessionManager.RequestAsync().AsTask().Result;
        if(args.Length>0){
            foreach(var s in manager.GetSessions()){
                if(s.TryGetMediaPropertiesAsync().AsTask().Result.Title!="Fixture Film 2020")continue;
                Console.WriteLine("Fixture: "+s.SourceAppUserModelId+" "+s.GetPlaybackInfo().PlaybackStatus+
                    " "+s.GetTimelineProperties().Position+" "+s.GetTimelineProperties().EndTime);
            }
            return;
        }
        string title="NoSpoil controlled "+Guid.NewGuid().ToString();
        using(var player=new MediaPlayer()){
            player.CommandManager.IsEnabled=false;
            var controls=player.SystemMediaTransportControls;
            controls.IsEnabled=true;
            controls.IsPlayEnabled=true;
            controls.IsPauseEnabled=true;
            controls.DisplayUpdater.Type=MediaPlaybackType.Music;
            controls.DisplayUpdater.MusicProperties.Title=title;
            controls.DisplayUpdater.Update();
            try{
                GlobalSystemMediaTransportControlsSession session=null;
                foreach(bool playing in new[]{true,false}){
                    controls.PlaybackStatus=playing?MediaPlaybackStatus.Playing:MediaPlaybackStatus.Paused;
                    controls.PlaybackRate=playing?1.5:1;
                    controls.UpdateTimelineProperties(new SystemMediaTransportControlsTimelineProperties{
                        StartTime=TimeSpan.Zero,MinSeekTime=TimeSpan.Zero,MaxSeekTime=TimeSpan.FromSeconds(120),
                        EndTime=TimeSpan.FromSeconds(120),Position=TimeSpan.FromSeconds(playing?10:72)});
                    for(int i=0;i<16;i++){
                        Thread.Sleep(180);
                        session=manager.GetSessions().FirstOrDefault(s=>s.TryGetMediaPropertiesAsync().AsTask().Result.Title==title);
                        if(session!=null && session.GetTimelineProperties().Position.TotalSeconds==(playing?10:72))break;
                    }
                    if(session==null)throw new Exception("No fixture session");
                    var data=method.Invoke(null,new object[]{session});
                    var type=data.GetType();
                    string state=(string)type.GetProperty("state").GetValue(data);
                    Require(state==(playing?"playing":"paused"));
                    double at=(double)type.GetProperty("at").GetValue(data);
                    Require(playing?(at>=10&&at<17):at==72);
                    Require((double)type.GetProperty("rate").GetValue(data)==(playing?1.5:1));
                    Console.WriteLine("PASS Windows native timeline "+state+" and rate");
                }
            } finally{controls.IsEnabled=false;}
        }
    }
}
