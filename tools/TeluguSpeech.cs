using System;
using System.Text;
using System.Runtime.InteropServices;

// Layout of SherpaOnnxOfflineRecognizerConfig, sherpa-onnx 1.12.23 x64.
// Unused model groups stay zero. Keep the native library pinned with this binding.
static class TeluguSpeech {
    const string Dll="sherpa-onnx-c-api.dll";
    [StructLayout(LayoutKind.Sequential,CharSet=CharSet.Ansi)]
    struct Config {
        public int sampleRate, features;
        public IntPtr encoder, decoder, joiner, paraformer;
        public string nemo;
        public IntPtr whisperEncoder,whisperDecoder,language,task,tail,tdnn;
        public string tokens;
        public int threads,debug;
        public string provider,modelType,unit;
        public IntPtr bpe,tele;
        public IntPtr sense1,sense2,sense3,moon1,moon2,moon3,moon4,fire1,fire2,dolphin,zip;
        public IntPtr can1,can2,can3,can4,can5,wenet,omni,med;
        public IntPtr nano1,nano2,nano3,nano4,nano5,nano6,nano7,nano8;
        public IntPtr lm,scale;
        public string method;
        public IntPtr paths,hotwords,score,fsts,fars,penalty,hr1,hr2,hr3,hr4;
    }
    [DllImport(Dll)] static extern IntPtr SherpaOnnxCreateOfflineRecognizer(ref Config cfg);
    [DllImport(Dll)] static extern IntPtr SherpaOnnxCreateOfflineStream(IntPtr model);
    [DllImport(Dll)] static extern void SherpaOnnxAcceptWaveformOffline(IntPtr stream,int rate,float[] data,int count);
    [DllImport(Dll)] static extern void SherpaOnnxDecodeOfflineStream(IntPtr model,IntPtr stream);
    [DllImport(Dll)] static extern IntPtr SherpaOnnxGetOfflineStreamResult(IntPtr stream);
    [DllImport(Dll)] static extern void SherpaOnnxDestroyOfflineRecognizerResult(IntPtr result);
    [DllImport(Dll)] static extern void SherpaOnnxDestroyOfflineStream(IntPtr stream);
    [DllImport(Dll)] static extern void SherpaOnnxDestroyOfflineRecognizer(IntPtr model);
    static IntPtr model;
    public static string Read(byte[] pcm){
        if(model==IntPtr.Zero){
            Environment.CurrentDirectory=AppDomain.CurrentDomain.BaseDirectory;
            var cfg=new Config{sampleRate=16000,features=80,nemo="model.int8.onnx",tokens="tokens.txt",
                threads=2,provider="cpu",method="greedy_search",unit="cjkchar"};
            model=SherpaOnnxCreateOfflineRecognizer(ref cfg);
            if(model==IntPtr.Zero)throw new InvalidOperationException();
            AppDomain.CurrentDomain.ProcessExit+=(s,e)=>SherpaOnnxDestroyOfflineRecognizer(model);
        }
        var stream=SherpaOnnxCreateOfflineStream(model);
        if(stream==IntPtr.Zero)throw new InvalidOperationException();
        try{
            // Slow only the bounded Telugu inference window to 0.71x.
            // Keep player time and the original 16 kHz capture unchanged.
            int samples=pcm.Length/2;
            var audio=new float[(samples*100+70)/71];
            for(int i=0;i<audio.Length;i++)audio[i]=BitConverter.ToInt16(pcm,(i*71/100)*2)/32768f;
            SherpaOnnxAcceptWaveformOffline(stream,16000,audio,audio.Length);
            SherpaOnnxDecodeOfflineStream(model,stream);
            var result=SherpaOnnxGetOfflineStreamResult(stream);
            if(result==IntPtr.Zero)return "";
            try{
                var ptr=Marshal.ReadIntPtr(result);
                if(ptr==IntPtr.Zero)return "";
                int len=0;
                while(len<1440&&Marshal.ReadByte(ptr,len)!=0)len++;
                if(len==1440)return "";
                var bytes=new byte[len];
                Marshal.Copy(ptr,bytes,0,len);
                return Encoding.UTF8.GetString(bytes).Trim();
            }finally{SherpaOnnxDestroyOfflineRecognizerResult(result);}
        }finally{SherpaOnnxDestroyOfflineStream(stream);}
    }
}
