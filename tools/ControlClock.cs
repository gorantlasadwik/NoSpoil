// Read-only Windows accessibility fallback. No page script, input, audio or capture.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Automation;

static partial class NoSpoilClock {
    delegate bool Visit(IntPtr hwnd, IntPtr unused);
    [DllImport("user32.dll")] static extern bool EnumWindows(Visit visit,IntPtr unused);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr hwnd);
    [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr hwnd,StringBuilder title,int max);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd,out int pid);

    static IntPtr PlayerWindow(string browser,string caption) {
        var found=IntPtr.Zero;
        bool duplicate=false;
        EnumWindows(delegate(IntPtr hwnd,IntPtr unused){
            if(!IsWindowVisible(hwnd)||IsIconic(hwnd))return true;
            var text=new StringBuilder(640);
            if(GetWindowText(hwnd,text,text.Capacity)==0)return true;
            string value=text.ToString().Replace("\u200b","").Trim();
            if(value!=caption&&!value.StartsWith(caption+" - ",StringComparison.Ordinal)&&
               !value.StartsWith(caption+" and ",StringComparison.Ordinal)&&
               !value.StartsWith(caption+" – ",StringComparison.Ordinal))return true;
            int pid;
            GetWindowThreadProcessId(hwnd,out pid);
            try{
                using(var p=Process.GetProcessById(pid)){
                    string name=p.ProcessName.ToLowerInvariant();
                    if(browser=="edge"?name!="msedge":name!="chrome"&&name!="chromium")return true;
                }
            }catch(Exception){return true;}
            if(found!=IntPtr.Zero){duplicate=true;return false;}
            found=hwnd;return true;
        },IntPtr.Zero);
        return duplicate?IntPtr.Zero:found;
    }
    static readonly Regex TimePair=new Regex(@"(?<![\d:])((?:\d{1,3}:)?[0-5]?\d:[0-5]\d(?:\.\d{1,3})?)\s*(?:/|of|out of)\s*((?:\d{1,3}:)?[0-5]?\d:[0-5]\d(?:\.\d{1,3})?)(?![\d:])",RegexOptions.IgnoreCase);
    static double Seconds(string time){
        double t=0;
        foreach(string part in time.Split(':'))t=60*t+double.Parse(part,CultureInfo.InvariantCulture);
        return t;
    }
    static bool Timeline(AutomationElement slider,out double at,out double total){
        at=total=0;
        string name=slider.Cached.Name??"";
        if(name.Length>256||Regex.IsMatch(name,"volume|brightness|zoom|speed",RegexOptions.IgnoreCase))return false;
        var text=slider.GetCurrentPropertyValue(ValuePattern.ValueProperty,true) as string;
        if(text!=null&&text.Length>256)return false;
        var pair=TimePair.Match(name+" "+(text??""));
        if(pair.Success){
            at=Seconds(pair.Groups[1].Value);total=Seconds(pair.Groups[2].Value);
        }else{
            // Never assume an unlabelled percentage or a value in ms is seconds.
            if(!Regex.IsMatch(name,@"\b(seek|time|progress|position|timeline)\b.*\b(seconds|secs|s)\b",RegexOptions.IgnoreCase))return false;
            object pattern;
            if(!slider.TryGetCurrentPattern(RangeValuePattern.Pattern,out pattern))return false;
            var range=((RangeValuePattern)pattern).Current;
            if(range.Minimum!=0)return false;
            at=range.Value;total=range.Maximum;
        }
        return at>=0&&total>0&&at<=total&&total<=864000;
    }
    sealed class ControlReader {
        readonly string browser,caption;
        AutomationElement document;
        IntPtr handle;
        public ControlReader(string browser,string caption){this.browser=browser;this.caption=caption;}
        static Condition Kind(ControlType type){return new PropertyCondition(AutomationElement.ControlTypeProperty,type);}
        public object Read(){
            try{
                var hwnd=PlayerWindow(browser,caption);
                if(hwnd==IntPtr.Zero){document=null;return null;}
                if(document==null||hwnd!=handle){
                    handle=hwnd;
                    var root=AutomationElement.FromHandle(hwnd);
                    var docs=root.FindAll(TreeScope.Descendants,new AndCondition(Kind(ControlType.Document),
                        new PropertyCondition(AutomationElement.NameProperty,caption)));
                    if(docs.Count!=1)return null;
                    document=docs[0];
                }
                if(document.Current.Name!=caption||document.Current.IsOffscreen){document=null;return null;}
                bool? playing=null;
                double at=0,total=0;
                var query=new AndCondition(new OrCondition(Kind(ControlType.Button),Kind(ControlType.Slider)),
                    new PropertyCondition(AutomationElement.IsOffscreenProperty,false));
                var cache=new CacheRequest();
                cache.Add(AutomationElement.NameProperty);
                cache.Add(AutomationElement.ControlTypeProperty);
                using(cache.Activate()){
                    var nodes=document.FindAll(TreeScope.Descendants,query);
                    if(nodes.Count>160)return null;
                    foreach(AutomationElement item in nodes){
                        if(item.Cached.ControlType==ControlType.Button){
                            var name=(item.Cached.Name??"").Trim().ToLowerInvariant();
                            if(name.Length>64||!Regex.IsMatch(name,@"^(?:play|pause)(?: video| playback| \(k\))?$"))continue;
                            if(playing.HasValue)return null;
                            playing=name.StartsWith("pause");
                        }else{
                            double t,d;
                            if(!Timeline(item,out t,out d))continue;
                            if(total>0)return null;
                            at=t;total=d;
                        }
                    }
                }
                if(!playing.HasValue||document.Current.Name!=caption)return null;
                return new {state="controls",playing=playing.Value,at=at,duration=total};
            }catch(Exception){document=null;return null;}
        }
    }
}
