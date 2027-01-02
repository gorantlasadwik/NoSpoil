// Per-user Windows setup. Never modify browser profiles or browser policy.
using System;
using System.IO;
using System.IO.Compression;
using System.Windows.Forms;
using System.Drawing;
using System.Diagnostics;
using System.Reflection;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Win32;

static class SetupApp {
    const string Id="llbdogkbjcpimbcifdcbbbfdcfhgmcdl";
    static readonly string Root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"NoSpoilWindowsSync");
    static readonly string Companion=Path.Combine(Root,"companion");
    static readonly string Helper=Path.Combine(Root,@"clock\NoSpoilClock.exe");
    static readonly string[] Browsers={"chrome","edge"};
    static string Key(string b){
        return @"Software\"+(b=="edge"?@"Microsoft\Edge":@"Google\Chrome")+@"\NativeMessagingHosts\org.nospoil.clock";
    }
    static string Manifest(string b){return Path.Combine(Root,@"clock\org.nospoil.clock-"+b+".json");}
    static Dictionary<string,byte[]> Files(){
        var files=new Dictionary<string,byte[]>(StringComparer.OrdinalIgnoreCase);
        using(var stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("payload"))
        using(var archive=new ZipArchive(stream,ZipArchiveMode.Read)){
            foreach(var e in archive.Entries){
                var path=Path.GetFullPath(Path.Combine(Root,e.FullName));
                if(!path.StartsWith(Root+"\\",StringComparison.OrdinalIgnoreCase)||e.FullName.Contains(":"))throw new InvalidDataException();
                using(var data=new MemoryStream()){
                    using(var entry=e.Open())entry.CopyTo(data);
                    files.Add(path,data.ToArray());
                }
            }
        }
        return files;
    }
    static void Plain(string path){
        if((Directory.Exists(path)||File.Exists(path))&&(File.GetAttributes(path)&FileAttributes.ReparsePoint)!=0)
            throw new IOException("A linked installation path cannot be used.");
    }
    static bool Registered(string browser){
        using(var k=Registry.CurrentUser.OpenSubKey(Key(browser))){
            if(k==null||k.GetValue("")==null)return false;
            if((string)k.GetValue("")!=Manifest(browser))
                throw new IOException("Another NoSpoil clock is registered. Remove it using its original setup first.");
            return true;
        }
    }
    static void Register(string action,string browser){
        var info=new ProcessStartInfo(Helper,action+" "+browser+" "+Id);
        info.UseShellExecute=false;info.CreateNoWindow=true;info.WorkingDirectory=Path.GetDirectoryName(Helper);
        using(var op=Process.Start(info)){
            op.WaitForExit();
            if(op.ExitCode!=0||Registered(browser)!=(action=="install"))
                throw new IOException("Could not "+action+" the "+browser+" connection. Close NoSpoil and try again.");
        }
    }
    static void Change(bool remove){
        var files=Files();
        Plain(Root);Plain(Companion);Plain(Path.GetDirectoryName(Helper));
        foreach(string b in Browsers){Plain(Manifest(b));Registered(b);}
        bool owned=File.Exists(Helper)&&File.Exists(Path.Combine(Companion,"manifest.json"));
        if(Directory.Exists(Root)&&!owned&&Directory.EnumerateFileSystemEntries(Root).Any())
            throw new IOException("The setup folder is already in use. No files were replaced.");
        foreach(var pair in files){
            Plain(pair.Key);
            if(File.Exists(pair.Key)&&!File.ReadAllBytes(pair.Key).SequenceEqual(pair.Value))
                throw new IOException("The installed files differ from this copy. Use the matching installer to remove it first.");
        }
        if(remove){
            if(!owned)return;
            foreach(string b in Browsers)if(Registered(b))Register("remove",b);
            foreach(string path in files.Keys)if(File.Exists(path))File.Delete(path);
            foreach(string p in new[]{Companion,Path.GetDirectoryName(Helper),Root})
                if(Directory.Exists(p)&&!Directory.EnumerateFileSystemEntries(p).Any())Directory.Delete(p);
            return;
        }
        var added=new List<string>();
        var registered=new List<string>();
        try{
            foreach(var pair in files){
                if(File.Exists(pair.Key))continue;
                Directory.CreateDirectory(Path.GetDirectoryName(pair.Key));
                using(var s=new FileStream(pair.Key,FileMode.CreateNew,FileAccess.Write)){
                    added.Add(pair.Key);s.Write(pair.Value,0,pair.Value.Length);
                }
            }
            foreach(string b in Browsers){
                bool present=Registered(b);
                Register("install",b);
                if(!present)registered.Add(b);
            }
        }catch{
            foreach(string b in registered)Register("remove",b);
            foreach(string p in added)File.Delete(p);
            foreach(string p in new[]{Companion,Path.GetDirectoryName(Helper),Root})
                if(Directory.Exists(p)&&!Directory.EnumerateFileSystemEntries(p).Any())Directory.Delete(p);
            throw;
        }
    }
    [STAThread] public static int Main(string[] args){
        try{
            using(var locked=new System.Threading.Mutex(false,@"Local\NoSpoilClockSetup")){
                if(!locked.WaitOne(0))return 3;
                try{
                    if(args.Length==1&&(args[0]=="--install"||args[0]=="--remove")){
                        Change(args[0]=="--remove");return 0;
                    }
                    Application.EnableVisualStyles();
                    var form=new Form{Text="NoSpoil | Windows Sync",ClientSize=new Size(560,342),
                        Font=new Font("Segoe UI",10),StartPosition=FormStartPosition.CenterScreen,
                        BackColor=Color.FromArgb(15,28,34),ForeColor=Color.White,MaximizeBox=false,
                        FormBorderStyle=FormBorderStyle.FixedDialog,AutoScaleMode=AutoScaleMode.Dpi};
                    var green=Color.FromArgb(146,239,205);
                    var title=new Label{Text="NoSpoil",Left=24,Top=18,Width=510,Height=48,Font=new Font("Segoe UI",20,FontStyle.Bold),ForeColor=green};
                    var text=new Label{Left=26,Top=76,Width=509,Height=127,
                        Text="Install the extension files and connect the local playback helper to Chrome and Edge for this Windows account.\n\nIf Windows has no media clock, NoSpoil checks the matching window’s visible playback controls via accessibility. Optional YouTube audio review uses memory only. Load the extension once."};
                    var path=new TextBox{Left=26,Top=214,Width=506,ReadOnly=true,Text=Companion};
                    var install=new Button{Text="Install",Left=26,Top=254,Width=178,Height=43,FlatStyle=FlatStyle.Flat,ForeColor=form.BackColor,BackColor=green};
                    var copy=new Button{Text="Copy folder path",Left=218,Top=254,Width=164,Height=43,FlatStyle=FlatStyle.Flat,Enabled=false};
                    var remove=new Button{Text="Remove",Left=396,Top=254,Width=136,Height=43,FlatStyle=FlatStyle.Flat,Enabled=File.Exists(Helper)};
                    bool ready=false;
                    install.Click+=(s,e)=>{
                        try{
                            if(ready){Process.Start("explorer.exe","\""+Companion+"\"");return;}
                            Change(false);ready=true;copy.Enabled=remove.Enabled=true;
                            title.Text="Helper connected";
                            text.Text="1. In Chrome or Edge, open Manage extensions.\n2. Turn on Developer mode and choose Load unpacked.\n3. Copy the folder path below into the folder picker and confirm.\n\nOpen NoSpoil on a video and load or find subtitles to start sync.";
                            install.Text="Open folder";
                        }catch(Exception err){MessageBox.Show(form,err.Message,"NoSpoil");}
                    };
                    copy.Click+=(s,e)=>{try{Clipboard.SetText(Companion);copy.Text="Copied";}catch{path.SelectAll();path.Focus();}};
                    remove.Click+=(s,e)=>{
                        if(MessageBox.Show(form,"Remove the helper and the installed files? Remove the extension from each browser separately.","NoSpoil",MessageBoxButtons.YesNo)!=DialogResult.Yes)return;
                        try{Change(true);MessageBox.Show(form,"Windows helper removed.","NoSpoil");form.Close();}
                        catch(Exception err){MessageBox.Show(form,err.Message,"NoSpoil");}
                    };
                    form.Controls.AddRange(new Control[]{title,text,path,install,copy,remove});
                    form.AcceptButton=install;
                    Application.Run(form);
                }finally{locked.ReleaseMutex();}
            }
            return 0;
        }catch(Exception err){if(args.Length==0)MessageBox.Show(err.Message,"NoSpoil");return 1;}
    }
}
