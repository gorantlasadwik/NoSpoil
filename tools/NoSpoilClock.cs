// Read-only Windows media clock and opt-in local speech review. No playback commands or logs.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;
using Microsoft.Win32;
using Windows.Media.Control;
using Session = Windows.Media.Control.GlobalSystemMediaTransportControlsSession;
using Manager = Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager;

static partial class NoSpoilClock {
    const string Host = "org.nospoil.clock";
    static readonly JavaScriptSerializer Json = new JavaScriptSerializer {MaxJsonLength=4096};
    static readonly string Folder = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string Exe = System.Reflection.Assembly.GetExecutingAssembly().Location;
    static readonly string[] Providers = {"YouTube","JioHotstar","Netflix","Prime Video","ZEE5","JioCinema",
        "SonyLIV","Airtel Xstream Play","aha","hoichoi","Sun NXT","MX Player"};
    static string Manifest(string browser) {return Path.Combine(Folder, Host+"-"+browser+".json");}
    static string RegistryPath(string browser) {
        if(browser!="chrome"&&browser!="edge") throw new ArgumentException();
        return @"Software\"+(browser=="edge"?@"Microsoft\Edge":@"Google\Chrome")+@"\NativeMessagingHosts\"+Host;
    }
    static string Config(string id) {
        if(!Regex.IsMatch(id,@"\A[a-p]{32}\z")) throw new ArgumentException();
        return Json.Serialize(new {name=Host,description="NoSpoil read-only media clock",path=Exe,
            type="stdio",allowed_origins=new[]{"chrome-extension://"+id+"/"}});
    }
    static bool Registered(string browser,string id) {
        string file=Manifest(browser);
        using(var reg=Registry.CurrentUser.OpenSubKey(RegistryPath(browser)))
            return reg!=null && (string)reg.GetValue("")==file && File.Exists(file) && File.ReadAllText(file)==Config(id);
    }
    static int Setup(string action,string browser,string id) {
        string file=Manifest(browser),config=Config(id),key=RegistryPath(browser);
        if(action=="install"){
            using(var reg=Registry.CurrentUser.CreateSubKey(key)){
                if(reg.GetValue("")!=null && (string)reg.GetValue("")!=file)throw new IOException();
                if(File.Exists(file)){
                    if(File.ReadAllText(file)!=config)throw new IOException();
                } else using(var stream=new FileStream(file,FileMode.CreateNew,FileAccess.Write))
                    using(var writer=new StreamWriter(stream,new UTF8Encoding(false)))writer.Write(config);
                reg.SetValue("",file);
            }
        }else if(action=="remove" && Registered(browser,id)){
            bool empty;
            using(var reg=Registry.CurrentUser.OpenSubKey(key,true)){
                reg.DeleteValue("");
                empty=reg.ValueCount==0 && reg.SubKeyCount==0;
            }
            if(empty)Registry.CurrentUser.DeleteSubKey(key,false);
            File.Delete(file);
        }else return 2;
        Console.WriteLine(action+" complete for "+browser);
        return 0;
    }
    static string Key(string label) {
        if(String.IsNullOrWhiteSpace(label)||label.Length>300)return "";
        return Regex.Replace(label.Normalize().ToLowerInvariant(),@"[^\p{L}\p{M}\p{Nd}]","");
    }
    static bool Browser(string app,string browser) {
        string s=(app??"").ToLowerInvariant();
        return browser=="edge" ? s=="msedge"||s.StartsWith("msedge.")||s.StartsWith("microsoft.microsoftedge_") :
            s=="chrome"||s.StartsWith("chrome.")||s=="chromium"||s.StartsWith("chromium.");
    }
    static bool Matches(Session s,string browser,string title,string tab,string service){
        if(!Browser(s.SourceAppUserModelId,browser))return false;
        var metadata=s.TryGetMediaPropertiesAsync().AsTask();
        if(!metadata.Wait(800))throw new TimeoutException();
        string label=(metadata.Result.Title??"").Trim();
        string candidate=Key(label);
        if(candidate.Length<2)return false;
        if(candidate==title||candidate==tab)return true;
        // Only trim known branding. Avoid substring matches on episode names.
        if(service=="YouTube")
            label=Regex.Replace(label,@"^\(\d+\)\s*|\s+-\s+YouTube$","",RegexOptions.IgnoreCase);
        else {
            string suffix=service=="Prime Video"?"(?:Amazon )?Prime Video":
                service=="JioHotstar"?@"(?:Disney\+ |Jio ?)?Hotstar":Regex.Escape(service);
            label=Regex.Replace(label,@"\s+[|\-–—]\s*"+suffix+"$","",RegexOptions.IgnoreCase);
        }
        candidate=Key(label);
        return candidate==title||candidate==tab;
    }
    sealed class Sample {
        public string state {get;set;}
        public double at {get;set;}
        public double duration {get;set;}
        public double rate {get;set;}
    }
    static Sample Snapshot(Session s) {
        var playback=s.GetPlaybackInfo();
        var time=s.GetTimelineProperties();
        bool playing=playback.PlaybackStatus==GlobalSystemMediaTransportControlsSessionPlaybackStatus.Playing;
        if(!playing && playback.PlaybackStatus!=GlobalSystemMediaTransportControlsSessionPlaybackStatus.Paused)
            return new Sample {state="waiting"};
        double position=time.Position.TotalSeconds, duration=time.EndTime.TotalSeconds;
        double age=(DateTimeOffset.UtcNow-time.LastUpdatedTime).TotalSeconds;
        double rate=playback.PlaybackRate??1.0;
        if(!playing && rate==0)rate=1;
        if(time.StartTime!=TimeSpan.Zero || duration<=0 || duration>864000 || position<0 ||
           position>duration || age< -1 || age>864000 || !(rate>=.1 && rate<=16))
            return new Sample {state="unavailable"};
        if(playing)position+=Math.Max(0,age)*rate;
        if(position>duration)return new Sample {state="waiting"};
        return new Sample {state=playing?"playing":"paused",at=position,duration=duration,rate=rate};
    }
    static void Send(BinaryWriter output,object message){
        byte[] bytes=Encoding.UTF8.GetBytes(Json.Serialize(message));
        output.Write(bytes.Length);output.Write(bytes);output.Flush();
    }
    static int Run(string id) {
        var input=new BinaryReader(Console.OpenStandardInput());
        var output=new BinaryWriter(Console.OpenStandardOutput());
        int n=input.ReadInt32();
        if(n<2||n>4096)return 2;
        byte[] data=input.ReadBytes(n);
        if(data.Length!=n)return 2;
        var request=Json.Deserialize<Dictionary<string,string>>(new UTF8Encoding(false,true).GetString(data));
        if(!Providers.Contains(request["service"]))return 2;
        if(request.Count==3&&request["service"]=="YouTube"&&request.ContainsKey("speech")&&
           id=="llbdogkbjcpimbcifdcbbbfdcfhgmcdl"&&Registered(request["browser"],id))
            return Speech(input,output,request["speech"]);
        string caption;
        ControlReader reader=null;
        if(request.TryGetValue("controls",out caption)){
            if(request.Count!=5||String.IsNullOrWhiteSpace(caption)||caption.Length>300)return 2;
            request.Remove("controls");
            if(caption!=request["tab"]&&(request["service"]!="YouTube"||
               Regex.Replace(caption,@"^\(\d+\)\s*|\s*-\s*YouTube$","",RegexOptions.IgnoreCase).Trim()!=request["tab"]))return 2;
        }
        string browser;
        if(request.Count==4 && request.TryGetValue("browser",out browser)){
            if((browser!="edge"&&browser!="chrome")||!Registered(browser,id))return 2;
        }else if(request.Count==3){
            // Older builds omit browser. Never guess if the same extension ID
            // is registered in Chrome and Edge on this computer.
            bool edge=Registered("edge",id), chrome=Registered("chrome",id);
            if(edge==chrome)return 2;
            browser=edge?"edge":"chrome";
        }else return 2;
        string title=Key(request["title"]),tab=Key(request["tab"]);
        string service=request["service"];
        if(title.Length<2||tab.Length<2)return 2;
        if(caption!=null)reader=new ControlReader(browser,caption);
        // A closed native messaging port must stop the clock even during an OS call.
        var quit=new Thread(()=>{try{input.ReadByte();}catch{}Environment.Exit(0);});
        quit.IsBackground=true;quit.Start();
        Manager manager=null;
        try{
            var task=Manager.RequestAsync().AsTask();
            if(task.Wait(1800))manager=task.Result;
        }catch(Exception){}
        if(manager==null&&reader==null)return 3;
        Session selected=null;
        var grace=System.Diagnostics.Stopwatch.StartNew();
        bool usingControls=false;
        for(;;){
            IReadOnlyList<Session> sessions=manager==null?new Session[0]:manager.GetSessions();
            if(sessions.Count>16){Send(output,new {state="ambiguous"});return 0;}
            Session match=null;
            foreach(var s in sessions){
                if(!Matches(s,browser,title,tab,service))continue;
                if(match!=null){Send(output,new {state="ambiguous"});return 0;}
                match=s;
            }
            if(reader!=null&&selected==null&&(match==null||Snapshot(match).state=="unavailable")&&
               (usingControls||grace.ElapsedMilliseconds>=1100)){
                var state=reader.Read();
                if(state!=null){
                    usingControls=true;
                    grace.Restart();
                    Send(output,state);Thread.Sleep(250);continue;
                }
                if(usingControls&&grace.ElapsedMilliseconds>3500){
                    Send(output,new {state="unmatched"});return 0;
                }
            }
            // Media metadata can arrive after the tab title or disappear briefly
            // during buffering. Never advance subtitles from the previous sample.
            if(match==null || (selected!=null&&!Object.ReferenceEquals(selected,match))){
                if(grace.ElapsedMilliseconds>(selected==null?20000:3500)){
                    Send(output,new {state="unmatched"});return 0;
                }
                Send(output,new {state="waiting"});
                Thread.Sleep(350);continue;
            }
            var sample=Snapshot(match);
            if(sample.state=="playing"||sample.state=="paused")selected=match;
            if(sample.state=="unavailable"&&grace.ElapsedMilliseconds<(reader==null?5000:20000))
                sample.state="waiting";
            else if(sample.state=="playing"||sample.state=="paused")grace.Restart();
            Send(output,sample);
            Thread.Sleep(180);
        }
    }
    [MTAThread]
    public static int Main(string[] args) {
        try{
            if(args.Length==3 && (args[0]=="install"||args[0]=="remove"))return Setup(args[0],args[1],args[2]);
            if(args.Length==1 && args[0]=="diagnose"){
                var task=Manager.RequestAsync().AsTask();
                if(!task.Wait(3000))return 3;
                var sessions=task.Result.GetSessions();
                Console.WriteLine("Windows media session service available.");
                return 0;
            }
            if(args.Length<1)return 2;
            var origin=Regex.Match(args[0],@"\Achrome-extension://([a-p]{32})/\z");
            if(!origin.Success)return 2;
            string id=origin.Groups[1].Value;
            if(!Registered("edge",id)&&!Registered("chrome",id))return 2;
            return Run(id);
        }catch(Exception){
            Console.Error.WriteLine("NoSpoil clock unavailable. Check the browser, extension ID and Windows media session.");
            return 1;
        }
    }
}
