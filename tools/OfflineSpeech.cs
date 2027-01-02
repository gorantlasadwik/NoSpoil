using System;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
static partial class NoSpoilClock {
    // One short window, stdin/stdout only. No user-selected commands or paths.
    static string Transcribe(byte[] pcm,string lang){
        string exe=Path.Combine(Folder,"whisper-cli.exe");
        var info=new System.Diagnostics.ProcessStartInfo(exe,
            "-m ggml-tiny.bin -l "+lang+" -t 3 -bs 1 -bo 1 -nt -np -ng -of NUL -f -"){
            UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=Folder,
            RedirectStandardInput=true,RedirectStandardOutput=true,RedirectStandardError=true,
            StandardOutputEncoding=Encoding.UTF8};
        using(var process=System.Diagnostics.Process.Start(info)){
                var output=process.StandardOutput.ReadToEndAsync();
                process.BeginErrorReadLine();
                using(var stream=new BinaryWriter(process.StandardInput.BaseStream)){
                    stream.Write(Encoding.ASCII.GetBytes("RIFF"));stream.Write(pcm.Length+36);
                    stream.Write(Encoding.ASCII.GetBytes("WAVEfmt "));stream.Write(16);
                    stream.Write((short)1);stream.Write((short)1);stream.Write(16000);
                    stream.Write(32000);stream.Write((short)2);stream.Write((short)16);
                    stream.Write(Encoding.ASCII.GetBytes("data"));stream.Write(pcm.Length);stream.Write(pcm);
                }
                if(!process.WaitForExit(5000)||process.ExitCode!=0||!output.Wait(500))throw new IOException();
                var text=output.Result.Trim();
                return text.Length<=480&&!Regex.IsMatch(text,@"^\s*[\[(].*[\])]\s*$")?text:"";
        }
    }
    // IndicConformer emits Telugu script even for English speech. Accept a
    // complete English identity turn only. Never splice words across models.
    static string TeluguWindow(byte[] pcm){
        string primary=TeluguSpeech.Read(pcm);
        try{
            string english=Regex.Replace(Transcribe(pcm,"en"),@"\s+"," ");
            string normalized=Regex.Replace(english,@"\b(who|it|that)['’]s\b","$1 is",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant);
            const string question=@"who (?:is|was) (?:the )?(?:real )?(?:killer|murderer|traitor|thief|culprit|witness)|who (?:killed|betrayed) (?:him|her|them)";
            const string answer=@"(?:(?:it|that) (?:is|was) )?(?:my|our) (?:father|mother|brother|sister|dad|mom)";
            const string turn=@"\A(?:(?:"+question+@")(?:[?.!, ]+(?:"+answer+@"))?|(?:"+answer+@"))[.!?]*\z";
            if(Regex.IsMatch(normalized,turn,RegexOptions.IgnoreCase|RegexOptions.CultureInvariant))return normalized;
        }catch(IOException){}catch(System.ComponentModel.Win32Exception){}
        return primary;
    }
    static int Speech(BinaryReader input,BinaryWriter output,string lang){
        if(!Regex.IsMatch(lang,@"\A[a-z]{2,3}(?:-[A-Za-z]{2,4})?\z"))return 2;
        lang=lang.Split('-')[0];
        Send(output,new {ready=true});
        while(true){
            int n;
            try{n=input.ReadInt32();}catch(EndOfStreamException){return 0;}
            if(n!=163842)return 2;
            var data=input.ReadBytes(n);
            if(data.Length!=n||data[0]!=34||data[n-1]!=34)return 2;
            var pcm=Convert.FromBase64String(Encoding.ASCII.GetString(data,1,n-2));
            if(pcm.Length!=122880)return 2;
            int peaks=0;
            for(int i=0;i<pcm.Length;i+=2)if(Math.Abs((int)BitConverter.ToInt16(pcm,i))>200)peaks++;
            string result=peaks<320?"":lang=="te"?TeluguWindow(pcm):Transcribe(pcm,lang);
            Array.Clear(pcm,0,pcm.Length);
            Send(output,new {text=result});
        }
    }
}
